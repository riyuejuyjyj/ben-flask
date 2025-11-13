from flask import request
from flask_restx import Namespace, fields, Resource

from utils.response_utils import response_error, response_success
from utils.auth_decorators import require_admin
from models import Role, AccessCode, User
from extensions import db


ns = Namespace("rbac")

role_payload = ns.model(
    "RolePayload",
    {"name": fields.String(required=True), "codes": fields.List(fields.String)},
)

assign_roles_payload = ns.model(
    "AssignRolesPayload",
    {"roles": fields.List(fields.String, required=True)},
)


@ns.route("/roles")
class RolesResource(Resource):
    @require_admin
    def get(self):
        items = []
        for r in Role.query.all():
            items.append({"id": r.id, "name": r.name, "codes": [c.code for c in r.codes]})
        return response_success(items)

    @require_admin
    @ns.expect(role_payload, validate=True)
    def post(self):
        p = request.get_json() or {}
        name = p.get("name")
        codes = p.get("codes") or []
        if Role.query.filter_by(name=name).first():
            return response_error(400, "role exists")
        role = Role(name=name)
        for code_str in codes:
            code = AccessCode.query.filter_by(code=code_str).first()
            if not code:
                code = AccessCode(code=code_str)
                db.session.add(code)
            role.codes.append(code)
        db.session.add(role)
        db.session.commit()
        return response_success({"id": role.id, "name": role.name, "codes": [c.code for c in role.codes]})


@ns.route("/roles/<int:role_id>")
class RoleItemResource(Resource):
    @require_admin
    def delete(self, role_id):
        role = Role.query.get(role_id)
        if not role:
            return response_error(404, "role not found")
        db.session.delete(role)
        db.session.commit()
        return response_success("")


@ns.route("/codes")
class CodesResource(Resource):
    @require_admin
    def get(self):
        items = [{"id": c.id, "code": c.code} for c in AccessCode.query.all()]
        return response_success(items)

    @require_admin
    def post(self):
        p = request.get_json() or {}
        code_str = p.get("code")
        if not code_str:
            return response_error(400, "code required")
        if AccessCode.query.filter_by(code=code_str).first():
            return response_error(400, "code exists")
        code = AccessCode(code=code_str)
        db.session.add(code)
        db.session.commit()
        return response_success({"id": code.id, "code": code.code})


@ns.route("/codes/<int:code_id>")
class CodeItemResource(Resource):
    @require_admin
    def delete(self, code_id):
        code = AccessCode.query.get(code_id)
        if not code:
            return response_error(404, "code not found")
        db.session.delete(code)
        db.session.commit()
        return response_success("")


@ns.route("/user/<string:username>/roles")
class UserRolesResource(Resource):
    @require_admin
    def get(self, username):
        user = User.query.filter_by(username=username).first()
        if not user:
            return response_error(404, "user not found")
        return response_success([r.name for r in user.roles_rel])

    @require_admin
    @ns.expect(assign_roles_payload, validate=True)
    def put(self, username):
        p = request.get_json() or {}
        new_roles = p.get("roles") or []
        user = User.query.filter_by(username=username).first()
        if not user:
            return response_error(404, "user not found")
        user.roles_rel.clear()
        for rn in new_roles:
            role = Role.query.filter_by(name=rn).first()
            if not role:
                role = Role(name=rn)
                db.session.add(role)
            user.roles_rel.append(role)
        user.roles = ",".join([r.name for r in user.roles_rel])
        db.session.commit()
        return response_success([r.name for r in user.roles_rel])