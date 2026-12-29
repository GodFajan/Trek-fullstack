from flask import Flask
from models import db, user
from controller import admin_routes
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash
from flask_cors import CORS
from datetime import timedelta
from cache import c


app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tms.sqlite3"
app.config["JWT_SECRET_KEY"] = "fajan"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)
jwt = JWTManager(app)


app.config["CACHE_TYPE"] = "RedisCache"
app.config['CACHE_REDIS_URL'] = "redis://localhost:6379/0"
c.init_app(app)

db.init_app(app)

app.register_blueprint(admin_routes)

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