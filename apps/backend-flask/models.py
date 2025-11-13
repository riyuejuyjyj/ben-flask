from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(64), unique=True, nullable=False)
    username = db.Column(db.String(64), unique=True, nullable=False)
    real_name = db.Column(db.String(128), nullable=False)
    avatar = db.Column(db.String(256))
    roles = db.Column(db.String(256))
    password_hash = db.Column(db.String(256))

    roles_rel = db.relationship(
        'Role', secondary='user_roles', backref=db.backref('users', lazy='dynamic')
    )

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


role_codes = db.Table(
    'role_codes',
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True),
    db.Column('code_id', db.Integer, db.ForeignKey('access_code.id'), primary_key=True),
)


user_roles = db.Table(
    'user_roles',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True),
)


class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    codes = db.relationship(
        'AccessCode', secondary=role_codes, backref=db.backref('roles', lazy='dynamic')
    )


class AccessCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(128), unique=True, nullable=False)


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(256), nullable=False)
    author = db.Column(db.String(128))
    isbn = db.Column(db.String(64), unique=True)
    published_date = db.Column(db.String(32))
    category = db.Column(db.String(64))
    status = db.Column(db.String(32), default='available')
    description = db.Column(db.Text)