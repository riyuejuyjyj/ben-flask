from datetime import datetime, timedelta

import jwt
from flask import current_app


def generate_access_token(user):
    payload = {
        "username": user["username"],
        "userId": user["userId"],
        "roles": user.get("roles", []),
        "exp": datetime.utcnow() + timedelta(minutes=30),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, current_app.config["ACCESS_SECRET"], algorithm="HS256")


def generate_refresh_token(user):
    payload = {
        "username": user["username"],
        "exp": datetime.utcnow() + timedelta(days=7),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, current_app.config["REFRESH_SECRET"], algorithm="HS256")


def verify_access_token(token):
    try:
        return jwt.decode(token, current_app.config["ACCESS_SECRET"], algorithms=["HS256"])
    except Exception:
        return None


def verify_refresh_token(token):
    try:
        return jwt.decode(token, current_app.config["REFRESH_SECRET"], algorithms=["HS256"])
    except Exception:
        return None