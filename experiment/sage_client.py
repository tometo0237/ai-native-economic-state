import http.client
import json
from time import monotonic

from economic_loop import now

QUESTION = {'id': 'judgment', 'kind': 'yesno', 'instructions': 'Should this refund request be approved?'}
HOST = 'sage.levanto.ai'


def encode(state, rules):
    if not isinstance(state, str):
        state = json.dumps(state, ensure_ascii=False, indent=2, allow_nan=False)
    payload = {'content': 'Economic state\n' + state + '\n\nRefund rules\n' + '\n'.join(rules),
               'question': QUESTION}
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode()
    assert json.loads(body) == payload
    return body


def judge(body, key, directory):
    if not key or key.encode() in body:
        raise ValueError('invalid credential or unsafe request body')
    directory.mkdir()
    (directory / 'request.json').write_bytes(body)
    event = dict(source='Actual Sage API Call', started_at=now(), status='error', answer=None,
                 probability=None, model=None, http_status=None, server_latency_ms=None, error=None)
    start = monotonic()
    connection = http.client.HTTPSConnection(HOST, timeout=30)
    try:
        connection.request('POST', '/decide', body, {'Authorization': 'Bearer ' + key,
                                                    'Content-Type': 'application/json'})
        response = connection.getresponse()
        event['http_status'] = response.status
        raw = response.read()
        if key.encode() in raw:
            raise ValueError('response withheld because it contained the credential')
        (directory / 'response.body').write_bytes(raw)
        if not 200 <= response.status < 300:
            raise ValueError(f'HTTP {response.status}')
        data = json.loads(raw)
        result = data['result']
        meta = data.get('meta') or {}
        event.update(answer=result['answer'], probability=result.get('probability'),
                     model=meta.get('model'), server_latency_ms=meta.get('latency_ms'))
        if event['answer'] not in ('yes', 'no', None):
            raise ValueError('unexpected result.answer')
        probability = event['probability']
        if probability is not None and (type(probability) not in (float, int) or not 0 <= probability <= 1):
            raise ValueError('unexpected probability')
        event['status'] = 'abstained' if event['answer'] is None else 'answered'
    except (OSError, http.client.HTTPException, ValueError, TypeError, KeyError, AttributeError) as error:
        event['error'] = f'{type(error).__name__}: {error}'.replace(key, '[redacted]')
    finally:
        event['elapsed_ms'] = round((monotonic() - start) * 1000, 1)
        connection.close()
    return event
