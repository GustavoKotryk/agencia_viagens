from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = "Você precisa logar para acessar esta página."
    app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
    
    
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, '..', 'instance', 'agencia.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    
    os.makedirs(os.path.join(basedir, '..', 'instance'), exist_ok=True)

    
    db.init_app(app)
    login_manager.init_app(app)

    
    from .models import User, TravelPackage, Reservation, Transaction

    
    with app.app_context():
        db.create_all()
        
       
        from werkzeug.security import generate_password_hash
        if not User.query.filter_by(email='admin@teste.com').first():
            admin_user = User(
                email='admin@teste.com',
                password=generate_password_hash('admin123'),
                role='admin',
                name='Administrador'
            )
            db.session.add(admin_user)
            db.session.commit()

    
    from .auth import bp as auth_bp
    from .main import bp as main_bp
    from .admin import bp as admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)

    return app