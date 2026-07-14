from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from models.models import db, User, Trek, Booking
from werkzeug.security import generate_password_hash
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

def check_admin():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return False
    return True

@admin_bp.route('/admin/stats', methods=['GET'])
@jwt_required()
def get_stats():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role='user').count()
    total_staff = User.query.filter_by(role='staff').count()
    total_bookings = Booking.query.count()

    # Get data for ChartJS analytics
    # 1. Popular treks (number of bookings per trek)
    treks = Trek.query.all()
    popular_treks_data = []
    for trek in treks:
        booking_count = len(trek.bookings)
        popular_treks_data.append({
            "trek_name": trek.trek_name,
            "bookings_count": booking_count
        })
    # Sort and take top 5
    popular_treks_data = sorted(popular_treks_data, key=lambda x: x['bookings_count'], reverse=True)[:5]

    # 2. User participation stats (number of completed/booked users per trek)
    participation_data = []
    for trek in treks:
        active_bookings = Booking.query.filter_by(trek_id=trek.trek_id).filter(Booking.booking_status != 'Cancelled').count()
        participation_data.append({
            "trek_name": trek.trek_name,
            "participants_count": active_bookings
        })
    participation_data = sorted(participation_data, key=lambda x: x['participants_count'], reverse=True)[:5]

    return jsonify({
        "total_treks": total_treks,
        "total_users": total_users,
        "total_staff": total_staff,
        "total_bookings": total_bookings,
        "popular_treks": popular_treks_data,
        "participation_stats": participation_data
    }), 200

@admin_bp.route('/admin/treks', methods=['POST'])
@jwt_required()
def create_trek():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    data = request.get_json()
    trek_name = data.get('trek_name')
    trek_location = data.get('trek_location')
    trek_difficulty = data.get('trek_difficulty', 'Moderate')
    trek_duration = data.get('trek_duration', '1 day')
    trek_description = data.get('trek_description', '')
    trek_available_slots = int(data.get('trek_available_slots', 0))
    trek_status = data.get('trek_status', 'Pending')
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    staff_id = data.get('staff_id')

    if not trek_name or not trek_location or not start_date_str or not end_date_str:
        return jsonify({"message": "Missing required fields"}), 400

    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({"message": "Invalid date format. Use YYYY-MM-DD"}), 400

    new_trek = Trek(
        trek_name=trek_name,
        trek_location=trek_location,
        trek_difficulty=trek_difficulty,
        trek_duration=trek_duration,
        trek_description=trek_description,
        trek_available_slots=trek_available_slots,
        trek_status=trek_status,
        start_date=start_date,
        end_date=end_date,
        staff_id=staff_id if staff_id else None
    )

    db.session.add(new_trek)
    db.session.commit()

    # Clear cached treks list if any
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.delete('open_treks')
    except Exception as e:
        print("Redis clear cache error:", e)

    return jsonify({"message": "Trek created successfully", "trek_id": new_trek.trek_id}), 201

@admin_bp.route('/admin/treks/<int:trek_id>', methods=['PUT', 'DELETE'])
@jwt_required()
def manage_trek(trek_id):
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    trek = Trek.query.get_or_404(trek_id)

    if request.method == 'DELETE':
        db.session.delete(trek)
        db.session.commit()

        # Clear cache
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0)
            r.delete('open_treks')
        except Exception as e:
            print("Redis clear cache error:", e)

        return jsonify({"message": "Trek deleted successfully"}), 200

    # PUT request (Update)
    data = request.get_json()
    trek.trek_name = data.get('trek_name', trek.trek_name)
    trek.trek_location = data.get('trek_location', trek.trek_location)
    trek.trek_difficulty = data.get('trek_difficulty', trek.trek_difficulty)
    trek.trek_duration = data.get('trek_duration', trek.trek_duration)
    trek.trek_description = data.get('trek_description', trek.trek_description)
    trek.trek_available_slots = int(data.get('trek_available_slots', trek.trek_available_slots))
    trek.trek_status = data.get('trek_status', trek.trek_status)
    trek.staff_id = data.get('staff_id') if data.get('staff_id') else None

    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    if start_date_str:
        trek.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    if end_date_str:
        trek.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()

    db.session.commit()

    # Clear cache
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.delete('open_treks')
    except Exception as e:
        print("Redis clear cache error:", e)

    return jsonify({"message": "Trek updated successfully"}), 200

@admin_bp.route('/admin/treks', methods=['GET'])
@jwt_required()
def get_all_treks():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    search_query = request.args.get('search', '')
    query = Trek.query
    if search_query:
        query = query.filter(
            (Trek.trek_name.like(f"%{search_query}%")) | 
            (Trek.trek_location.like(f"%{search_query}%")) |
            (Trek.trek_difficulty.like(f"%{search_query}%"))
        )
    
    treks = query.all()
    result = []
    for t in treks:
        result.append({
            "trek_id": t.trek_id,
            "trek_name": t.trek_name,
            "trek_location": t.trek_location,
            "trek_difficulty": t.trek_difficulty,
            "trek_duration": t.trek_duration,
            "trek_description": t.trek_description,
            "trek_available_slots": t.trek_available_slots,
            "trek_status": t.trek_status,
            "start_date": t.start_date.strftime('%Y-%m-%d'),
            "end_date": t.end_date.strftime('%Y-%m-%d'),
            "staff_id": t.staff_id,
            "staff_name": t.staff.username if t.staff else "None"
        })
    return jsonify(result), 200

@admin_bp.route('/admin/staff', methods=['POST'])
@jwt_required()
def add_staff():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    phone_number = data.get('phone_number')

    if not username or not email or not password:
        return jsonify({"message": "Missing required fields"}), 400

    existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
    if existing_user:
        return jsonify({"message": "Username or Email already exists"}), 409

    new_staff = User(
        username=username,
        email=email,
        password=generate_password_hash(password),
        phone_number=phone_number,
        role='staff'
    )
    db.session.add(new_staff)
    db.session.commit()

    return jsonify({"message": "Staff member created successfully"}), 201

@admin_bp.route('/admin/staff', methods=['GET'])
@jwt_required()
def get_staff_members():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    staff = User.query.filter_by(role='staff').all()
    result = []
    for s in staff:
        result.append({
            "user_id": s.user_id,
            "username": s.username,
            "email": s.email,
            "phone_number": s.phone_number,
            "is_active": s.is_active
        })
    return jsonify(result), 200

@admin_bp.route('/admin/users', methods=['GET'])
@jwt_required()
def get_all_users():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    search_query = request.args.get('search', '')
    query = User.query.filter(User.role != 'admin')
    if search_query:
        query = query.filter(
            (User.username.like(f"%{search_query}%")) | 
            (User.email.like(f"%{search_query}%"))
        )

    users = query.all()
    result = []
    for u in users:
        result.append({
            "user_id": u.user_id,
            "username": u.username,
            "email": u.email,
            "phone_number": u.phone_number,
            "role": u.role,
            "is_active": u.is_active
        })
    return jsonify(result), 200

@admin_bp.route('/admin/users/<int:user_id>/status', methods=['PUT'])
@jwt_required()
def toggle_user_status(user_id):
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        return jsonify({"message": "Cannot deactivate admin"}), 400

    data = request.get_json()
    is_active = data.get('is_active')
    if is_active is None:
        return jsonify({"message": "is_active parameter required"}), 400

    user.is_active = bool(is_active)
    db.session.commit()

    return jsonify({"message": f"User status updated to {'active' if user.is_active else 'deactivated'}"}), 200

@admin_bp.route('/admin/bookings', methods=['GET'])
@jwt_required()
def get_historical_data():
    if not check_admin():
        return jsonify({"message": "Admin access required"}), 403

    search_query = request.args.get('search', '')
    query = Booking.query.join(User, Booking.user_id == User.user_id).join(Trek, Booking.trek_id == Trek.trek_id)

    if search_query:
        query = query.filter(
            (User.username.like(f"%{search_query}%")) | 
            (Trek.trek_name.like(f"%{search_query}%")) |
            (Trek.trek_location.like(f"%{search_query}%"))
        )

    bookings = query.order_by(Booking.booking_date.desc()).all()
    result = []
    for b in bookings:
        result.append({
            "booking_id": b.booking_id,
            "booking_date": b.booking_date.strftime('%Y-%m-%d %H:%M:%S'),
            "booking_status": b.booking_status,
            "user_id": b.user_id,
            "username": b.user.username,
            "trek_id": b.trek_id,
            "trek_name": b.trek.trek_name,
            "trek_location": b.trek.trek_location,
            "start_date": b.trek.start_date.strftime('%Y-%m-%d'),
            "end_date": b.trek.end_date.strftime('%Y-%m-%d')
        })
    return jsonify(result), 200
