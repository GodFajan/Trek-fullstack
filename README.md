# Trekking Management System

A full-stack web application for managing treks, staff assignments, user registrations, and trek bookings, built with Flask, Vue 3, SQLite, Redis, and Celery.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/GodFajan/Trek-fullstack)

## Features

### Authentication & Authorization
- JWT-based authentication (`Flask-JWT-Extended`, 2-hour token expiry) with role-based access control for **Admin**, **Staff**, and **User**.
- Public user registration (`POST /register`) and unified login (`POST /login`).
- Pending staff accounts and blacklisted users are blocked from signing in.

### Admin Dashboard
- Overview stats: total treks, active users, active staff, and total bookings.
- Full trek management: create, edit, delete, and search treks by name, location, difficulty, or duration (duration is automatically calculated from start and end dates).
- User & staff management: add staff accounts, approve pending accounts, blacklist users, reject/delete users, and search/filter by name, email, or role.

### Staff Dashboard
- Overview stats: assigned treks, open treks, and total participants across assigned treks.
- View and manage assigned treks: update available slots and trek status (`Open`, `Closed`, `Completed`).
- View participants booked for each assigned trek and mark treks as completed.

### User Dashboard
- Browse and search available treks (`Open` / `Approved`) with filters for name, location, difficulty, and duration.
- Book treks (prevents duplicate bookings, decrements available slots, and automatically closes a trek when slots reach `0`).
- View booking history with trek details and status.
- Edit profile details (`name`, `phone`, `address`, and optional password update).
- Export personal booking history asynchronously as a CSV file.

### Caching & Background Jobs
- **Redis caching** (`Flask-Caching`): caches trek listings per role (`treks_{role}`) for 60 seconds and invalidates on trek creation, update, deletion, booking, or completion.
- **Celery worker & beat** (Redis broker/backend):
  - `exp_csv`: generates downloadable booking CSV reports (`exports/b_<user_id>.csv`).
  - `daily_rem`: sends daily email reminders for upcoming open treks (18:00).
  - `mon_rep`: sends a monthly HTML activity report with top 3 popular treks to the Admin (1st of each month, 09:00).

## Tech Stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS, Flask-Caching, Gunicorn |
| Frontend | Vue 3, Vue Router 5, Axios, Bootstrap 5, Vite |
| Database | SQLite (`backend/instance/tms.sqlite3`) |
| Cache & Queue | Redis, Celery |
| Deployment | Docker (multi-stage build), Render Blueprint (`render.yaml`) |

## Project Structure

```text
.
├── backend/
│   ├── app.py              # Flask app factory, config, and SPA serving
│   ├── cache.py            # Flask-Caching instance
│   ├── controller.py       # REST API routes (admin_routes blueprint)
│   ├── models.py           # SQLAlchemy models (user, trek, booking)
│   ├── tasks.py            # Celery tasks & beat schedule
│   ├── requirements.txt    # Python dependencies
│   └── start.sh            # Container startup (DB init, Redis, Celery, Gunicorn)
├── frontend/
│   ├── src/
│   │   ├── main.js         # App bootstrap & Axios base URL config
│   │   ├── App.vue         # Root component
│   │   ├── router/index.js # Vue Router routes
│   │   └── views/          # Login, Register, Admin, Staff, User dashboards
│   └── package.json        # Frontend scripts & dependencies
├── Dockerfile              # Multi-stage production build
└── render.yaml             # Render Blueprint configuration
```

## Database Models

- **`user`**: `user_id`, `name`, `email` (unique), `password` (hashed), `phone`, `address`, `role` (`Admin` / `Staff` / `User`), `status` (`active` / `pending` / `blacklisted`)
- **`trek`**: `trek_id`, `trek_name`, `location`, `difficulty`, `duration_days`, `available_slots`, `ass_staff_id` (FK → `user.user_id`), `status` (`Open` / `Closed` / `Completed` / `Approved`), `start_date`, `end_date`
- **`booking`**: `booking_id`, `user_id` (FK → `user.user_id`), `trek_id` (FK → `trek.trek_id`), `booking_date`, `status`

## API Endpoints

| Group | Method | Endpoint | Role | Description |
| --- | --- | --- | --- | --- |
| Auth | `POST` | `/login` | Public | Authenticate and return JWT token & role |
| Auth | `POST` | `/register` | Public | Register a new user account |
| Dashboard | `GET` | `/admin_login` | Admin | Summary counts for admin dashboard |
| Dashboard | `GET` | `/staff_login` | Staff | Assigned treks and participant stats |
| Dashboard | `GET` | `/user_login` | User | User profile and booking history |
| Treks | `GET` | `/all_treks` | Admin, User | List treks (cached 60s in Redis) |
| Treks | `GET` | `/search_treks` | Admin, User | Search treks (`q`, `location`, `difficulty`, `duration`) |
| Treks | `POST` | `/trek_add` | Admin | Create a new trek |
| Treks | `GET`, `POST` | `/edit_trek/<trek_id>` | Admin | Fetch or update a trek |
| Treks | `POST`, `DELETE` | `/delete_trek/<trek_id>` | Admin | Delete a trek and its bookings |
| Treks | `POST` | `/book_trek/<trek_id>` | User | Book a trek |
| Staff Ops | `GET`, `POST` | `/staff_mng/<trek_id>` | Staff | View participants or update slots/status |
| Staff Ops | `POST` | `/mark_completed/<trek_id>` | Staff | Mark assigned trek as completed |
| Users | `GET` | `/all_staffs_users` | Admin | List all users and staff |
| Users | `GET` | `/search_users` | Admin | Search users (`q`, `role`) |
| Users | `POST` | `/add_staff` | Admin | Create an active staff account |
| Users | `POST` | `/approve/<user_id>` | Admin | Set user status to `active` |
| Users | `POST` | `/blacklist/<user_id>` | Admin | Set user status to `blacklisted` |
| Users | `POST`, `DELETE` | `/reject/<user_id>` | Admin | Delete a user account |
| Profile | `GET`, `POST`, `PUT` | `/edit_profile` | User | Fetch or update logged-in user profile |
| Exports | `POST` | `/export_csv` | Authenticated | Trigger async CSV export task |
| Exports | `GET` | `/download_csv/<tid>` | Authenticated | Poll status or download generated CSV |

## Local Development

### Prerequisites
- Python 3.12+
- Node.js 22.18+ or 24.12+
- Redis server (running on `localhost:6379`)
- Local SMTP server on `localhost:1025` (e.g., MailHog) for scheduled email tasks

### 1. Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
```

The API runs at `http://127.0.0.1:5000`. A default admin account is created on first run:
- **Email**: `admin@gmail.com`
- **Password**: `admin123`

### 2. Celery Worker & Beat (separate terminals)
```bash
cd backend
celery -A tasks.cel worker --loglevel=info
celery -A tasks.cel beat --loglevel=info
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

## Deployment

### Render (Blueprint)
Click the **Deploy to Render** button at the top of this README or create a new Blueprint pointing to this repository. `render.yaml` and `Dockerfile` build the Vue frontend and serve the API, frontend, Redis, and Celery worker as a single web service.

### Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `PORT` | `10000` (Docker) / `5000` (local) | Port bound by Gunicorn |
| `JWT_SECRET_KEY` | `fajan` (auto-generated on Render) | Secret key for signing JWT tokens |
| `DATABASE_URL` | `sqlite:///tms.sqlite3` | SQLAlchemy database URI |
| `REDIS_URL` | `redis://localhost:6379/0` | External Redis URL; if unset in Docker, starts local Redis |
| `ENABLE_BEAT` | `false` | Set to `true` to run Celery Beat scheduled tasks |
| `SMTP_HOST` | `localhost` | SMTP server host for email tasks |
| `SMTP_PORT` | `1025` | SMTP server port for email tasks |
| `VITE_API_URL` | Dev: `http://127.0.0.1:5000`, Prod: same-origin | Optional frontend API base URL override |
