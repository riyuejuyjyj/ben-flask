from flask import Flask
from flask_cors import CORS

from config import Config
from extensions import api, db, migrate
from api.auth import ns as auth_ns
from api.user import ns as user_ns
from api.rbac import ns as rbac_ns
from api.book import ns as book_ns
from api.menu import ns as menu_ns
from models import User, Book
from extensions import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, supports_credentials=True)
    db.init_app(app)
    migrate.init_app(app, db)
    api.init_app(app)
    api.add_namespace(auth_ns, path="/auth")
    api.add_namespace(user_ns, path="/user")
    api.add_namespace(rbac_ns, path="/rbac")
    api.add_namespace(book_ns, path="/book")
    api.add_namespace(menu_ns, path="/menu")
    with app.app_context():
        db.create_all()
        seed_users()
        seed_books()
    return app


def seed_users():
    data = [
        {
            "avatar": "https://unpkg.com/@vbenjs/static-source@0.1.7/source/avatar-v1.webp",
            "real_name": "Vben",
            "roles": ["user"],
            "user_id": "1",
            "username": "vben",
            "password": "123456",
        },
        {
            "avatar": "https://unpkg.com/@vbenjs/static-source@0.1.7/source/avatar-v2.webp",
            "real_name": "Admin",
            "roles": ["admin"],
            "user_id": "2",
            "username": "admin",
            "password": "123456",
        },
        {
            "avatar": "https://unpkg.com/@vbenjs/static-source@0.1.7/source/avatar-v3.webp",
            "real_name": "Jack",
            "roles": ["test"],
            "user_id": "3",
            "username": "jack",
            "password": "123456",
        },
    ]
    for u in data:
        if not User.query.filter_by(username=u["username"]).first():
            user = User(
                user_id=u["user_id"],
                username=u["username"],
                real_name=u["real_name"],
                avatar=u["avatar"],
                roles=",".join(u["roles"]),
            )
            user.set_password(u["password"])
            db.session.add(user)
    db.session.commit()

    from models import Role, AccessCode
    codes_map = {
        "admin": ["base:create", "base:delete", "base:update", "base:list"],
        "test": ["base:update", "base:list"],
        "user": ["base:list"],
    }
    for role_name, codes in codes_map.items():
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
        for c in codes:
            code = AccessCode.query.filter_by(code=c).first()
            if not code:
                code = AccessCode(code=c)
                db.session.add(code)
            if code not in role.codes:
                role.codes.append(code)
        db.session.add(role)
    for u in User.query.all():
        u.roles_rel.clear()
        for rn in (u.roles.split(",") if u.roles else []):
            r = Role.query.filter_by(name=rn).first()
            if r and r not in u.roles_rel:
                u.roles_rel.append(r)
        u.roles = ",".join([r.name for r in u.roles_rel])
        u.set_password("123456")
        db.session.add(u)
    db.session.commit()


def seed_books():
    # 如果已有数据则不重复插入
    if Book.query.count() > 0:
        return
    samples = [
        {
            "title": "Vue3 实战",
            "author": "张三",
            "isbn": "978-7-000-00001-0",
            "published_date": "2023-01-01",
            "category": "前端",
            "status": "available",
            "description": "一本关于Vue3的书",
        },
        {
            "title": "Flask 开发指南",
            "author": "李四",
            "isbn": "978-7-000-00002-7",
            "published_date": "2022-08-10",
            "category": "后端",
            "status": "available",
            "description": "使用 Flask 构建后端接口",
        },
    ]
    for p in samples:
        b = Book(
            title=p["title"],
            author=p.get("author"),
            isbn=p.get("isbn"),
            published_date=p.get("published_date"),
            category=p.get("category"),
            status=p.get("status") or "available",
            description=p.get("description"),
        )
        db.session.add(b)
    db.session.commit()


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000)