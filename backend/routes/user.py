from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.models import db, User, Trek, Booking
from werkzeug.security import generate_password_hash
import json
import redis

user_bp = Blueprint('user', __name__)

# Cache Helper
def get_redis_client():
    try:
        return redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    except Exception as e:
        print("Redis connection error:", e)
        return None

@user_bp.route('/user/profile', methods=['GET', 'PUT'])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)

    if request.method == 'GET':
        return jsonify({
            "username": user.username,
            "email": user.email,
            "phone_number": user.phone_number,
            "role": user.role
        }), 200

    data = request.get_json()
    email = data.get('email')
    phone_number = data.get('phone_number')
    password = data.get('password')

    if email:
        existing = User.query.filter(User.email == email, User.user_id != user_id).first()
        if existing:
            return jsonify({"message": "Email already in use"}), 409
        user.email = email
    
    if phone_number is not None:
        user.phone_number = phone_number

    if password:
        user.password = generate_password_hash(password)

    db.session.commit()
    return jsonify({"message": "Profile updated successfully"}), 200


@user_bp.route('/user/treks', methods=['GET'])
@jwt_required()
def get_open_treks():
    # Caching implementation
    r = get_redis_client()
    cached_data = None
    
    if r:
        try:
            cached_data = r.get('open_treks')
        except Exception as e:
            print("Redis read error:", e)

    if cached_data:
        # Load from cache
        treks_list = json.loads(cached_data)
        print("Serving open treks from Redis cache!")
    else:
        # Query from DB: fetch Approved or Open treks
        treks = Trek.query.filter(Trek.trek_status.in_(['Approved', 'Open'])).all()
        treks_list = []
        for t in treks:
            treks_list.append({
                "trek_id": t.trek_id,
                "trek_name": t.trek_name,
                "trek_location": t.trek_location,
                "trek_difficulty": t.trek_difficulty,
                "trek_duration": t.trek_duration,
                "trek_description": t.trek_description,
                "trek_available_slots": t.trek_available_slots,
                "trek_status": t.trek_status,
                "start_date": t.start_date.strftime('%Y-%m-%d'),
                "end_date": t.end_date.strftime('%Y-%m-%d')
            })
        
        # Save to cache with 60s expiration
        if r:
            try:
                r.set('open_treks', json.dumps(treks_list), ex=60)
                print("Open treks saved to Redis cache!")
            except Exception as e:
                print("Redis write error:", e)

    # Apply filters dynamically (filters are not cached since they vary per request)
    difficulty = request.args.get('difficulty')
    location = request.args.get('location')
    duration = request.args.get('duration')
    search = request.args.get('search')

    filtered_list = treks_list

    if search:
        search = search.lower()
        filtered_list = [t for t in filtered_list if search in t['trek_name'].lower() or search in t['trek_location'].lower()]

    if difficulty:
        filtered_list = [t for t in filtered_list if t['trek_difficulty'].lower() == difficulty.lower()]

    if location:
        filtered_list = [t for t in filtered_list if location.lower() in t['trek_location'].lower()]

    if duration:
        filtered_list = [t for t in filtered_list if duration.lower() in t['trek_duration'].lower()]

    return jsonify(filtered_list), 200


@user_bp.route('/user/bookings', methods=['POST'])
@jwt_required()
def book_trek():
    user_id = int(get_jwt_identity())
    
    # Check if user is active
    user = User.query.get(user_id)
    if not user.is_active:
        return jsonify({"message": "Your account has been deactivated/blacklisted. You cannot make bookings."}), 403

    data = request.get_json()
    trek_id = data.get('trek_id')
    if not trek_id:
        return jsonify({"message": "Missing trek_id"}), 400

    trek = Trek.query.get_or_404(trek_id)

    # 1. Allow booking only when trek status is Open
    if trek.trek_status != 'Open':
        return jsonify({"message": "Bookings are allowed only when the trek status is 'Open'"}), 400

    # 2. Prevent overbooking beyond available slots
    if trek.trek_available_slots <= 0:
        return jsonify({"message": "No available slots left for this trek"}), 400

    # 3. Prevent duplicate bookings for same trek
    duplicate = Booking.query.filter_by(user_id=user_id, trek_id=trek_id).filter(Booking.booking_status != 'Cancelled').first()
    if duplicate:
        return jsonify({"message": "You have already booked this trek"}), 400

    # Create Booking
    booking = Booking(
        user_id=user_id,
        trek_id=trek_id,
        booking_status='Booked'
    )
    
    # Decrement slots
    trek.trek_available_slots -= 1

    db.session.add(booking)
    db.session.commit()

    # Clear cached treks list since slots changed
    r = get_redis_client()
    if r:
        try:
            r.delete('open_treks')
        except Exception as e:
            print("Redis clear error:", e)

    return jsonify({"message": "Trek booked successfully!", "booking_id": booking.booking_id}), 201


@user_bp.route('/user/bookings', methods=['GET'])
@jwt_required()
def get_user_bookings():
    user_id = int(get_jwt_identity())
    
    bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.booking_date.desc()).all()
    result = []
    for b in bookings:
        result.append({
            "booking_id": b.booking_id,
            "booking_date": b.booking_date.strftime('%Y-%m-%d %H:%M:%S'),
            "booking_status": b.booking_status,
            "trek_id": b.trek_id,
            "trek_name": b.trek.trek_name,
            "trek_location": b.trek.trek_location,
            "start_date": b.trek.start_date.strftime('%Y-%m-%d'),
            "end_date": b.trek.end_date.strftime('%Y-%m-%d')
        })
    return jsonify(result), 200


@user_bp.route('/user/bookings/<int:booking_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_booking(booking_id):
    user_id = int(get_jwt_identity())
    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != user_id:
        return jsonify({"message": "Access denied"}), 403

    if booking.booking_status == 'Cancelled':
        return jsonify({"message": "Booking is already cancelled"}), 400

    if booking.booking_status == 'Completed':
        return jsonify({"message": "Cannot cancel a completed trek"}), 400

    booking.booking_status = 'Cancelled'
    
    # Return slot to trek
    trek = Trek.query.get(booking.trek_id)
    if trek:
        trek.trek_available_slots += 1

    db.session.commit()

    # Clear cache
    r = get_redis_client()
    if r:
        try:
            r.delete('open_treks')
        except Exception as e:
            print("Redis clear error:", e)

    return jsonify({"message": "Booking cancelled successfully"}), 200
