import json

from flask import jsonify, request

from categories import serialize_article, serialize_topic
from database import get_db


def register_article_routes(app):
    @app.route("/api/articles", methods=["GET"])
    def get_articles():
        with get_db() as conn:
            topics = conn.execute("""
                SELECT id, name, image, article_count
                FROM topics
                ORDER BY article_count DESC
            """).fetchall()
            articles = conn.execute("""
                SELECT id, subject, title, summary, image, author_name,
                       author_avatar, published_at, view_count, is_saved
                FROM posts
                ORDER BY id DESC
            """).fetchall()

        return jsonify({
            "topics": [serialize_topic(topic) for topic in topics],
            "articles": [serialize_article(article) for article in articles],
        })

    @app.route("/api/articles/<int:article_id>", methods=["GET"])
    def get_article_detail(article_id):
        with get_db() as conn:
            article = conn.execute("""
                SELECT id, subject, title, summary, image, author_name,
                       author_avatar, author_class, published_at, view_count,
                       is_saved, read_time, content
                FROM posts
                WHERE id = ?
            """, (article_id,)).fetchone()

            if article is None:
                return jsonify({"message": "Không tìm thấy bài viết."}), 404

            related = conn.execute("""
                SELECT id, subject, title, summary, image, author_name,
                       author_avatar, published_at, view_count, is_saved
                FROM posts
                WHERE id != ?
                ORDER BY (subject = ?) DESC, id DESC
                LIMIT 4
            """, (article_id, article["subject"])).fetchall()

        detail = serialize_article(article)
        try:
            detail["content"] = json.loads(article["content"] or "[]")
        except json.JSONDecodeError:
            detail["content"] = []

        return jsonify({
            "article": detail,
            "related_articles": [serialize_article(item) for item in related],
        })

    @app.route("/api/articles/<int:article_id>/comments", methods=["GET"])
    def get_article_comments(article_id):
        sort = request.args.get("sort", "newest")
        page = max(request.args.get("page", 1, type=int) or 1, 1)
        limit = 5
        order_by = {
            "newest": "comments.created_at DESC, comments.id DESC",
            "oldest": "comments.created_at ASC, comments.id ASC",
            "popular": "comments.like_count DESC, comments.created_at DESC",
        }.get(sort, "comments.created_at DESC, comments.id DESC")

        with get_db() as conn:
            post = conn.execute(
                "SELECT id FROM posts WHERE id = ?",
                (article_id,)
            ).fetchone()
            if post is None:
                return jsonify({"message": "Không tìm thấy bài viết."}), 404

            total = conn.execute(
                "SELECT COUNT(*) FROM comments WHERE post_id = ?",
                (article_id,)
            ).fetchone()[0]
            comments = conn.execute(f"""
                SELECT comments.id, comments.content, comments.like_count,
                       comments.created_at, users.id AS user_id,
                       users.full_name, users.class_name
                FROM comments
                JOIN users ON users.id = comments.user_id
                WHERE comments.post_id = ?
                ORDER BY {order_by}
                LIMIT ? OFFSET ?
            """, (article_id, limit, (page - 1) * limit)).fetchall()

        return jsonify({
            "comments": [dict(comment) for comment in comments],
            "total": total,
            "has_more": page * limit < total,
        })

    @app.route("/api/articles/<int:article_id>/comments", methods=["POST"])
    def create_article_comment(article_id):
        data = request.get_json(silent=True) or {}
        user_id = data.get("user_id")
        content = str(data.get("content", "")).strip()

        if not user_id or not content:
            return jsonify({"message": "Vui lòng nhập nội dung bình luận."}), 400
        if len(content) > 1000:
            return jsonify({"message": "Bình luận không được vượt quá 1000 ký tự."}), 400

        with get_db() as conn:
            post = conn.execute(
                "SELECT id FROM posts WHERE id = ?",
                (article_id,)
            ).fetchone()
            user = conn.execute(
                "SELECT id FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()

            if post is None:
                return jsonify({"message": "Không tìm thấy bài viết."}), 404
            if user is None:
                return jsonify({"message": "Người dùng không hợp lệ."}), 401

            cursor = conn.execute(
                "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
                (article_id, user_id, content)
            )
            comment = conn.execute("""
                SELECT comments.id, comments.content, comments.like_count,
                       comments.created_at, users.id AS user_id,
                       users.full_name, users.class_name
                FROM comments
                JOIN users ON users.id = comments.user_id
                WHERE comments.id = ?
            """, (cursor.lastrowid,)).fetchone()

        return jsonify({
            "message": "Đã gửi bình luận.",
            "comment": dict(comment),
        }), 201
