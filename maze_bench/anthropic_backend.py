"""Anthropic Messages API backend (official `anthropic` SDK, imported lazily).

The rest of the package has no runtime dependency; only this backend needs the
SDK. Structured outputs constrain the answer to the quest schema, adaptive
thinking is always on for Claude Opus 5.5, and depth is set with
`output_config.effort`. No server-side refusal fallback is configured: a
benchmark answer must come from the requested model, so a refusal is recorded
as such (status "refusal") and costs one invalid action like any unusable answer.
"""

import time

from .providers import BackendError, Completion, ModelConfig

# List prices in USD per million tokens, used to report a computed cost.
PRICES = {"claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20}}
EFFORTS = ("low", "medium", "high", "xhigh", "max")
STATUS = {"end_turn": "completed", "max_tokens": "incomplete", "refusal": "refusal"}


class AnthropicMessagesBackend:
    def __init__(self, config: ModelConfig, *, sdk_max_retries: int = 2):
        if config.model not in PRICES:
            raise ValueError(f"No list price recorded for {config.model}; add it to PRICES first")
        if config.reasoning_effort not in EFFORTS:
            raise ValueError(f"Anthropic effort must be one of {', '.join(EFFORTS)}")
        if config.temperature is not None:
            raise ValueError("Sampling parameters are not accepted by this model; omit --temperature")
        try:
            import anthropic
        except ImportError:
            raise BackendError("The anthropic backend needs the official SDK: pip install 'anthropic>=1.12'") from None
        self.anthropic = anthropic
        self.config = config
        self.sdk_max_retries = sdk_max_retries
        # Credentials come from ANTHROPIC_API_KEY (or the SDK's other sources); never logged.
        self.client = anthropic.Anthropic(timeout=config.timeout_seconds, max_retries=sdk_max_retries)

    def metadata(self) -> dict:
        return {"backend": "anthropic-messages", "is_language_model": True, "model": self.config.model,
                "effort": self.config.reasoning_effort, "thinking": "adaptive (always on), display omitted",
                "max_tokens": self.config.max_output_tokens, "structured_output": "output_config.format json_schema",
                "refusal_fallback": None, "sdk_version": self.anthropic.__version__,
                "sdk_retry_policy": {"max_retries": self.sdk_max_retries,
                                     "retried": "connection errors, 408, 409, 429, >=500 (SDK default)",
                                     "received_answers_never_retried": True},
                "cost_source": "computed from list prices in maze_bench.anthropic_backend.PRICES",
                "prices_usd_per_mtok": PRICES[self.config.model]}

    def complete(self, system: str, user: str, schema: dict) -> Completion:
        anthropic = self.anthropic
        started = time.monotonic()
        try:
            response = self.client.messages.create(
                model=self.config.model,
                max_tokens=self.config.max_output_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
                output_config={"effort": self.config.reasoning_effort,
                               "format": {"type": "json_schema", "schema": schema}},
            )
        except anthropic.APIStatusError as error:
            raise BackendError(f"Anthropic API returned HTTP {error.status_code} after SDK retries") from None
        except anthropic.APIConnectionError as error:
            raise BackendError(f"Anthropic transport failed ({type(error).__name__}) after SDK retries") from None
        latency = time.monotonic() - started
        text = "".join(block.text for block in response.content if block.type == "text")
        usage = response.usage
        cache_write = getattr(usage, "cache_creation_input_tokens", None) or 0
        cache_read = getattr(usage, "cache_read_input_tokens", None) or 0
        price = PRICES[self.config.model]
        cost = (usage.input_tokens * price["input"] + usage.output_tokens * price["output"]
                + cache_write * price["cache_write"] + cache_read * price["cache_read"]) / 1e6
        # Refusals keep their classifier category and explanation for the audit trail.
        details = getattr(response, "stop_details", None)
        audit = ({"stop_details": {"category": getattr(details, "category", None),
                                   "explanation": getattr(details, "explanation", None)}}
                 if response.stop_reason == "refusal" else None)
        return Completion(text, response.model, STATUS.get(response.stop_reason, str(response.stop_reason)),
                          usage.input_tokens + cache_write + cache_read, usage.output_tokens, None,
                          response.id, latency, provider="anthropic", cost_usd=cost, routing=audit)
