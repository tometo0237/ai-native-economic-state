from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from economic_loop import LocalProvider, execute
from run_demo import ROOT, branch, initial
from sage_client import encode, QUESTION
from state_reconstruction import reconstruct_state


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((ROOT / 'experiment/case.json').read_bytes())
        self.state = initial(self.case)
        self.provider = LocalProvider()
        self.yes = {'status': 'answered', 'answer': 'yes', 'error': None}
        self.receipt = self.provider.confirm(execute(self.state, self.yes))

    def test_success_preserves_input(self):
        before = deepcopy(self.state)
        after, event = reconstruct_state(self.state, self.receipt)
        self.assertEqual(self.state, before)
        self.assertEqual(after['confirmed_refund'], 20)
        self.assertIsNone(after['pending_request'])
        self.assertEqual(after['completed_requests'], ['REFUND-001'])
        self.assertEqual(set(event['changed_fields']), {'confirmed_refund','pending_request','applied_confirmations','completed_requests'})
        self.assertEqual((after, event), reconstruct_state(self.state, self.receipt))

    def test_invalid_confirmations(self):
        for changes in [dict(execution_status='failed'), dict(order_id='another'), dict(currency='USD'),
                        dict(amount=19), dict(amount=20.0), dict(request_id='another')]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                reconstruct_state(self.state, dict(self.receipt, **changes))

    def test_duplicate(self):
        after, _ = reconstruct_state(self.state, self.receipt)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            reconstruct_state(after, self.receipt)

    def test_overpayment(self):
        with self.assertRaisesRegex(ValueError, 'limit'):
            reconstruct_state(dict(self.state, confirmed_refund=1), self.receipt)

    def test_call_topology_and_exact_inputs(self):
        def offline(body, key, location):
            location.mkdir()
            return self.yes
        with tempfile.TemporaryDirectory() as temp, patch('run_demo.judge', side_effect=offline) as calls:
            root = Path(temp)
            for arm in ('A', 'B'):
                branch(root / arm, self.case, 'unit-test', self.provider)
            self.assertEqual([call.args[2].relative_to(root).as_posix() for call in calls.call_args_list],
                             ['A/judgment1','B/judgment1','B/judgment2'])
            states = [json.loads((root / 'B' / f'state{num}.json').read_bytes()) for num in (1, 2, 3)]
            self.assertEqual(states[2], dict(states[1], pending_request=self.case['requests'][1]))
            for index, state in [(1, states[0]), (2, states[2])]:
                self.assertEqual(calls.call_args_list[index].args[0], encode(state, self.case['constraints']))
            self.assertEqual(json.loads(calls.call_args.args[0])['question'], QUESTION)
            self.assertEqual(json.loads((root/'B/second_execution_gate.json').read_bytes())['status'], 'not_executed')

    def test_nonaffirmative_stops(self):
        for answer, status in [('no','answered'), (None,'abstained'), ('yes','error')]:
            with tempfile.TemporaryDirectory() as temp, patch('run_demo.judge', return_value={
                    'answer': answer, 'status': status, 'error': None}) as call:
                folder = Path(temp) / 'B'
                def offline(body, key, location):
                    location.mkdir()
                    return call.return_value
                call.side_effect = offline
                branch(folder, self.case, 'unit-test', self.provider)
                self.assertEqual(call.call_count, 1)
                self.assertFalse((folder/'state2.json').exists())
                self.assertFalse((folder/'confirmation.json').exists())
