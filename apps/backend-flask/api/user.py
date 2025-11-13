from flask import request
from flask_restx import Namespace, fields, Resource

from utils.auth_decorators import require_auth
from utils.response_utils import response_error, response_success
from models import User


ns = Namespace("user")

user_model = ns.model(
    "UserInfo",
    {
        "avatar": fields.String,
        "realName": fields.String,
        "roles": fields.List(fields.String),
        "userId": fields.String,
        "username": fields.String,
    },
)

response_user = ns.model(
    "ResponseUserInfo",
    {
        "code": fields.Integer,
        "data": fields.Nested(user_model),
        "error": fields.Raw,
        "message": fields.String,
    },
)

USERS = [
    {
        "avatar": "https://unpkg.com/@vbenjs/static-source@0.1.7/source/avatar-v1.webp",
        "realName": "Vben",
        "roles": ["user"],
        "userId": "1",
        "username": "vben",
        "password": "vben",
    },
    {
        "avatar": "https://unpkg.com/@vbenjs/static-source@0.1.7/source/avatar-v2.webp",
        "realName": "Admin",
        "roles": ["admin"],
        "userId": "2",
        "username": "admin",
        "password": "admin",
    },
    {
        "avatar": "https://unpkg.com/@vbenjs/static-source@0.1.7/source/avatar-v3.webp",
        "realName": "Jack",
        "roles": ["test"],
        "userId": "3",
        "username": "jack",
        "password": "jack",
    },
]


@ns.route("/info")
class UserInfoResource(Resource):
    @require_auth
    def get(self):
        username = request.userinfo.get("username")
        user = User.query.filter_by(username=username).first()
        if not user:
            return response_error(403, "Forbidden Exception", "Forbidden Exception")
        data = {
            "avatar": user.avatar,
            "realName": user.real_name,
            "roles": [r.name for r in user.roles_rel],
            "userId": user.user_id,
            "username": user.username,
        }
        return response_success(data)