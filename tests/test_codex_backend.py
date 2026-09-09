import json
from pathlib import Path
import unittest

from maze_bench.codex_backend import CodexBackend, CodexConfig
from maze_bench.providers import BackendError


class CodexBackendTests(unittest.TestCase):
    def backend(self):
        backend = CodexBackend.__new__(CodexBackend)
        backend.config = CodexConfig("test-model")
        backend.executable = "codex"
        backend.version = "test-cli"
        backend.mcp_names = ("connector.with.dots",)
        return backend

    def test_ephemeral_isolation_and_capabilities_are_explicit(self):
        command = self.backend().command(Path("/tmp/example"))
        self.assertIn("--ephemeral", command)
        self.assertIn("--output-schema", command)
        self.assertIn("features.shell_tool=false", command)
        self.assertIn("features.multi_agent=false", command)
        self.assertIn("web_search=\"disabled\"", command)
        self.assertIn("mcp_servers.\"connector.with.dots\".enabled=false", command)
        self.assertIn("project_doc_max_bytes=0", command)
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", command)

    def test_visible_answer_and_usage_without_reasoning(self):
        events = [{"type": "thread.started", "thread_id": "test-thread"},
                  {"type": "item.completed", "item": {"type": "reasoning", "text": "not retained"}},
                  {"type": "item.completed", "item": {"type": "agent_message", "text": "{}"}},
                  {"type": "turn.completed", "usage": {"input_tokens": 15, "output_tokens": 12,
                                                         "reasoning_output_tokens": 8}}]
        result = self.backend().decode("\n".join(json.dumps(event) for event in events))
        self.assertEqual(result.text, "{}")
        self.assertEqual(result.reasoning_tokens, 8)
        self.assertEqual(result.model_identity_source, "requested_cli_model")
        self.assertNotIn("not retained", json.dumps(result.record()))

    def test_tool_usage_or_failed_turn_blocks_inference(self):
        for event in ({"type": "item.started", "item": {"type": "command_execution"}},
                      {"type": "item.completed", "item": {"type": "mcp_tool_call"}},
                      {"type": "turn.failed"}):
            with self.assertRaises(BackendError):
                self.backend().decode(json.dumps(event))

    def test_unavailable_token_cap_is_not_claimed(self):
        metadata = self.backend().metadata()
        self.assertIsNone(metadata["generation_token_limit"])
        self.assertIsNone(metadata["temperature"])
        self.assertEqual(metadata["reasoning_effort"], "low")

    def test_auth_diagnostics_do_not_expose_arbitrary_log_text(self):
        details = CodexBackend.failure_details(
            "Unauthorized; stream disconnected; Authorization: Bearer sensitive-test-value", "HTTP 401")
        self.assertIn("authentication rejected", details)
        self.assertIn("HTTP 401", details)
        self.assertNotIn("sensitive-test-value", details)
        self.assertNotIn("Bearer", details)


if __name__ == "__main__":
    unittest.main()
