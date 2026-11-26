from copy import deepcopy

from economic_loop import violations


def reconstruct_state(existing_state, confirmation):
    identifier = confirmation.get('confirmation_id')
    if not isinstance(identifier, str) or not identifier.strip():
        raise ValueError('missing confirmation ID')
    if identifier in existing_state['applied_confirmations']:
        raise ValueError('duplicate confirmation')
    if confirmation.get('execution_status') != 'confirmed_success':
        raise ValueError('execution not confirmed')
    request = existing_state['pending_request']
    if not request or any(confirmation.get(field) != request[field] for field in
                          ('request_id', 'order_id', 'currency', 'amount')):
        raise ValueError('confirmation does not match pending request')
    if type(confirmation['amount']) is not int or violations(existing_state, request):
        raise ValueError('invalid refund or confirmed payment limit exceeded')
    updated = deepcopy(existing_state)
    updated['confirmed_refund'] += confirmation['amount']
    updated['completed_requests'].append(updated['pending_request']['request_id'])
    updated['pending_request'] = None
    updated['applied_confirmations'].append(identifier)
    return updated, {'source': 'Deterministic State Reconstruction', 'confirmation_id': identifier,
                     'changed_fields': [key for key in updated if updated[key] != existing_state[key]]}
