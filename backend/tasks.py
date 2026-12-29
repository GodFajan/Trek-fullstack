import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import csv, smtplib
from email.message import EmailMessage
from celery import Celery
from celery.schedules import crontab

cel = Celery(
    "tms",
    broker=os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
)

cel.conf.beat_schedule = {
    "daily-rem": {
        "task": "tasks.daily_rem",
        "schedule": crontab(hour=18, minute=0),
    },
    "mon-rep": {
        "task": "tasks.mon_rep",
        "schedule": crontab(day_of_month=1, hour=9, minute=0),
    },
}

def send_m(to, sub, body, is_html=False):
    m = EmailMessage()
    m["Subject"] = sub
    m["From"] = "admin@tms.com"
    m["To"] = to
    m.set_content(body, subtype="html" if is_html else "plain")
    with smtplib.SMTP(os.environ.get("SMTP_HOST", "localhost"), int(os.environ.get("SMTP_PORT", 1025))) as s:
        s.send_message(m)

@cel.task
def exp_csv(uid):
    from app import app
    from models import db, booking, trek

    with app.app_context():
        os.makedirs("exports", exist_ok=True)
        fp = f"exports/b_{uid}.csv"
        rows = db.session.query(booking, trek).join(trek, booking.trek_id == trek.trek_id).filter(booking.user_id == uid).all()

        with open(fp, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Booking ID", "User ID", "Trek", "Location", "Date", "Status"])
            for b, t in rows:
                w.writerow([b.booking_id, uid, t.trek_name, t.location, str(b.booking_date), b.status])
        return fp

@cel.task
def daily_rem():
    from app import app
    from models import user, trek

    with app.app_context():
        us = user.query.filter_by(role="User", status="active").all()
        ts = trek.query.filter_by(status="Open").all()
        txt = ", ".join(f"{t.trek_name} (Starts: {t.start_date})" for t in ts) or "No open treks"
        for u in us:
            send_m(u.email, "Daily Trek Reminder", f"Hi {u.name}, upcoming open treks: {txt}. Carry valid ID and gear.")
        return f"Sent to {len(us)} users"

@cel.task
def mon_rep():
    from app import app
    from models import db, user, trek, booking

    with app.app_context():
        adm = user.query.filter_by(role="Admin").first()
        if not adm:
            return "No admin"
        t_cnt = trek.query.count()
        u_cnt = db.session.query(booking.user_id).distinct().count()
        ts = trek.query.all()
        pop = sorted([(t.trek_name, booking.query.filter_by(trek_id=t.trek_id).count()) for t in ts], key=lambda x: x[1], reverse=True)[:3]
        li = "".join(f"<li>{n} ({cnt} bookings)</li>" for n, cnt in pop)
        html = f"<h3>Monthly Trekking Report</h3><p>Total Treks: {t_cnt}</p><p>Users Participated: {u_cnt}</p><h4>Popular Treks</h4><ul>{li}</ul>"
        send_m(adm.email, "Monthly Activity Report", html, is_html=True)
        return "Report sent to Admin"