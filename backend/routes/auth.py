from flask import Blueprint, request, jsonify
from models.models import db, User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods = ['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')

    if not data or not username or not password or not email:
        return jsonify({"message" : "Missing required fields"}), 400
    
    existing_user = User.query.filter_by(username = username).first()
    if existing_user:
        return jsonify({"message" : "Username already exists"}), 409
    
    existing_email = User.query.filter_by(email = email).first()
    if existing_email:
        return jsonify({"message" : "Email already exists"}), 409
    phone_number = data.get('phone_number')
    
    hashed_password = generate_password_hash(password)

    new_user = User(
        username = username,
        password = hashed_password,
        email = email,
        phone_number = phone_number,
        role ='user',
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message" : "User registered successfully"}), 201


@auth_bp.route('/login', methods = ['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not data or not username or not password:
        return jsonify({"message" : "Missing required fields"}), 400
    
    
    user = User.query.filter_by(username=username).first()
    
    if user and check_password_hash(user.password, password):
        if not user.is_active:
            return jsonify({"message": "Your account has been deactivated/blacklisted"}), 403
            
        access_token = create_access_token(
            identity=str(user.user_id), 
            additional_claims={"role": user.role}
        )
        return jsonify({
            "message": "Login successful",
            "access_token": access_token
        }), 200
    else:
        return jsonify(
            {
                "message" : "Invalid username or password"
            }
        ), 401

