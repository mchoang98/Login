from flask import jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db


def register_auth_routes(app):
    @app.route("/api/signup", methods=["POST"])
    def signup():
        data = request.get_json()

        full_name = data.get("full_name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        class_name = data.get("class_name", "").strip()

        if not full_name or not email or not password:
            return jsonify({
                "message": "Vui lòng nhập đầy đủ thông tin."
            }), 400

        if len(password) < 6:
            return jsonify({
                "message": "Mật khẩu phải có ít nhất 6 ký tự."
            }), 400

        with get_db() as conn:
            user = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if user:
                return jsonify({
                    "message": "Email đã được sử dụng."
                }), 409

            password_hash = generate_password_hash(password)

            conn.execute(
                """
                INSERT INTO users (
                    full_name,
                    email,
                    password,
                    class_name
                )
                VALUES (?, ?, ?, ?)
                """,
                (full_name, email, password_hash, class_name)
            )

        return jsonify({
            "message": "Đăng ký thành công."
        }), 201

    @app.route("/api/login", methods=["POST"])
    def login():
        data = request.get_json()

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not email or not password:
            return jsonify({
                "message": "Vui lòng nhập email và mật khẩu."
            }), 400

        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        if not user or not check_password_hash(user["password"], password):
            return jsonify({
                "message": "Email hoặc mật khẩu không đúng."
            }), 401

        return jsonify({
            "message": "Đăng nhập thành công.",
            "user": {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "class_name": user["class_name"]
            }
        }), 200

    @app.route("/api/forgot-password", methods=["POST"])
    def forgot_password():
        data = request.get_json()
        email = data.get("email", "").strip().lower()

        if not email:
            return jsonify({
                "message": "Vui lòng nhập email."
            }), 400

        return jsonify({
            "message": (
                "Nếu email tồn tại trong hệ thống, "
                "liên kết đặt lại mật khẩu sẽ được gửi."
            )
        }), 200
