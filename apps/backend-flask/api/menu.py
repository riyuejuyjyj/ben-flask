from flask_restx import Namespace, Resource

from utils.auth_decorators import require_auth
from utils.response_utils import response_success


ns = Namespace("menu")


@ns.route("/all")
class MenuAllResource(Resource):
    @require_auth
    def get(self):
        menus = [
            {
                "name": "Library",
                "path": "/library",
                "component": "BasicLayout",
                "meta": {
                    "title": "图书管理",
                    "icon": "lucide:book-open",
                },
                "children": [
                    {
                        "name": "Books",
                        "path": "/library/books",
                        "component": "/views/book/index.vue",
                        "meta": {
                            "title": "图书列表",
                        },
                    }
                ],
            }
        ]
        return response_success(menus)