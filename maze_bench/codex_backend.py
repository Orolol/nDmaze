"""Use a connected Codex CLI as a stateless experimental subject, without tools.

The CLI does not expose the Responses API's generation token cap. Its distinct
budget policy and model-identity limitations are reported rather than hidden.
"""

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time
import tomllib

from .providers import BackendError, Completion


@dataclass(frozen=True)
class CodexConfig:
    model: str
    reasoning_effort: str = "low"
    timeout_seconds: float = 180

    def __post_init__(self):
        if not self.model or self.reasoning_effort not in ("low", "medium", "high", "xhigh"):
            raise ValueError("Codex requires an explicit model and supported reasoning effort")
        if not 0 < self.timeout_seconds <= 600:
            raise ValueError("Timeout must be in (0,600] seconds")


class CodexBackend:
    def __init__(self, config: CodexConfig):
        self.config = config
        self.executable = shutil.which("codex")
        if self.executable is None:
            raise BackendError("Codex CLI is not installed")
        try:
            version = subprocess.run([self.executable, "--version"], capture_output=True, text=True,
                                     timeout=10, check=True)
        except (subprocess.SubprocessError, OSError):
            raise BackendError("Cannot read Codex CLI version") from None
        self.version = version.stdout.strip()
        # Only names are read, to disable configured connectors; no credential
        # is read, copied, logged or passed through a shell command.
        codex_root = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
        config_file = codex_root / "config.toml"
        local = tomllib.loads(config_file.read_text()) if config_file.exists() else {}
        self.mcp_names = tuple(local.get("mcp_servers", {}))

    def metadata(self) -> dict:
        return {"backend": "codex-cli", "cli_version": self.version,
                "is_language_model": True, "model": self.config.model,
                "model_identity_source": "requested_cli_model; immutable server snapshot not exposed",
                "reasoning_effort": self.config.reasoning_effort, "temperature": None,
                "generation_token_limit": None, "separate_reasoning_token_budget": None,
                "separate_visible_token_budget": None,
                "budget_policy": "fixed_reasoning_effort_with_CLI_provider_token_defaults",
                "timeout_seconds": self.config.timeout_seconds,
                "context_window": "CLI/provider default", "ephemeral": True,
                "tools": "disabled where configurable; any observed tool event aborts experiment",
                "prompt_policy": "replace_model_instructions; no_project_docs; isolated_working_directory",
                "retry_policy": "CLI/provider defaults; no harness retry",
                "disabled_mcp_servers": len(self.mcp_names)}

    def command(self, directory: Path) -> list[str]:
        settings = {
            "model_reasoning_effort": self.config.reasoning_effort,
            "model_instructions_file": str(directory / "instructions.txt"),
            "developer_instructions": "", "project_doc_max_bytes": 0,
            "web_search": "disabled", "approval_policy": "never",
            "history.persistence": "none", "log_dir": str(directory / "logs"),
        }
        for feature in ("shell_tool", "unified_exec", "apply_patch_freeform", "js_repl", "multi_agent",
                        "apps", "apps_mcp_gateway", "plugins", "memories", "shell_snapshot",
                        "image_generation", "code_mode"):
            settings[f"features.{feature}"] = False
        for name in self.mcp_names:
            settings[f"mcp_servers.{json.dumps(name)}.enabled"] = False
        command = [self.executable, "exec", "--ephemeral", "--json", "--skip-git-repo-check",
                   "--sandbox", "read-only", "--model", self.config.model,
                   "--cd", str(directory), "--output-schema", str(directory / "schema.json")]
        for key, value in settings.items():
            command.extend(["--config", key + "=" + json.dumps(value)])
        return command + ["-"]

    def complete(self, system: str, user: str, schema: dict) -> Completion:
        started = time.monotonic()
        with tempfile.TemporaryDirectory(prefix="maze-h1-") as temporary:
            directory = Path(temporary)
            (directory / "instructions.txt").write_text(system)
            (directory / "schema.json").write_text(json.dumps(schema))
            try:
                process = subprocess.Popen(self.command(directory), stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                           start_new_session=True)
                try:
                    stdout, stderr = process.communicate(user, timeout=self.config.timeout_seconds)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.communicate()
                    raise BackendError("Codex call timed out; trial is missing, not scored as a model error") from None
            except OSError as error:
                raise BackendError(f"Cannot execute Codex ({type(error).__name__})") from None
            if process.returncode:
                # Safe diagnostic categories, never arbitrary stderr containing auth.
                details = self.failure_details(stdout, stderr)
                if "authentication" in details:
                    raise BackendError("Codex authentication rejected; reconnect with codex login")
                if "error sending request" in stderr or "connect" in stderr.lower():
                    reason = "network connection failed"
                elif "read-only" in stderr.lower() or "permission denied" in stderr.lower():
                    reason = "filesystem permission denied"
                else:
                    reason = f"process exited with status {process.returncode}"
                raise BackendError("Codex " + reason + (": " + details if details else ""))
        return self.decode(stdout, time.monotonic() - started)

    @staticmethod
    def failure_details(stdout: str, stderr: str) -> str:
        """Report only recognized diagnostic categories, never arbitrary logs."""
        diagnostic = stdout + "\n" + stderr
        lower = diagnostic.lower()
        categories = []
        for needle, label in (
            ("certificate", "TLS certificate error"), ("dns", "DNS error"),
            ("failed to lookup", "DNS lookup failed"), ("connection refused", "connection refused"),
            ("timed out", "connection timed out"), ("proxy", "proxy error"),
            ("model is not supported", "model unsupported"), ("model_not_found", "model not found"),
            ("unauthorized", "authentication rejected"), ("token_expired", "authentication expired"),
            ("refresh_token_reused", "authentication refresh rejected"),
            ("insufficient_quota", "API quota exhausted"), ("usage_limit_reached", "usage limit reached"),
            ("rate limit", "rate limited"), ("stream disconnected", "stream disconnected"),
            ("read-only file system", "read-only filesystem"),
        ):
            if needle in lower:
                categories.append(label)
        statuses = sorted(set(re.findall(r"\b(?:HTTP(?:/\d(?:\.\d)?)?\s+|status[: =]+)([45]\d\d)\b",
                                         diagnostic, flags=re.IGNORECASE)))
        categories.extend("HTTP " + status for status in statuses)
        return "; ".join(categories)

    def decode(self, stdout: str, latency: float = 0) -> Completion:
        try:
            events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
        except ValueError:
            raise BackendError("Codex returned a non-JSON event stream") from None
        messages = []
        usage = None
        thread = None
        for event in events:
            kind = event.get("type")
            if kind == "thread.started":
                thread = event.get("thread_id")
            elif kind in ("item.started", "item.updated", "item.completed"):
                item = event.get("item", {})
                if item.get("type") not in ("agent_message", "reasoning"):
                    raise BackendError("Codex emitted a tool event; no H1 inference is valid for this run")
                if kind == "item.completed" and item.get("type") == "agent_message":
                    messages.append(item.get("text", ""))
            elif kind == "turn.completed":
                usage = event.get("usage", {})
            elif kind == "turn.failed":
                raise BackendError("Codex inference failed")
        if usage is None:
            raise BackendError("Codex did not complete an inference turn")
        return Completion(messages[-1] if messages else "", self.config.model,
                          input_tokens=usage.get("input_tokens"), output_tokens=usage.get("output_tokens"),
                          reasoning_tokens=usage.get("reasoning_output_tokens"), response_id=thread,
                          latency_seconds=latency, model_identity_source="requested_cli_model")
