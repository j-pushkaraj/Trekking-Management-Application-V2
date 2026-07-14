from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.models import db, User, Trek, Booking

staff_bp = Blueprint('staff', __name__)

def check_staff():
    claims = get_jwt()
    if claims.get('role') != 'staff':
        return False
    return True

@staff_bp.route('/staff/treks', methods=['GET'])
@jwt_required()
def get_assigned_treks():
    if not check_staff():
        return jsonify({"message": "Staff access required"}), 403

    staff_id = int(get_jwt_identity())
    treks = Trek.query.filter_by(staff_id=staff_id).all()
    
    result = []
    for t in treks:
        # Count bookings that are Confirm/Booked
        registered_count = Booking.query.filter_by(trek_id=t.trek_id).filter(Booking.booking_status != 'Cancelled').count()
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
            "registered_count": registered_count
        })
    return jsonify(result), 200

@staff_bp.route('/staff/treks/<int:trek_id>/participants', methods=['GET'])
@jwt_required()
def get_trek_participants(trek_id):
    if not check_staff():
        return jsonify({"message": "Staff access required"}), 403

    staff_id = int(get_jwt_identity())
    trek = Trek.query.get_or_404(trek_id)

    # Ensure only assigned staff can view
    if trek.staff_id != staff_id:
        return jsonify({"message": "Access denied. You are not the assigned staff for this trek."}), 403

    bookings = Booking.query.filter_by(trek_id=trek_id).all()
    result = []
    for b in bookings:
        result.append({
            "booking_id": b.booking_id,
            "booking_status": b.booking_status,
            "booking_date": b.booking_date.strftime('%Y-%m-%d %H:%M:%S'),
            "user_id": b.user_id,
            "username": b.user.username,
            "email": b.user.email,
            "phone_number": b.user.phone_number
        })
    return jsonify(result), 200

@staff_bp.route('/staff/treks/<int:trek_id>', methods=['PUT'])
@jwt_required()
def update_trek_details(trek_id):
    if not check_staff():
        return jsonify({"message": "Staff access required"}), 403

    staff_id = int(get_jwt_identity())
    trek = Trek.query.get_or_404(trek_id)

    # Ensure only assigned staff can manage
    if trek.staff_id != staff_id:
        return jsonify({"message": "Access denied. You are not the assigned staff for this trek."}), 403

    data = request.get_json()
    
    # Allow updating available slots and status
    if 'trek_available_slots' in data:
        trek.trek_available_slots = int(data.get('trek_available_slots'))
    if 'trek_status' in data:
        status = data.get('trek_status')
        # Allowed statuses: Pending, Approved, Open, Closed, Started, Completed
        if status in ['Pending', 'Approved', 'Open', 'Closed', 'Started', 'Completed']:
            trek.trek_status = status
            
            # If marked Completed, we can also mark active bookings as Completed
            if status == 'Completed':
                active_bookings = Booking.query.filter_by(trek_id=trek_id, booking_status='Booked').all()
                for b in active_bookings:
                    b.booking_status = 'Completed'
        else:
            return jsonify({"message": f"Invalid trek status: {status}"}), 400

    db.session.commit()

    # Clear cached open treks
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.delete('open_treks')
    except Exception as e:
        print("Redis clear cache error:", e)

    return jsonify({"message": "Trek details updated successfully"}), 200
