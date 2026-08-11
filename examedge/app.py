from flask import Flask, render_template
from flask_login import LoginManager
from config import Config
from models import db
from models.user import User
from werkzeug.security import generate_password_hash

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.quiz import quiz_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(admin_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    # Create tables and initial default admin user with Security Question
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(email='admin@examedge.com').first()
        if not admin:
            default_admin = User(
                full_name='System Admin',
                email='admin@examedge.com',
                password=generate_password_hash('admin123'),
                is_admin=True,
                security_question="What is the system admin keyword?",
                security_answer=generate_password_hash("examedge") # Default security answer: examedge
            )
            db.session.add(default_admin)
            db.session.commit()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)