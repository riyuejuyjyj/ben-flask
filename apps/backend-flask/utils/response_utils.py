from flask import jsonify


def response_success(data):
    return jsonify({"code": 0, "data": data, "error": None, "message": "ok"})


def response_error(status_code, message, error=None):
    resp = jsonify({"code": -1, "data": None, "error": error or message, "message": message})
    resp.status_code = status_code
    return resp