import os
import sys
import unittest

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../rplugin/python3"))
)

from anya.server.handlers import (
    _is_malformed_tool_json_error,
    _is_retryable_error,
    _retry_delay_seconds,
)


class TestMalformedToolJsonRetry(unittest.TestCase):
    def test_anthropic_stream_accumulator_value_error_is_detected(self):
        msg = (
            "Unable to parse tool parameter JSON from model. Please retry your "
            "request or adjust your prompt. Error: expected value at line 1 "
            'column 200. JSON: {"title": "Load linear skill", "use_venv": Tru'
        )
        self.assertTrue(_is_malformed_tool_json_error(ValueError(msg)))
        # It is intentionally not a generic retryable/network error.
        self.assertFalse(_is_retryable_error(ValueError(msg)))

    def test_agents_sdk_invalid_json_input_is_detected(self):
        err = Exception("Invalid JSON input for tool execute: {bad json")
        self.assertTrue(_is_malformed_tool_json_error(err))

    def test_wrapped_cause_is_detected(self):
        outer = RuntimeError("boom")
        outer.__cause__ = ValueError(
            "Unable to parse tool parameter JSON from model. Error: ..."
        )
        self.assertTrue(_is_malformed_tool_json_error(outer))

    def test_unrelated_errors_are_not_detected(self):
        self.assertFalse(_is_malformed_tool_json_error(RuntimeError("other")))
        self.assertFalse(_is_malformed_tool_json_error(ValueError("bad value")))

    def test_retry_delay_schedule(self):
        self.assertEqual(_retry_delay_seconds(1), 1.0)
        self.assertEqual(_retry_delay_seconds(2), 2.0)
        self.assertEqual(_retry_delay_seconds(3), 5.0)
        self.assertEqual(_retry_delay_seconds(99), 5.0)
