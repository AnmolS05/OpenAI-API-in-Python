import runpy
import unittest
from unittest.mock import MagicMock, patch


class ExampleTests(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.create = self.client.chat.completions.create
        self.create.return_value.choices[0].message.content = 'reply'
        self.modules = patch.dict('sys.modules', {
            'dotenv': MagicMock(), 'openai': MagicMock(OpenAI=lambda: self.client)
        })
        self.modules.start()
        self.addCleanup(self.modules.stop)

    @patch('builtins.print')
    def test_chat_history_and_exit(self, output):
        with patch('builtins.input', side_effect=['one', 'two', 'QUIT']):
            runpy.run_path('02_interactive_script.py')['run_chatbot']()
        self.assertEqual(self.create.call_count, 2)
        messages = self.create.call_args.kwargs['messages']
        self.assertEqual([m['content'] for m in messages[1:]], ['one', 'reply', 'two', 'reply'])

    @patch('builtins.print')
    def test_temperature_sweep_survives_one_failure(self, output):
        self.create.side_effect = [ValueError('offline'), self.create.return_value]
        runpy.run_path('03_temperature_comparison.py')['compare_temperatures']('hello', [0, 1])
        self.assertEqual([c.kwargs['temperature'] for c in self.create.call_args_list], [0, 1])
        self.assertIn('reply', str(output.call_args_list))
