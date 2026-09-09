from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.environment import EnvironmentConfig, MazeEnvironment
from maze_bench.llm_runner import MemoryConfig, run_llm_episode
from maze_bench.micro import micro_world
from maze_bench.providers import (BackendError, Completion, ModelConfig,
                                  OpenAIResponsesBackend, OpenRouterResponsesBackend)


class ProviderTests(unittest.TestCase):
    def test_requests_are_stateless_without_tools_or_reasoning_reinjection(self):
        config = ModelConfig("test-model", "low", 1024)
        with patch.dict("os.environ", {"TEST_API_KEY": "fake-test-value"}):
            backend = OpenAIResponsesBackend(config, api_key_env="TEST_API_KEY")
            body = backend.request_body("system", "visible observation", {"type": "object"})
            self.assertFalse(body["store"])
            self.assertEqual(body["tools"], [])
            self.assertNotIn("previous_response_id", body)
            self.assertNotIn("conversation", body)
            self.assertNotIn("fake-test-value", json.dumps(body))
            self.assertNotIn("fake-test-value", json.dumps(backend.metadata()))
            self.assertEqual(body["reasoning"], {"effort": "low"})

    def test_only_visible_output_and_usage_are_retained(self):
        response = {"model": "snapshot", "status": "completed", "id": "resp-test",
                    "output": [{"type": "reasoning", "summary": [{"text": "private reasoning"}]},
                               {"type": "message", "content": [{"type": "output_text", "text": "{}"}]}],
                    "usage": {"input_tokens": 10, "output_tokens": 5,
                              "output_tokens_details": {"reasoning_tokens": 3}}}
        completion = OpenAIResponsesBackend.decode(response)
        self.assertEqual(completion.text, "{}")
        self.assertEqual(completion.model, "snapshot")
        self.assertEqual(completion.reasoning_tokens, 3)
        self.assertNotIn("private reasoning", json.dumps(completion.record()))

    def test_missing_credential_fails_before_any_network_call(self):
        with patch.dict("os.environ", {}, clear=True), patch("urllib.request.urlopen") as send:
            with self.assertRaises(BackendError):
                OpenAIResponsesBackend(ModelConfig("test-model"))
            send.assert_not_called()

    def test_http_wire_format_and_no_secret_in_metadata(self):
        response = {"model": "snapshot", "status": "completed", "output": [], "usage": {}}
        with patch.dict("os.environ", {"TEST_API_KEY": "fake-test-value"}):
            backend = OpenAIResponsesBackend(ModelConfig("test-model"), api_key_env="TEST_API_KEY")
            with patch("urllib.request.urlopen", return_value=BytesIO(json.dumps(response).encode())) as send:
                result = backend.complete("system", "input", {"type": "object"})
            request = send.call_args.args[0]
            self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
            self.assertEqual(json.loads(request.data)["input"], "input")
            self.assertEqual(result.model, "snapshot")


class OpenRouterTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict("os.environ", {"OPENROUTER_API_KEY": "fake-router-secret"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.backend = OpenRouterResponsesBackend(ModelConfig("openai/gpt-5.6-luna"))
        self.response = {
            "model": "openai/gpt-5.6-luna", "status": "completed", "output": [],
            "usage": {"cost": .001},
            "openrouter_metadata": {
                "requested": "openai/gpt-5.6-luna", "strategy": "direct", "attempt": 1,
                "endpoints": {"available": [{"provider": "OpenAI", "model": "openai/gpt-5.6-luna", "selected": True}]},
                "pipeline": []}}

    def test_single_provider_no_fallback_plugins_and_routing_header(self):
        body = self.backend.request_body("system", "input", {})
        self.assertEqual(body["provider"]["only"], ["openai"])
        self.assertFalse(body["provider"]["allow_fallbacks"])
        self.assertTrue(body["provider"]["require_parameters"])
        self.assertEqual(body["plugins"], [])
        self.assertEqual(self.backend.extra_headers(), {"X-OpenRouter-Metadata": "enabled"})
        self.assertNotIn("fake-router-secret", json.dumps(self.backend.metadata()))

    def test_cost_and_auditable_identity_are_retained(self):
        result = self.backend.decode(self.response)
        self.assertEqual(result.provider, "OpenAI")
        self.assertEqual(result.cost_usd, .001)
        self.assertEqual(result.model_identity_source, "openrouter_response_slug")

    def test_missing_metadata_changed_model_fallback_and_transforms_rejected(self):
        for mutation in ("missing", "model", "attempt", "transform", "provider"):
            with self.subTest(mutation=mutation):
                response = json.loads(json.dumps(self.response))
                if mutation == "missing":
                    del response["openrouter_metadata"]
                elif mutation == "model":
                    response["model"] = "another-model"
                elif mutation == "attempt":
                    response["openrouter_metadata"]["attempt"] = 2
                elif mutation == "transform":
                    response["openrouter_metadata"]["pipeline"] = [{"type": "context_compression"}]
                else:
                    response["openrouter_metadata"]["endpoints"]["available"][0]["provider"] = "another-provider"
                with self.assertRaises(BackendError):
                    self.backend.decode(response)


class QuestRunnerTests(unittest.TestCase):
    def test_invalid_memory_and_output_each_cost_one_step_and_preserve_notes(self):
        class ScriptedBackend:
            def __init__(self):
                self.calls = []
                self.responses = iter([
                    json.dumps({"action": {"action": "declare_home"}, "scratchpad": "ok"}),
                    json.dumps({"action": {"action": "declare_home"}, "scratchpad": "too long"}),
                    json.dumps({"action": {"action": "move", "exit": "bad"}, "scratchpad": "no"}),
                    "not json",
                ])

            def metadata(self):
                return {"is_language_model": False, "backend": "test-double"}

            def complete(self, system, user, schema):
                self.calls.append(json.loads(user))
                return Completion(next(self.responses), "test-double", input_tokens=10, output_tokens=5)

        backend = ScriptedBackend()
        environment = MazeEnvironment(micro_world(), EnvironmentConfig(step_budget=4))
        with tempfile.TemporaryDirectory() as temporary:
            report = run_llm_episode(environment, backend, Path(temporary) / "quest", MemoryConfig(1, 2))
        self.assertEqual(environment.steps, 4)
        self.assertEqual(environment.invalid_actions, 4)
        self.assertEqual(report["calls"], 4)
        self.assertEqual(report["model_response_errors"], 3)
        self.assertEqual(report["output_tokens"], 20)
        self.assertEqual([call["scratchpad"] for call in backend.calls], ["", "ok", "ok", "ok"])
        self.assertEqual(len(backend.calls[-1]["last_interactions"]), 1)
        self.assertNotIn("too long", json.dumps(backend.calls[-1]))


if __name__ == "__main__":
    unittest.main()
