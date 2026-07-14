from flask import Flask, send_from_directory
from models.models import db, User 
from werkzeug.security import generate_password_hash
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.staff import staff_bp
from routes.user import user_bp
from routes.jobs import jobs_bp
import os

app = Flask(__name__, static_folder='static')
CORS(app)

from datetime import timedelta

# Configure the SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekking.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["JWT_SECRET_KEY"] = "MAD-2" 
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=1) 

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(admin_bp, url_prefix='/api')
app.register_blueprint(staff_bp, url_prefix='/api')
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(jobs_bp, url_prefix='/api')

jwt = JWTManager(app)
db.init_app(app)

# Serve static exports and reports
@app.route('/api/static/<path:filename>')
def serve_static(filename):
    static_dir = app.static_folder or os.path.join(app.root_path, 'static')
    return send_from_directory(static_dir, filename)

# Function to setup database and seed admin
def setup_app():
    # Ensure static directory exists
    static_dir = app.static_folder or os.path.join(app.root_path, 'static')
    os.makedirs(os.path.join(static_dir, 'reports'), exist_ok=True)
    os.makedirs(os.path.join(static_dir, 'exports'), exist_ok=True)
    
    with app.app_context():
        # 1. Create all tables
        db.create_all()
        
        # 2. Check if admin exists
        admin = User.query.filter_by(role='admin').first()
        
        # 3. If not, create admin
        if not admin:
            admin = User(
                username='admin',
                email='admin@trek.com',
                role='admin',
                password=generate_password_hash('admin@123') 
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created!")

if __name__ == '__main__':
    setup_app()
    app.run(debug=True, port=5001)