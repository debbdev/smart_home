from flask import Flask
from extensions import db, login_manager
from views import app_blueprint
from models import User
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smart-devices.db'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Recommended

db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'app_blueprint.login'  

# Register blueprint
app.register_blueprint(app_blueprint)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  
    app.run(debug=True)