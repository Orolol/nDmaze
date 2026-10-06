"""Stateless model calls. Authentication is never stored in experiment artifacts."""

from dataclasses import asdict, dataclass, replace
import http.client
import json
import os
import re
import time
from typing import Protocol
import urllib.error
import urllib.request

from .geometry import Pose, integrate
from .probes import pose_dict
from .renderer import parse


class BackendError(RuntimeError):
    """Infrastructure failure, distinct from an incorrect model answer."""


class ResponseFailed(BackendError):
    """The provider reported a failed response with no message output: no answer was received."""


@dataclass(frozen=True)
class ModelConfig:
    model: str
    reasoning_effort: str | None = "low"
    max_output_tokens: int = 4096
    temperature: float | None = None
    timeout_seconds: float = 120

    def __post_init__(self) -> None:
        if not isinstance(self.model, str) or not self.model.strip():
            raise ValueError("An explicit model identifier is required")
        if self.reasoning_effort not in (None, "none", "minimal", "low", "medium", "high", "xhigh"):
            raise ValueError("Unknown reasoning effort")
        if type(self.max_output_tokens) is not int or self.max_output_tokens < 16:
            raise ValueError("max_output_tokens must be an integer >= 16")
        if self.temperature is not None and not 0 <= self.temperature <= 2:
            raise ValueError("Temperature must be in [0,2] or omitted")
        if not 0 < self.timeout_seconds <= 600:
            raise ValueError("Timeout must be in (0,600] seconds")


@dataclass(frozen=True)
class Completion:
    text: str
    model: str
    status: str = "completed"
    input_tokens: int | None = None
    output_tokens: int | None = None
    reasoning_tokens: int | None = None
    response_id: str | None = None
    latency_seconds: float = 0
    model_identity_source: str = "provider_response"
    provider: str | None = None
    cost_usd: float | None = None
    routing: dict | None = None

    def record(self) -> dict:
        return asdict(self)


class Backend(Protocol):
    def metadata(self) -> dict: ...

    def complete(self, system: str, user: str, schema: dict) -> Completion: ...


class OpenAIResponsesBackend:
    def __init__(self, config: ModelConfig, *, base_url: str = "https://api.openai.com/v1",
                 api_key_env: str = "OPENAI_API_KEY"):
        self.config = config
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        if not self.base_url.startswith("https://"):
            raise ValueError("An HTTPS Responses endpoint is required")
        if not os.environ.get(api_key_env):
            raise BackendError(f"Missing credential: configure {api_key_env} in the environment")

    def metadata(self) -> dict:
        return {"backend": "openai-responses", "is_language_model": True,
                **asdict(self.config), "endpoint": self.base_url,
                "output_budget_includes_reasoning": True,
                "separate_reasoning_token_budget": None, "separate_visible_token_budget": None,
                "tools": [], "store": False, "retry_policy": "none",
                "context_window": "provider_limit; automatic truncation disabled"}

    def request_body(self, system: str, user: str, schema: dict) -> dict:
        result = {"model": self.config.model, "instructions": system, "input": user,
                  "max_output_tokens": self.config.max_output_tokens,
                  "store": False, "tools": [], "truncation": "disabled",
                  "text": {"format": {"type": "json_schema", "name": "benchmark_answer",
                                      "schema": schema, "strict": True}}}
        if self.config.reasoning_effort is not None:
            result["reasoning"] = {"effort": self.config.reasoning_effort}
        if self.config.temperature is not None:
            result["temperature"] = self.config.temperature
        return result

    def complete(self, system: str, user: str, schema: dict) -> Completion:
        key = os.environ.get(self.api_key_env)
        if not key:
            raise BackendError(f"Missing credential: {self.api_key_env}")
        request = urllib.request.Request(self.base_url + "/responses",
                                         data=json.dumps(self.request_body(system, user, schema)).encode(),
                                         headers={"Authorization": "Bearer " + key,
                                                  "Content-Type": "application/json",
                                                  **self.extra_headers()}, method="POST")
        started = time.monotonic()
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout_seconds) as response:
                value = json.load(response)
        except urllib.error.HTTPError as error:
            # Do not echo a remote error body that might reflect credentials or input.
            code = None
            try:
                detail = json.load(error).get("error", {})
                candidate = detail.get("code") or detail.get("type")
                if isinstance(candidate, str) and re.fullmatch(r"[a-zA-Z_]{1,64}", candidate):
                    code = candidate
            except (ValueError, AttributeError, OSError):
                pass
            suffix = " (" + code + ")" if code else ""
            raise BackendError(f"Responses endpoint returned HTTP {error.code}{suffix}; no automatic retry") from None
        except (urllib.error.URLError, TimeoutError, OSError, http.client.IncompleteRead) as error:
            # IncompleteRead: the response body was cut off, so no answer was received.
            raise BackendError(f"Responses transport failed ({type(error).__name__}); no automatic retry") from None
        except (ValueError, RecursionError):
            raise BackendError("Responses endpoint returned invalid JSON") from None
        return self.decode(value, time.monotonic() - started)

    def extra_headers(self) -> dict:
        return {}

    @staticmethod
    def decode(value: dict, latency: float = 0) -> Completion:
        if not isinstance(value, dict) or not isinstance(value.get("model"), str):
            raise BackendError("Responses endpoint omitted model identity")
        if value.get("status") == "failed" and not any(item.get("type") == "message"
                                                       for item in value.get("output") or [] if isinstance(item, dict)):
            code = (value.get("error") or {}).get("code") if isinstance(value.get("error"), dict) else None
            code = code if isinstance(code, str) and re.fullmatch(r"[a-zA-Z_]{1,64}", code) else None
            raise ResponseFailed("Responses endpoint reported a failed response without output"
                                 + (f" ({code})" if code else ""))
        if value.get("status") not in ("completed", "incomplete"):
            raise BackendError("Responses endpoint did not return a completed or budget-limited response")
        output = value.get("output") or []
        text = "".join(content.get("text", "") for item in output if item.get("type") == "message"
                       for content in item.get("content", []) if content.get("type") == "output_text")
        usage = value.get("usage") or {}
        return Completion(text, value["model"], value["status"], usage.get("input_tokens"),
                          usage.get("output_tokens"), (usage.get("output_tokens_details") or {}).get("reasoning_tokens"),
                          value.get("id"), latency)


class OpenRouterResponsesBackend(OpenAIResponsesBackend):
    """Same Responses protocol, with a single explicitly selected upstream."""

    def __init__(self, config: ModelConfig, *, provider: str = "openai",
                 base_url: str = "https://openrouter.ai/api/v1",
                 api_key_env: str = "OPENROUTER_API_KEY"):
        if "/" not in config.model:
            raise ValueError("OpenRouter requires the explicit model slug, e.g. openai/gpt-5.6-luna")
        super().__init__(config, base_url=base_url, api_key_env=api_key_env)
        self.provider = provider

    def routing_preferences(self) -> dict:
        return {"only": [self.provider], "order": [self.provider],
                "allow_fallbacks": False, "require_parameters": True}

    def metadata(self) -> dict:
        return {**super().metadata(), "backend": "openrouter-responses",
                "provider_routing": self.routing_preferences(), "plugins": [],
                "router_metadata_required": True,
                "model_identity_limit": "Router response slug; immutable upstream snapshot not guaranteed"}

    def request_body(self, system: str, user: str, schema: dict) -> dict:
        return {**super().request_body(system, user, schema),
                "provider": self.routing_preferences(), "plugins": []}

    def extra_headers(self) -> dict:
        return {"X-OpenRouter-Metadata": "enabled"}

    def decode(self, value: dict, latency: float = 0) -> Completion:
        completion = super().decode(value, latency)
        routing = value.get("openrouter_metadata")
        if not isinstance(routing, dict):
            raise BackendError("OpenRouter omitted requested routing metadata; cannot audit this trial")
        selected = [entry for entry in (routing.get("endpoints") or {}).get("available", [])
                    if entry.get("selected")]
        if len(selected) != 1 or selected[0].get("provider", "").lower() != self.provider.lower():
            raise BackendError("OpenRouter did not confirm the requested single upstream provider")
        if completion.model != self.config.model or routing.get("attempt") != 1:
            raise BackendError("OpenRouter changed the model or performed a fallback")
        if any(stage.get("type") != "guardrail" for stage in routing.get("pipeline", [])):
            raise BackendError("OpenRouter reported a request/response transformation or tool stage")
        # Retain only routing fields, never opaque plugin payloads or reasoning.
        audit = {key: routing.get(key) for key in ("requested", "strategy", "attempt", "is_byok")}
        audit["selected"] = {key: selected[0].get(key) for key in ("provider", "model")}
        audit["pipeline_types"] = [stage.get("type") for stage in routing.get("pipeline", [])]
        return replace(completion, provider=selected[0]["provider"],
                       cost_usd=(value.get("usage") or {}).get("cost"), routing=audit,
                       model_identity_source="openrouter_response_slug")


class ExactProbeBackend:
    """A mechanical control, never evidence about H1 in language models."""

    def __init__(self, *, ignore_roll: bool = False):
        self.ignore_roll = ignore_roll

    def metadata(self) -> dict:
        return {"backend": "ignore-roll-control" if self.ignore_roll else "exact-integrator",
                "is_language_model": False, "model": "none", "tools": [],
                "memory": "unbounded_structured", "reasoning_effort": None}

    def complete(self, system: str, user: str, schema: dict) -> Completion:
        trajectory = user.removeprefix("Movement account:\n").removesuffix("\nReport your final pose.")
        primitives = parse(trajectory)
        if self.ignore_roll:
            primitives = tuple(p for p in primitives if not p.kind.startswith("roll"))
        return Completion(json.dumps(pose_dict(integrate(Pose(), primitives))), self.metadata()["backend"])
