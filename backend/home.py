from flask import jsonify

from categories import serialize_topic
from database import get_db


def rows_to_dicts(rows):
    return [dict(row) for row in rows]


def register_home_routes(app):
    @app.route("/api/home", methods=["GET"])
    def get_home_data():
        with get_db() as conn:
            topics = conn.execute(
                "SELECT id, name, image, article_count FROM topics ORDER BY article_count DESC"
            ).fetchall()
            featured_posts = conn.execute("""
                SELECT id, subject, title, summary, image, author_name,
                       author_avatar, published_at, view_count, is_saved
                FROM posts
                WHERE is_featured = 1
                ORDER BY id DESC
                LIMIT 3
            """).fetchall()
            saved_posts = conn.execute("""
                SELECT id, subject, title, image
                FROM posts
                WHERE is_saved = 1
                ORDER BY id DESC
                LIMIT 3
            """).fetchall()
            schedules = conn.execute("""
                SELECT id, study_date, start_time, subject, classroom, status
                FROM schedules
                ORDER BY study_date, start_time
            """).fetchall()
            activities = conn.execute("""
                SELECT id, user_name, avatar, action, post_title, happened_at
                FROM activities
                ORDER BY id DESC
                LIMIT 3
            """).fetchall()

        return jsonify({
            "topics": [serialize_topic(topic) for topic in topics],
            "featured_posts": rows_to_dicts(featured_posts),
            "saved_posts": rows_to_dicts(saved_posts),
            "schedules": rows_to_dicts(schedules),
            "activities": rows_to_dicts(activities),
        })
