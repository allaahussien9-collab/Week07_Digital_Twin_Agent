import os
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from agent import run_agent
class VisitorKeyTests(unittest.TestCase):
    @patch.dict(os.environ, {'OPENAI_API_KEY':''})
    def test_missing_key(self):
        self.assertIn('Enter your own',run_agent('hello',api_key=''))
    @patch('openai.OpenAI')
    def test_key_is_request_local(self, factory):
        client=factory.return_value
        client.chat.completions.create.return_value=NS(choices=[NS(message=NS(tool_calls=[],content='hello'))])
        with patch.dict(os.environ,{'OPENAI_API_KEY':'owner-placeholder'}):
            self.assertEqual(run_agent('hi',api_key='visitor-placeholder'),'hello')
            self.assertEqual(os.environ['OPENAI_API_KEY'],'owner-placeholder')
        self.assertEqual(factory.call_args.kwargs['api_key'],'visitor-placeholder')
        self.assertNotIn('visitor-placeholder',str(client.chat.completions.create.call_args))
    @patch('openai.OpenAI')
    def test_spend_limit_message(self,factory):
        class LimitError(Exception):
            status_code=429
            code='project_spend_limit_exceeded'
        factory.return_value.chat.completions.create.side_effect=LimitError()
        self.assertIn('spending',run_agent('hi',api_key='placeholder'))
if __name__=='__main__': unittest.main()
