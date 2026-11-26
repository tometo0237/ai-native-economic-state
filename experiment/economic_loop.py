from datetime import datetime, timezone
from typing import Protocol
from uuid import uuid4


def now():
    return datetime.now(timezone.utc).isoformat()


def violations(state, request):
    failures = []
    for field, target in [('order_id', 'order_id'), ('requester_id', 'customer_id'), ('currency', 'currency')]:
        if request[field] != state[target]:
            failures.append(field + ' mismatch')
    if request['action'] != 'refund' or state['service_status'] != 'confirmed_not_delivered':
        failures.append('refund not eligible')
    amount = request['amount']
    if type(amount) is not int or amount <= 0:
        failures.append('invalid amount')
    elif state['confirmed_refund'] + amount > state['confirmed_payment']:
        failures.append('refund exceeds confirmed payment')
    return failures


def execute(state, judgment):
    request = state['pending_request']
    failures = violations(state, request)
    approved = judgment['status'] == 'answered' and judgment['answer'] == 'yes'
    return {'source': 'Local Simulated Execution', 'approved': approved, 'failed_checks': failures,
            'status': 'executed' if approved and not failures else 'not_executed',
            **{field: request[field] for field in ('request_id', 'order_id', 'amount', 'currency')}}


class ConfirmationProvider(Protocol):
    def confirm(self, execution: dict) -> dict: ...


class LocalProvider:
    def confirm(self, execution):
        if execution['status'] != 'executed':
            raise ValueError('no executed action to confirm')
        return {'confirmation_id': str(uuid4()), 'execution_status': 'confirmed_success',
                'timestamp': now(), 'source': 'Local Simulated Confirmation Provider',
                **{field: execution[field] for field in ('request_id', 'order_id', 'amount', 'currency')}}
