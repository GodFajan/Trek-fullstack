#!/bin/sh
set -e

cd /app/backend

# Ensure database tables and default Admin user exist under Gunicorn
python -c "
from app import app
from models import db, user
from werkzeug.security import generate_password_hash
with app.app_context():
    db.create_all()
    if not user.query.filter_by(role='Admin').first():
        admin_user = user(
            name='Admin',
            email='admin@gmail.com',
            password=generate_password_hash('admin123'),
            phone='0000000000',
            address='Admin Office',
            role='Admin',
            status='active'
        )
        db.session.add(admin_user)
        db.session.commit()
"

# Start local Redis only when an external REDIS_URL is not provided
if [ -z "$REDIS_URL" ]; then
    redis-server --daemonize yes --bind 127.0.0.1 --port 6379 --dir /tmp --logfile /tmp/redis.log --pidfile /tmp/redis.pid --save "" --appendonly no --maxmemory 64mb --maxmemory-policy noeviction
    export REDIS_URL="redis://127.0.0.1:6379/0"
    until redis-cli ping >/dev/null 2>&1; do
        sleep 0.2
    done
fi

# Start Celery worker in solo mode to keep memory low on Render free tier
celery -A tasks.cel worker --loglevel=info --concurrency=1 --pool=solo &
CELERY_PID=$!

BEAT_PID=""
if [ "${ENABLE_BEAT:-false}" = "true" ]; then
    celery -A tasks.cel beat --loglevel=info --schedule=/tmp/celerybeat-schedule &
    BEAT_PID=$!
fi

# Start Flask app with Gunicorn (single worker + threads for SQLite safety)
gunicorn --bind "0.0.0.0:${PORT:-10000}" --workers 1 --threads 4 --timeout 120 app:app &
GUNICORN_PID=$!

cleanup() {
    kill "$GUNICORN_PID" "$CELERY_PID" 2>/dev/null || true
    if [ -n "$BEAT_PID" ]; then
        kill "$BEAT_PID" 2>/dev/null || true
    fi
    wait 2>/dev/null || true
}
trap cleanup INT TERM

wait "$GUNICORN_PID"
EXIT_CODE=$?
cleanup
exit "$EXIT_CODE"
