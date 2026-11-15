from flask import jsonify

def api_response(data=None, message=None, status_code=200, success=True, **kwargs):
    """Formats standardized API success/info responses."""
    payload = {
        'success': success,
        'status_code': status_code,
    }
    if message is not None:
        payload['message'] = message
    if data is not None:
        payload['data'] = data
    for k, v in kwargs.items():
        payload[k] = v
    return jsonify(payload), status_code

def api_error(message='An error occurred', status_code=400, errors=None, **kwargs):
    """Formats standardized API error responses."""
    payload = {
        'success': False,
        'status_code': status_code,
        'message': message,
    }
    if errors is not None:
        payload['errors'] = errors
    for k, v in kwargs.items():
        payload[k] = v
    return jsonify(payload), status_code
