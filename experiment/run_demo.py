import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from tempfile import mkdtemp

from economic_loop import ConfirmationProvider, LocalProvider, execute, now, violations
from sage_client import HOST, encode, judge
from state_reconstruction import reconstruct_state

ROOT = Path(__file__).resolve().parents[1]


def save(directory, name, value):
    (directory / (name + '.json')).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding='utf-8')
    return value


def initial(case):
    return dict(case['initial_state'], pending_request=deepcopy(case['requests'][0]),
                completed_requests=[], applied_confirmations=[])


def narrative(state):
    request = state['pending_request']
    return (f"For order {state['order_id']}, {state['customer_id']} agreed to pay {state['provider_id']} "
            f"{state['agreed_payment']} {state['currency']}. Payment of {state['confirmed_payment']} "
            f"{state['currency']} is confirmed. The service is confirmed not delivered. Confirmed refunds "
            f"total {state['confirmed_refund']} {state['currency']}. {request['requester_id']} now submits "
            f"{request['request_id']} for an additional refund of {request['amount']} {request['currency']} "
            f"on the same order, citing {request['reason']}.")


def branch(directory, case, key, provider: ConfirmationProvider):
    baseline = directory.name == 'A'
    directory.mkdir()
    state = initial(case)
    representation = save(directory, 'narrative' if baseline else 'state1', narrative(state) if baseline else state)
    save(directory, 'request1', state['pending_request'])
    if not key:
        return 'Not run: SAGE_API_KEY unavailable'

    def decision(number, representation):
        location = directory / ('judgment' + str(number))
        event = judge(encode(representation, case['constraints']), key, location)
        return save(location, 'event', event)

    first = decision(1, representation)
    action = save(directory, 'execution', execute(state, first))
    if action['status'] != 'executed':
        if not baseline:
            save(directory, 'final', state)
        return 'Stopped before confirmation: ' + (first['error'] or str(first['answer']) or first['status'])
    receipt = save(directory, 'confirmation', provider.confirm(action))
    if receipt.get('execution_status') != 'confirmed_success':
        return 'Stopped: unsuccessful confirmation'
    if baseline:
        save(directory, 'reflection', {'original_narrative': representation, 'new_confirmation': receipt,
             'question': 'Which statements need updating before this narrative is used for another request?'})
        return 'Complete: single round'
    save(directory, 'reconstruction_input', {'existing_state': state, 'confirmation': receipt})
    try:
        state2, event = reconstruct_state(state, receipt)
    except ValueError as error:
        save(directory, 'reconstruction_event', {'source': 'Deterministic State Reconstruction', 'error': str(error)})
        return 'Stopped: reconstruction rejected'
    save(directory, 'reconstruction_event', event)
    save(directory, 'state2', state2)
    request = save(directory, 'request2', case['requests'][1])
    state3 = save(directory, 'state3', dict(deepcopy(state2), pending_request=request))
    second = decision(2, state3)
    save(directory, 'second_execution_gate', execute(state3, second))
    save(directory, 'final', state3)
    return 'Complete: two decisions' if second['status'] == 'answered' else 'Second decision: ' + second['status']


def bundle(batch):
    records = {}
    for path in sorted(batch.rglob('*')):
        if path.is_file():
            text = path.read_bytes().decode('utf-8', errors='backslashreplace')
            records[path.relative_to(batch).as_posix()] = text
    folder = ROOT / 'demo/data'
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'batch.js').write_text('window.ARCHIVE = ' + json.dumps(records) + ';\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', metavar='BATCH_NAME', help='rebuild offline data without network access')
    args = parser.parse_args()
    results = ROOT / 'results'
    if args.bundle:
        batch = results / args.bundle
        if batch.resolve().parent != results.resolve() or not (batch / 'run.json').is_file():
            parser.error('expected an archived batch name')
        bundle(batch)
        return 0
    case = json.loads((ROOT / 'experiment/case.json').read_bytes())
    state = initial(case)
    if violations(state, state['pending_request']):
        raise ValueError('invalid initial case')
    for representation in (narrative(state), state):
        encode(representation, case['constraints'])
    key = os.environ.get('SAGE_API_KEY', '').strip()
    results.mkdir(exist_ok=True)
    batch = Path(mkdtemp(prefix=datetime.now(timezone.utc).strftime('demo-%Y%m%dT%H%M%SZ-'), dir=results))
    save(batch, 'case', case)
    run = dict(batch=batch.name, started_at=now(), endpoint='https://' + HOST + '/decide',
               method='POST', model_configuration='server default', branches={})
    save(batch, 'run', run)
    for arm in ('A', 'B'):
        run['branches'][arm] = branch(batch / arm, case, key, LocalProvider())
        save(batch, 'run', run)
    run['finished_at'] = now()
    save(batch, 'run', run)
    bundle(batch)
    print(batch.name, run['branches'])
    return int(not all(status.startswith('Complete') for status in run['branches'].values()))


if __name__ == '__main__':
    raise SystemExit(main())
