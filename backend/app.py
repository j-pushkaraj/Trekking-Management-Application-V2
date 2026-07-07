from flask import Flask
from models.models import db, User 
from werkzeug.security import generate_password_hash

app = Flask(__name__)
# Configure the SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekking.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Function to setup database and seed admin
def setup_app():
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
    app.run(debug=True)