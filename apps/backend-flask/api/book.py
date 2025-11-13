from flask import request
from flask_restx import Namespace, fields, Resource

from extensions import db
from models import Book
from utils.auth_decorators import require_admin, require_auth
from utils.response_utils import response_error, response_success


ns = Namespace("book")

book_model = ns.model(
    "Book",
    {
        "id": fields.Integer,
        "title": fields.String(required=True),
        "author": fields.String,
        "isbn": fields.String,
        "published_date": fields.String,
        "category": fields.String,
        "status": fields.String,
        "description": fields.String,
    },
)

book_payload = ns.model(
    "BookPayload",
    {
        "title": fields.String(required=True),
        "author": fields.String,
        "isbn": fields.String,
        "published_date": fields.String,
        "category": fields.String,
        "status": fields.String,
        "description": fields.String,
    },
)


def serialize_book(b: Book):
    return {
        "id": b.id,
        "title": b.title,
        "author": b.author,
        "isbn": b.isbn,
        "published_date": b.published_date,
        "category": b.category,
        "status": b.status,
        "description": b.description,
    }


@ns.route("/items")
class BookListResource(Resource):
    @require_auth
    def get(self):
        keyword = request.args.get("keyword", type=str, default=None)
        page = request.args.get("page", type=int, default=1)
        page_size = request.args.get("pageSize", type=int, default=10)
        query = Book.query
        if keyword:
            like = f"%{keyword}%"
            query = query.filter(
                db.or_(Book.title.ilike(like), Book.author.ilike(like), Book.isbn.ilike(like))
            )
        total = query.count()
        items = query.order_by(Book.id.desc()).offset((page - 1) * page_size).limit(page_size)
        return response_success({"items": [serialize_book(b) for b in items], "total": total})

    @require_admin
    @ns.expect(book_payload, validate=True)
    def post(self):
        p = request.get_json() or {}
        title = p.get("title")
        isbn = p.get("isbn")
        if not title:
            return response_error(400, "title required")
        if isbn and Book.query.filter_by(isbn=isbn).first():
            return response_error(400, "isbn exists")
        b = Book(
            title=title,
            author=p.get("author"),
            isbn=isbn,
            published_date=p.get("published_date"),
            category=p.get("category"),
            status=p.get("status") or "available",
            description=p.get("description"),
        )
        db.session.add(b)
        db.session.commit()
        return response_success(serialize_book(b))


@ns.route("/items/<int:book_id>")
class BookItemResource(Resource):
    @require_auth
    def get(self, book_id: int):
        b = Book.query.get(book_id)
        if not b:
            return response_error(404, "book not found")
        return response_success(serialize_book(b))

    @require_admin
    @ns.expect(book_payload, validate=True)
    def put(self, book_id: int):
        b = Book.query.get(book_id)
        if not b:
            return response_error(404, "book not found")
        p = request.get_json() or {}
        for key in [
            "title",
            "author",
            "isbn",
            "published_date",
            "category",
            "status",
            "description",
        ]:
            val = p.get(key)
            if val is not None:
                setattr(b, key, val)
        # isbn uniqueness check
        if b.isbn:
            exists = Book.query.filter(Book.isbn == b.isbn, Book.id != b.id).first()
            if exists:
                return response_error(400, "isbn exists")
        db.session.add(b)
        db.session.commit()
        return response_success(serialize_book(b))

    @require_admin
    def delete(self, book_id: int):
        b = Book.query.get(book_id)
        if not b:
            return response_error(404, "book not found")
        db.session.delete(b)
        db.session.commit()
        return response_success("")