from flask import Flask
from flask_cors import CORS

from articles import register_article_routes
from auth import register_auth_routes
from database import init_db
from home import register_home_routes
from users import register_user_routes


app = Flask(__name__)
CORS(app)

init_db()
register_auth_routes(app)
register_article_routes(app)
register_user_routes(app)
register_home_routes(app)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
