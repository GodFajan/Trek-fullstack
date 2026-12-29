from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt, jwt_required, get_jwt_identity, create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from models import *
from datetime import date
from flask import send_file
from cache import c
from tasks import exp_csv

admin_routes = Blueprint('admin_routes', __name__)



@admin_routes.route('/login', methods=['POST'])
def signin():
    data = request.get_json()
    user_email = data.get('email')
    user_password = data.get('password')
    t_user = db.session.query(user).filter(user.email == user_email).first()
    if t_user and check_password_hash(t_user.password, user_password):
        if t_user.role == "Staff" and t_user.status == "pending":
            return jsonify({"message": "Staff account is pending approval"}), 403
        if t_user.status == "blacklisted":
            return jsonify({"message": "User is blacklisted"}), 403
        acess_token = create_access_token(
            identity = str(t_user.user_id),
            additional_claims = {"role": t_user.role}
        )
        if t_user.role == "Admin":
            return jsonify({"message": "Admin login successful", "role": t_user.role, "access_token": acess_token}), 200
        elif t_user.role == "User":
            return jsonify({"message": "User login successful", "role": t_user.role, "access_token": acess_token}), 200
        elif t_user.role == "Staff":
            return jsonify({"message": "Staff login successful", "role": t_user.role, "access_token": acess_token}), 200
    else:
        return jsonify({"message": "Invalid email or password"}), 401


@admin_routes.route('/register', methods=['POST'])
def signup():
    data = request.get_json()
    user_email = data.get('email')
    password = data.get('password')
    user_name = data.get('name')
    user_type = 'User'
    user_phone = data.get('phone')
    user_address = data.get('address')
    user_status = 'active'
    if not all([user_email, password, user_name, user_phone, user_address]):
        return jsonify({"message": "Missing required fields"}), 400
    t_user = db.session.query(user).filter(user.email == user_email).first()
    if t_user:
        return jsonify({"message": "Email already exists"}), 400
    else:
        hashed_password = generate_password_hash(password)
        user_cred = user(email = user_email, password = hashed_password, name = user_name, role = user_type, phone = user_phone, address = user_address, status = user_status)
        db.session.add(user_cred)
        db.session.commit()
        return jsonify({"message": "User registered successfully"}), 201

@admin_routes.route('/staff_login', methods=['GET'])
@jwt_required()
def staff_login():
    if get_jwt().get('role') != 'Staff':
        return jsonify({"message": "Access denied"}), 403

    current_user_id = int(get_jwt_identity())
    t_user = db.session.query(user).filter(user.user_id == current_user_id).first()
    ass_treks = trek.query.filter_by(ass_staff_id=current_user_id).count()
    open_treks = trek.query.filter_by(ass_staff_id=current_user_id, status='Open').count()
    total_part = db.session.query(booking).join(trek, booking.trek_id == trek.trek_id).filter(trek.ass_staff_id == current_user_id).count()
    assigned_treks = trek.query.filter_by(ass_staff_id=current_user_id).all()

    trek_data = []
    for t in assigned_treks:
        participants_count = booking.query.filter_by(trek_id=t.trek_id).count()
        trek_data.append({
            "trek_id": t.trek_id,
            "trek_name": t.trek_name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration_days": t.duration_days,
            "available_slots": t.available_slots,
            "status": t.status,
            "start_date": str(t.start_date),
            "end_date": str(t.end_date),
            "participants_count": participants_count
        })
    return jsonify({
        "t2_user": {
            "user_id": t_user.user_id,
            "name": t_user.name,
            "email": t_user.email,
        },
        "ass_treks": ass_treks,
        "open_treks": open_treks,
        "total_part": total_part,
        "trek_data": trek_data
    }), 200


@admin_routes.route("/user_login", methods=["GET"])
@jwt_required()
def user_login():
    if get_jwt().get('role') != "User":
        return jsonify({"message": "Access denied"}), 403

    current_user_id = int(get_jwt_identity())
    t_user = db.session.query(user).filter(user.user_id == current_user_id).first()
    my_bookings = db.session.query(booking, trek).join(trek, booking.trek_id == trek.trek_id).filter(booking.user_id == current_user_id).all()

    booking_list = []
    for b, t in my_bookings:
        booking_list.append({
            "booking_id": b.booking_id,
            "booking_date": str(b.booking_date),
            "booking_status": b.status,
            "trek_id": t.trek_id,
            "trek_name": t.trek_name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration_days": t.duration_days,
            "trek_status": t.status,
            "start_date": str(t.start_date),
            "end_date": str(t.end_date)
        })

    return jsonify({
        "t1_user": {
            "user_id": t_user.user_id,
            "name": t_user.name,
            "email": t_user.email,
            "phone": t_user.phone,
            "address": t_user.address
        },
        "my_bookings": booking_list
    }), 200


@admin_routes.route("/admin_login", methods=["GET"])
@jwt_required()
def admin_login():
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    total_treks = trek.query.count()
    total_users = user.query.filter_by(role="User", status="active").count()
    total_staffs = user.query.filter_by(role="Staff", status="active").count()
    total_bookings = booking.query.count()

    return jsonify({
        "t_treks": total_treks,
        "t_users": total_users,
        "t_staffs": total_staffs,
        "total_bookings": total_bookings
    }), 200


@admin_routes.route("/trek_add", methods=["POST"])
@jwt_required()
def trek_add():
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    data = request.get_json()
    trek_name = data.get("tname")
    location = data.get("lname")
    difficulty = data.get("dfclty")
    status = data.get("stype")

    if not all([trek_name, location, difficulty, status]):
        return jsonify({"message": "Missing required fields"}), 400

    try:
        slots = int(data.get("slots"))
        staff_id = int(data.get("s_id"))
        start_date = date.fromisoformat(data.get("str_date"))
        end_date = date.fromisoformat(data.get("end_date"))
        cal_duration = (end_date - start_date).days + 1

        if cal_duration <= 0:
            return jsonify({"message": "End date must be on or after start date"}), 400
    except (ValueError, TypeError):
        return jsonify({"message": "Invalid input for slots, staff ID, or dates"}), 400

    trek_details = trek(
        trek_name=trek_name,
        location=location,
        difficulty=difficulty,
        duration_days=cal_duration,
        available_slots=slots,
        ass_staff_id=staff_id,
        status=status,
        start_date=start_date,
        end_date=end_date
    )
    db.session.add(trek_details)
    db.session.commit()
    c.clear()
    return jsonify({"message": "Trek added successfully", "trek_id": trek_details.trek_id}), 201



@admin_routes.route("/all_treks", methods=["GET"])
@jwt_required()
def all_treks():
    user_role = get_jwt().get('role')
    k = f"treks_{user_role}"
    cached = c.get(k)
    if cached:
        return jsonify({"all_t": cached}), 200
    if user_role == "Admin":
        all_t = trek.query.all()
    elif user_role == "User":
        all_t = trek.query.filter(trek.status.in_(["Open", "Approved"])).all()
    else:
        return jsonify({"message": "Access denied"}), 403

    trek_list = []
    for t in all_t:
        trek_list.append({
            "trek_id": t.trek_id,
            "trek_name": t.trek_name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration_days": t.duration_days,
            "available_slots": t.available_slots,
            "ass_staff_id": t.ass_staff_id,
            "status": t.status,
            "start_date": str(t.start_date),
            "end_date": str(t.end_date)
        })
    c.set(k, trek_list, timeout = 60)
    return jsonify({"all_t": trek_list}), 200

@admin_routes.route("/edit_trek/<int:trek_id>", methods=["GET", "POST"])
@jwt_required()
def edit_trek(trek_id):
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    t = trek.query.get(trek_id)
    if not t:
        return jsonify({"message": "Trek not found"}), 404

    if request.method == "GET":
        return jsonify({
            "t": {
                "trek_id": t.trek_id,
                "trek_name": t.trek_name,
                "location": t.location,
                "difficulty": t.difficulty,
                "duration_days": t.duration_days,
                "available_slots": t.available_slots,
                "ass_staff_id": t.ass_staff_id,
                "status": t.status,
                "start_date": str(t.start_date),
                "end_date": str(t.end_date)
            }
        }), 200

    if request.method == "POST":
        data = request.get_json()
        trek_name = data.get("tname")
        location = data.get("lname")
        difficulty = data.get("dfclty")
        status = data.get("stype")

        if not all([trek_name, location, difficulty, status]):
            return jsonify({"message": "Missing required fields"}), 400

        try:
            slots = int(data.get("slots"))
            staff_id = int(data.get("s_id"))
            start_date = date.fromisoformat(data.get("str_date"))
            end_date = date.fromisoformat(data.get("end_date"))
            cal_duration = (end_date - start_date).days + 1

            if cal_duration <= 0:
                return jsonify({"message": "End date must be on or after start date"}), 400
        except (ValueError, TypeError):
            return jsonify({"message": "Invalid input for slots, staff ID, or dates"}), 400

        t.trek_name = trek_name
        t.location = location
        t.difficulty = difficulty
        t.duration_days = cal_duration
        t.available_slots = slots
        t.ass_staff_id = staff_id
        t.status = status
        t.start_date = start_date
        t.end_date = end_date
        db.session.commit()
        c.clear()
        return jsonify({"message": "Trek updated successfully"}), 200



@admin_routes.route("/delete_trek/<int:trek_id>", methods=["POST", "DELETE"])
@jwt_required()
def delete_trek(trek_id):
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    t = trek.query.get(trek_id)
    if t:
        booking.query.filter_by(trek_id=trek_id).delete()
        db.session.delete(t)
        db.session.commit()
        c.clear()
        return jsonify({"message": "Trek deleted successfully"}), 200
    else:
        return jsonify({"message": "Trek not found"}), 404
    

@admin_routes.route("/all_staffs_users", methods=["GET"])
@jwt_required()
def all_staffs_users():
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    all_u = user.query.all()
    user_list = []
    for u in all_u:
        user_list.append({
            "user_id": u.user_id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone,
            "address": u.address,
            "role": u.role,
            "status": u.status
        })
    return jsonify({"all_u": user_list}), 200


@admin_routes.route("/blacklist/<int:user_id>", methods=["POST"])
@jwt_required()
def blacklist(user_id):
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    u = user.query.get(user_id)
    if u:
        u.status = "blacklisted"
        db.session.commit()
        return jsonify({"message": "User blacklisted successfully"}), 200
    return jsonify({"message": "User not found"}), 404


@admin_routes.route("/approve/<int:user_id>", methods=["POST"])
@jwt_required()
def approve(user_id):
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    u = user.query.get(user_id)
    if u:
        u.status = "active"
        db.session.commit()
        return jsonify({"message": "User approved successfully"}), 200
    return jsonify({"message": "User not found"}), 404


@admin_routes.route("/reject/<int:user_id>", methods=["POST", "DELETE"])
@jwt_required()
def reject(user_id):
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    u = user.query.get(user_id)
    if u:
        db.session.delete(u)
        db.session.commit()
        return jsonify({"message": "User rejected and deleted"}), 200
    return jsonify({"message": "User not found"}), 404


@admin_routes.route("/book_trek/<int:trek_id>", methods=["POST"])
@jwt_required()
def book_trek(trek_id):
    if get_jwt().get('role') != "User":
        return jsonify({"message": "Access denied"}), 403

    current_user_id = int(get_jwt_identity())
    t = trek.query.get(trek_id)
    if not t:
        return jsonify({"message": "Trek not found"}), 404
    if t.status != "Open":
        return jsonify({"message": "Trek is not open for booking"}), 400
    if t.available_slots <= 0:
        return jsonify({"message": "No available slots"}), 400

    existing_booking = booking.query.filter_by(user_id=current_user_id, trek_id=trek_id).first()
    if existing_booking:
        return jsonify({"message": "You have already booked this trek"}), 400

    booking_details = booking(
        user_id=current_user_id,
        trek_id=trek_id,
        booking_date=date.today(),
        status="Booked"
    )
    db.session.add(booking_details)
    t.available_slots -= 1
    if t.available_slots == 0:
        t.status = "Closed"
    db.session.commit()
    c.clear()
    return jsonify({"message": "Trek booked successfully", "booking_id": booking_details.booking_id}), 201


@admin_routes.route("/staff_mng/<int:trek_id>", methods=["GET", "POST"])
@jwt_required()
def staff_mng(trek_id):
    if get_jwt().get('role') != "Staff":
        return jsonify({"message": "Access denied"}), 403

    current_user_id = int(get_jwt_identity())
    t = trek.query.get(trek_id)
    if not t or t.ass_staff_id != current_user_id:
        return jsonify({"message": "Trek not found or not assigned to you"}), 403

    if request.method == "POST":
        data = request.get_json()
        try:
            t.available_slots = int(data.get("Aslots"))
            if t.available_slots < 0:
                return jsonify({"message": "Slots cannot be negative"}), 400
        except (ValueError, TypeError):
            return jsonify({"message": "Invalid slots value"}), 400

        t.status = data.get("stype")
        db.session.commit()
        c.clear()
        return jsonify({"message": "Trek updated successfully"}), 200

    participants = db.session.query(booking, user).join(user, booking.user_id == user.user_id).filter(booking.trek_id == trek_id).all()
    participant_list = []
    for b, u in participants:
        participant_list.append({
            "booking_id": b.booking_id,
            "booking_date": str(b.booking_date),
            "booking_status": b.status,
            "user_id": u.user_id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone
        })

    return jsonify({
        "t": {
            "trek_id": t.trek_id,
            "trek_name": t.trek_name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration_days": t.duration_days,
            "available_slots": t.available_slots,
            "status": t.status,
            "start_date": str(t.start_date),
            "end_date": str(t.end_date)
        },
        "participants": participant_list
    }), 200


@admin_routes.route("/mark_completed/<int:trek_id>", methods=["POST"])
@jwt_required()
def mark_completed(trek_id):
    if get_jwt().get('role') != "Staff":
        return jsonify({"message": "Access denied"}), 403

    current_user_id = int(get_jwt_identity())
    t = trek.query.get(trek_id)
    if not t or t.ass_staff_id != current_user_id:
        return jsonify({"message": "Trek not found or not assigned to you"}), 403

    t.status = "Completed"
    db.session.commit()
    c.clear()
    return jsonify({"message": "Trek marked as completed"}), 200


@admin_routes.route("/add_staff", methods=["POST"])
@jwt_required()
def add_staff():
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    data = request.get_json()
    user_email = data.get('email')
    password = data.get('password')
    user_name = data.get('name')
    user_phone = data.get('phone')
    user_address = data.get('address')

    if not all([user_email, password, user_name, user_phone, user_address]):
        return jsonify({"message": "Missing required fields"}), 400

    t_user = db.session.query(user).filter(user.email == user_email).first()
    if t_user:
        return jsonify({"message": "Email already exists"}), 400

    hashed_password = generate_password_hash(password)
    staff_cred = user(
        email=user_email,
        password=hashed_password,
        name=user_name,
        role="Staff",
        phone=user_phone,
        address=user_address,
        status="active"
    )
    db.session.add(staff_cred)
    db.session.commit()
 
    return jsonify({"message": "Staff added successfully", "user_id": staff_cred.user_id}), 201


@admin_routes.route("/edit_profile", methods=["GET", "POST", "PUT"])
@jwt_required()
def edit_profile():
    if get_jwt().get('role') != "User":
        return jsonify({"message": "Access denied"}), 403

    current_user_id = int(get_jwt_identity())
    u = user.query.get(current_user_id)
    if not u:
        return jsonify({"message": "User not found"}), 404

    if request.method == "GET":
        return jsonify({
            "user_id": u.user_id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone,
            "address": u.address
        }), 200

    data = request.get_json()
    u.name = data.get("name", u.name)
    u.phone = data.get("phone", u.phone)
    u.address = data.get("address", u.address)

    new_password = data.get("password")
    if new_password:
        u.password = generate_password_hash(new_password)

    db.session.commit()
    return jsonify({"message": "Profile updated successfully"}), 200


@admin_routes.route("/search_treks", methods=["GET"])
@jwt_required()
def search_treks():
    user_role = get_jwt().get('role')
    if user_role not in ["Admin", "User"]:
        return jsonify({"message": "Access denied"}), 403

    query = trek.query
    if user_role == "User":
        query = query.filter(trek.status.in_(["Open", "Approved"]))

    q = request.args.get("q")
    location = request.args.get("location")
    difficulty = request.args.get("difficulty")
    duration = request.args.get("duration")

    if q:
        query = query.filter(db.or_(trek.trek_name.ilike(f"%{q}%"), trek.location.ilike(f"%{q}%")))
    if location:
        query = query.filter(trek.location.ilike(f"%{location}%"))
    if difficulty:
        query = query.filter(trek.difficulty.ilike(difficulty))
    if duration:
        try:
            query = query.filter(trek.duration_days == int(duration))
        except ValueError:
            return jsonify({"message": "Invalid duration value"}), 400

    results = query.all()
    trek_list = []
    for t in results:
        trek_list.append({
            "trek_id": t.trek_id,
            "trek_name": t.trek_name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration_days": t.duration_days,
            "available_slots": t.available_slots,
            "ass_staff_id": t.ass_staff_id,
            "status": t.status,
            "start_date": str(t.start_date),
            "end_date": str(t.end_date)
        })

    return jsonify({"treks": trek_list}), 200


@admin_routes.route("/search_users", methods=["GET"])
@jwt_required()
def search_users():
    if get_jwt().get('role') != "Admin":
        return jsonify({"message": "Access denied"}), 403

    q = request.args.get("q")
    role = request.args.get("role")

    query = user.query
    if q:
        query = query.filter(db.or_(user.name.ilike(f"%{q}%"), user.email.ilike(f"%{q}%")))
    if role:
        query = query.filter(user.role == role)

    results = query.all()
    user_list = []
    for u in results:
        user_list.append({
            "user_id": u.user_id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone,
            "address": u.address,
            "role": u.role,
            "status": u.status
        })

    return jsonify({"users": user_list}), 200



@admin_routes.route("/export_csv", methods=["POST"])
@jwt_required()
def export_csv():
    uid = int(get_jwt_identity())
    job = exp_csv.delay(uid)
    return jsonify({"tid": job.id, "message": "Export started"}), 202


@admin_routes.route("/download_csv/<tid>", methods=["GET"])
@jwt_required()
def download_csv(tid):
    job = exp_csv.AsyncResult(tid)
    if job.ready():
        return send_file(job.result, as_attachment=True)
    return jsonify({"status": job.status}), 202