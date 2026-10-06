"""Bounded, auditable recovery of transport failures before any model response."""

from dataclasses import dataclass
from datetime import datetime, timezone
import http.client
import ssl
import time
import urllib.error

from .providers import Backend, BackendError, Completion, ResponseFailed


@dataclass(frozen=True)
class AuditedCompletion(Completion):
    transport_attempts: tuple[dict, ...] = ()


def transient_category(error: BackendError) -> str | None:
    if isinstance(error, ResponseFailed):
        return "ResponseFailed"
    cause = error.__context__
    if isinstance(cause, urllib.error.HTTPError):
        return None
    if isinstance(cause, urllib.error.URLError):
        cause = cause.reason
    if isinstance(cause, (ssl.SSLEOFError, ConnectionResetError, TimeoutError, http.client.IncompleteRead)):
        return type(cause).__name__
    return None


class TransportRetryBackend:
    """Never retries HTTP errors, provider validation, or received completions."""

    def __init__(self, backend: Backend, max_retries: int = 2):
        if type(max_retries) is not int or not 1 <= max_retries <= 2:
            raise ValueError("Transport retries must be 1 or 2")
        self.backend, self.max_retries = backend, max_retries

    def metadata(self) -> dict:
        return {**self.backend.metadata(), "retry_policy": "bounded_transient_transport_only",
                "latency_includes_retry_delay": True,
                "transport_retry_policy": {"max_retries": self.max_retries,
                                           "errors": ["SSLEOFError", "ConnectionResetError", "TimeoutError", "IncompleteRead",
                                                      "ResponseFailed"],
                                           "backoff_seconds": [1, 2][:self.max_retries],
                                           "received_answers_never_retried": True}}

    def complete(self, system: str, user: str, schema: dict) -> Completion:
        attempts = []
        logical_started = time.monotonic()
        for index in range(self.max_retries + 1):
            attempt = {"number": index + 1, "started_at": datetime.now(timezone.utc).isoformat()}
            started = time.monotonic()
            try:
                completion = self.backend.complete(system, user, schema)
            except BackendError as error:
                category = transient_category(error)
                attempt.update(status="transport_error" if category else "nonretryable_error",
                               category=category or type(error).__name__,
                               latency_seconds=time.monotonic() - started)
                attempts.append(attempt)
                error.transport_attempts = tuple(attempts)
                if category is None:
                    raise
                if index == self.max_retries:
                    exhausted = BackendError(f"Transient transport recovery exhausted after {index + 1} attempts ({category})")
                    exhausted.transport_attempts = tuple(attempts)
                    raise exhausted from None
                time.sleep(index + 1)
            else:
                attempt.update(status="received", latency_seconds=time.monotonic() - started)
                attempts.append(attempt)
                record = completion.record()
                record["latency_seconds"] = time.monotonic() - logical_started
                return AuditedCompletion(**record, transport_attempts=tuple(attempts))
        raise AssertionError("Unreachable transport retry state")
