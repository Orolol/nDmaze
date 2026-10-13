import json
import ssl
import unittest
from unittest.mock import patch
import urllib.error

from maze_bench.providers import BackendError, Completion
from maze_bench.resilience import TransportRetryBackend


class ScriptedBackend:
    def __init__(self, results):
        self.results, self.calls = iter(results), []

    def metadata(self):
        return {"backend": "fixture", "is_language_model": False, "model": "fixture"}

    def complete(self, *args):
        self.calls.append(args)
        item = next(self.results)
        if isinstance(item, Exception):
            try:
                raise item
            except Exception:
                raise BackendError("sanitized failure") from None
        return item


class RetryTests(unittest.TestCase):
    def test_only_transport_failure_is_retried_with_identical_request(self):
        backend = ScriptedBackend([urllib.error.URLError(ssl.SSLEOFError(8, "fake-secret")),
                                   Completion("{}", "fixture")])
        wrapper = TransportRetryBackend(backend)
        with patch("maze_bench.resilience.time.sleep") as sleep:
            completion = wrapper.complete("system", "input", {"type": "object"})
        self.assertEqual(len(backend.calls), 2)
        self.assertEqual(backend.calls[0], backend.calls[1])
        sleep.assert_called_once_with(1)
        self.assertEqual([a["status"] for a in completion.transport_attempts], ["transport_error", "received"])
        self.assertNotIn("fake-secret", json.dumps(completion.record()))

    def test_cut_off_response_body_is_a_retryable_transport_failure(self):
        import http.client
        backend = ScriptedBackend([http.client.IncompleteRead(b"partial"), Completion("{}", "fixture")])
        with patch("maze_bench.resilience.time.sleep"):
            completion = TransportRetryBackend(backend).complete("system", "input", {})
        self.assertEqual([a["category"] for a in completion.transport_attempts[:1]], ["IncompleteRead"])
        self.assertEqual(len(backend.calls), 2)

    def test_provider_failed_response_without_output_is_retried(self):
        from maze_bench.providers import OpenAIResponsesBackend, ResponseFailed
        with self.assertRaises(ResponseFailed):
            OpenAIResponsesBackend.decode({"model": "m", "status": "failed", "output": [], "error": {"code": "server_error"}})
        for status in ("cancelled", "in_progress", "failed"):
            with self.assertRaises(ResponseFailed) as caught:
                OpenAIResponsesBackend.decode({"model": "m", "status": status, "output": []})
            self.assertIn(status, str(caught.exception))
        self.assertEqual(OpenAIResponsesBackend.decode({"model": "m", "status": "incomplete", "output": []}).status,
                         "incomplete")

        class Failing:
            def __init__(self):
                self.calls = 0
            def metadata(self):
                return {}
            def complete(self, *args):
                self.calls += 1
                if self.calls == 1:
                    raise ResponseFailed("failed")
                return Completion("{}", "fixture")
        backend = Failing()
        with patch("maze_bench.resilience.time.sleep"):
            completion = TransportRetryBackend(backend).complete("s", "u", {})
        self.assertEqual(completion.transport_attempts[0]["category"], "ResponseFailed")
        self.assertEqual(backend.calls, 2)

    def test_received_wrong_and_truncated_answers_are_never_retried(self):
        for completion in (Completion("bad JSON", "fixture"), Completion("", "fixture", status="incomplete")):
            backend = ScriptedBackend([completion])
            result = TransportRetryBackend(backend).complete("system", "input", {})
            self.assertEqual(result.text, completion.text)
            self.assertEqual(result.status, completion.status)
            self.assertEqual(len(backend.calls), 1)

    def test_http_auth_and_certificate_errors_are_not_retried(self):
        for error in (urllib.error.HTTPError("https://example.invalid", 401, "denied", {}, None),
                      urllib.error.URLError(ssl.SSLCertVerificationError(1, "certificate"))):
            backend = ScriptedBackend([error])
            with self.assertRaises(BackendError):
                TransportRetryBackend(backend).complete("system", "input", {})
            self.assertEqual(len(backend.calls), 1)

    def test_exhaustion_is_bounded_and_audited(self):
        backend = ScriptedBackend([TimeoutError()] * 3)
        with patch("maze_bench.resilience.time.sleep"), self.assertRaises(BackendError) as caught:
            TransportRetryBackend(backend).complete("system", "input", {})
        self.assertEqual(len(backend.calls), 3)
        self.assertEqual(len(caught.exception.transport_attempts), 3)
        self.assertTrue(TransportRetryBackend(backend).metadata()["transport_retry_policy"]["received_answers_never_retried"])


if __name__ == "__main__":
    unittest.main()
