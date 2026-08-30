from flask import jsonify

from database import get_db


def register_user_routes(app):
    @app.route("/api/users", methods=["GET"])
    def get_users():
        with get_db() as conn:
            users = conn.execute("""
                SELECT id, full_name, email, class_name
                FROM users
            """).fetchall()

        result = [
            {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "class_name": user["class_name"]
            }
            for user in users
        ]

        return jsonify(result)
