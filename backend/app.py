import os
from flask import Flask, send_from_directory
from models import db, user
from controller import admin_routes
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash
from flask_cors import CORS
from datetime import timedelta
from cache import c


app = Flask(__name__, static_folder=None)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///tms.sqlite3")
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "fajan")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)
jwt = JWTManager(app)


app.config["CACHE_TYPE"] = "RedisCache"
app.config['CACHE_REDIS_URL'] = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
c.init_app(app)

db.init_app(app)

app.register_blueprint(admin_routes)

FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "dist"))

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if os.path.isdir(FRONTEND_DIST):
        safe_path = os.path.abspath(os.path.join(FRONTEND_DIST, path))
        if path and safe_path.startswith(FRONTEND_DIST + os.sep) and os.path.isfile(safe_path):
            return send_from_directory(FRONTEND_DIST, path)
        return send_from_directory(FRONTEND_DIST, "index.html")
    return {"message": "API is running"}, 200

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        if not user.query.filter_by(role='Admin').first():
            admin_user = user(
                name='Admin',
                email="admin@gmail.com",
                password=generate_password_hash('admin123'),
                phone='0000000000',
                address='Admin Office',
                role='Admin',
                status='active'
            )
            db.session.add(admin_user)
            db.session.commit()
    app.run(debug=True)