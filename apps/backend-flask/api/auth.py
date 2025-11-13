from flask import make_response, request
from flask_restx import Namespace, fields, Resource

from utils.auth_decorators import require_auth
from utils.jwt_utils import (
    generate_access_token,
    generate_refresh_token,
    verify_refresh_token,
)
from utils.response_utils import response_error, response_success
from models import User


ns = Namespace("auth")

login_payload = ns.model(
    "LoginPayload",
    {
        "username": fields.String(required=True),
        "password": fields.String(required=True),
    },
)

register_payload = ns.model(
    "RegisterPayload",
    {
        "username": fields.String(required=True),
        "password": fields.String(required=True),
        "realName": fields.String(required=True),
        "avatar": fields.String,
        "roles": fields.List(fields.String),
    },
)

user_model = ns.model(
    "User",
    {
        "avatar": fields.String,
        "realName": fields.String,
        "roles": fields.List(fields.String),
        "userId": fields.String,
        "username": fields.String,
    },
)

login_data_model = ns.inherit(
    "LoginData",
    user_model,
    {"accessToken": fields.String},
)

response_login = ns.model(
    "ResponseLogin",
    {
        "code": fields.Integer,
        "data": fields.Nested(login_data_model),
        "error": fields.Raw,
        "message": fields.String,
    },
)

response_string = ns.model(
    "ResponseString",
    {
        "code": fields.Integer,
        "data": fields.String,
        "error": fields.Raw,
        "message": fields.String,
    },
)

response_codes = ns.model(
    "ResponseCodes",
    {
        "code": fields.Integer,
        "data": fields.List(fields.String),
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

USER_CODES = {
    "vben": ["base:list"],
    "admin": ["base:create", "base:delete", "base:update", "base:list"],
    "jack": ["base:update", "base:list"],
}


@ns.route("/login")
class LoginResource(Resource):
    @ns.expect(login_payload, validate=True)
    def post(self):
        payload = request.get_json(silent=True) or {}
        username = payload.get("username")
        password = payload.get("password")
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            resp = response_error(403, "Username or password is incorrect.")
            resp.delete_cookie("refresh_token")
            return resp
        roles = [r.name for r in user.roles_rel]
        data_map = {"username": user.username, "userId": user.user_id, "roles": roles}
        access_token = generate_access_token(data_map)
        refresh_token = generate_refresh_token(data_map)
        data = {
            "avatar": user.avatar,
            "realName": user.real_name,
            "roles": roles,
            "userId": user.user_id,
            "username": user.username,
            "accessToken": access_token,
        }
        resp = response_success(data)
        resp.set_cookie("refresh_token", refresh_token, httponly=True, samesite="Lax")
        return resp


@ns.route("/refresh")
class RefreshResource(Resource):
    def post(self):
        refresh_token = request.cookies.get("refresh_token")
        if not refresh_token:
            return response_error(403, "Forbidden Exception", "Forbidden Exception")
        data = verify_refresh_token(refresh_token)
        if not data:
            return response_error(403, "Forbidden Exception", "Forbidden Exception")
        user = User.query.filter_by(username=data.get("username")).first()
        if not user:
            return response_error(403, "Forbidden Exception", "Forbidden Exception")
        roles = [r.name for r in user.roles_rel]
        data_map = {"username": user.username, "userId": user.user_id, "roles": roles}
        access_token = generate_access_token(data_map)
        resp = make_response(access_token)
        resp.headers["Content-Type"] = "text/plain; charset=utf-8"
        resp.set_cookie("refresh_token", refresh_token, httponly=True, samesite="Lax")
        return resp


@ns.route("/logout")
class LogoutResource(Resource):
    def post(self):
        resp = response_success("")
        if request.cookies.get("refresh_token"):
            resp.delete_cookie("refresh_token")
        return resp


@ns.route("/codes")
class CodesResource(Resource):
    @require_auth
    def get(self):
        username = request.userinfo.get("username")
        user = User.query.filter_by(username=username).first()
        codes = []
        if user:
            for r in user.roles_rel:
                for c in r.codes:
                    if c.code not in codes:
                        codes.append(c.code)
        return response_success(codes)


@ns.route("/register")
class RegisterResource(Resource):
    @ns.expect(register_payload, validate=True)
    def post(self):
        p = request.get_json() or {}
        username = p.get("username")
        password = p.get("password")
        real_name = p.get("realName")
        avatar = p.get("avatar")
        role_names = p.get("roles") or []
        if User.query.filter_by(username=username).first():
            return response_error(400, "user exists")
        user = User(
            user_id=str(User.query.count() + 1),
            username=username,
            real_name=real_name,
            avatar=avatar,
        )
        user.set_password(password)
        from models import Role
        for rn in role_names:
            role = Role.query.filter_by(name=rn).first()
            if not role:
                role = Role(name=rn)
                from extensions import db
                db.session.add(role)
            user.roles_rel.append(role)
        user.roles = ",".join([r.name for r in user.roles_rel])
        from extensions import db
        db.session.add(user)
        db.session.commit()
        return response_success({"username": user.username, "userId": user.user_id})