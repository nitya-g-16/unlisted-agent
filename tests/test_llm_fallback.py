import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from agents import llm

class TemporaryError(Exception):
    status_code = 503

class FallbackTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'GEMINI_API_KEY':'test', 'LLM_FALLBACK_MODEL':'gemini/backup'})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"ok":true}'))])

    @patch('agents.llm.time.sleep')
    def test_fallback(self, sleep):
        with patch('agents.llm.completion', side_effect=[TemporaryError(), TemporaryError(), self.response]) as call:
            self.assertEqual(llm.call_llm('s','u'), {'ok':True})
            self.assertEqual([c.kwargs['model'] for c in call.call_args_list], [llm.MODEL,llm.MODEL,'gemini/backup'])
            self.assertEqual(call.call_args.kwargs['response_format'], {'type':'json_object'})

    def test_success(self):
        with patch('agents.llm.completion', return_value=self.response) as call:
            llm.call_llm('s','u')
            call.assert_called_once()

    def test_permanent_error(self):
        with patch('agents.llm.completion', side_effect=ValueError()) as call:
            with self.assertRaises(ValueError): llm.call_llm('s','u')
            call.assert_called_once()

    @patch('agents.llm.time.sleep')
    def test_exhausted(self, sleep):
        with patch('agents.llm.completion', side_effect=TemporaryError()) as call:
            with self.assertRaises(llm.LLMUnavailableError): llm.call_llm('s','u')
            self.assertEqual(call.call_count,3)
