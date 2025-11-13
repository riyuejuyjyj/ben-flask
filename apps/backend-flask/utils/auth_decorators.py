from functools import wraps

from flask import request

from .jwt_utils import verify_access_token
from .response_utils import response_error


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return response_error(401, "Unauthorized Exception", "Unauthorized Exception")
        token = auth_header.split(" ", 1)[1]
        userinfo = verify_access_token(token)
        if not userinfo:
            return response_error(401, "Unauthorized Exception", "Unauthorized Exception")
        request.userinfo = userinfo
        return f(*args, **kwargs)
    return wrapper


def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return response_error(401, "Unauthorized Exception", "Unauthorized Exception")
        token = auth_header.split(" ", 1)[1]
        userinfo = verify_access_token(token)
        if not userinfo:
            return response_error(401, "Unauthorized Exception", "Unauthorized Exception")
        roles = userinfo.get("roles", [])
        if "admin" not in roles:
            return response_error(403, "Forbidden Exception", "Forbidden Exception")
        request.userinfo = userinfo
        return f(*args, **kwargs)
    return wrapper