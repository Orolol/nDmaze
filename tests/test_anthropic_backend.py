from types import SimpleNamespace
import unittest

try:
    import anthropic  # noqa: F401
except ImportError:
    anthropic = None

from maze_bench.providers import ModelConfig


@unittest.skipIf(anthropic is None, "anthropic SDK not installed")
class AnthropicBackendTests(unittest.TestCase):
    def backend(self, response):
        from maze_bench.anthropic_backend import AnthropicMessagesBackend
        backend = AnthropicMessagesBackend(ModelConfig("claude-opus-5-5", "high", 16000, None, 300))
        calls = []

        def create(**kwargs):
            calls.append(kwargs)
            return response
        backend.client = SimpleNamespace(messages=SimpleNamespace(create=create))
        return backend, calls

    def test_request_shape_status_and_computed_cost(self):
        usage = SimpleNamespace(input_tokens=1000, output_tokens=500, cache_creation_input_tokens=0,
                                cache_read_input_tokens=0)
        response = SimpleNamespace(content=[SimpleNamespace(type="thinking", thinking=""),
                                            SimpleNamespace(type="text", text='{"a": 1}')],
                                   usage=usage, model="claude-opus-5-5", stop_reason="end_turn", id="msg_1")
        backend, calls = self.backend(response)
        completion = backend.complete("system", "user", {"type": "object"})
        self.assertEqual((completion.text, completion.status, completion.response_id), ('{"a": 1}', "completed", "msg_1"))
        self.assertAlmostEqual(completion.cost_usd, (1000 * 4 + 500 * 20) / 1e6)
        self.assertEqual(calls[0]["output_config"], {"effort": "high", "format": {"type": "json_schema",
                                                                                 "schema": {"type": "object"}}})
        self.assertNotIn("thinking", calls[0])
        self.assertIsNone(backend.metadata()["refusal_fallback"])
        details = SimpleNamespace(category="reasoning_extraction", explanation="blocked")
        for stop, status in (("refusal", "refusal"), ("max_tokens", "incomplete")):
            backend, _ = self.backend(SimpleNamespace(content=[], usage=usage, model="claude-opus-5-5",
                                                      stop_reason=stop, id="msg_2", stop_details=details))
            completion = backend.complete("s", "u", {})
            self.assertEqual(completion.status, status)
            self.assertEqual(completion.routing and completion.routing["stop_details"]["category"],
                             "reasoning_extraction" if stop == "refusal" else None)

    def test_rejects_unpriced_models_and_sampling(self):
        from maze_bench.anthropic_backend import AnthropicMessagesBackend
        with self.assertRaises(ValueError):
            AnthropicMessagesBackend(ModelConfig("claude-unknown", "high"))
        with self.assertRaises(ValueError):
            AnthropicMessagesBackend(ModelConfig("claude-opus-5-5", "high", temperature=0.5))


if __name__ == "__main__":
    unittest.main()
