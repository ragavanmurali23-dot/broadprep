from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        password = request.form.get('password')
        class_level = request.form.get('class_level')
        sec_question = request.form.get('security_question')
        sec_answer = request.form.get('security_answer', '').strip().lower()
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register'))
            
        hashed_pw = generate_password_hash(password)
        hashed_ans = generate_password_hash(sec_answer)  # Hash answer for security
        
        new_user = User(
            full_name=full_name, 
            email=email, 
            password=hashed_pw, 
            class_level=int(class_level),
            security_question=sec_question,
            security_answer=hashed_ans
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email, is_admin=False).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('student.dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))

# --- FORGOT PASSWORD (STEP 1: Verify Email) ---
@auth_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        if not user:
            flash('No account found with that email address.', 'danger')
            return redirect(url_for('auth.forgot_password'))
        
        if not user.security_question:
            flash('Security question not set for this account. Please contact Admin.', 'warning')
            return redirect(url_for('auth.forgot_password'))
            
        session['reset_user_id'] = user.id
        return redirect(url_for('auth.reset_password'))
        
    return render_template('forgot_password.html')

# --- RESET PASSWORD (STEP 2: Answer Question & Set New Password) ---
@auth_bp.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    user_id = session.get('reset_user_id')
    if not user_id:
        flash('Session expired. Please enter your email again.', 'danger')
        return redirect(url_for('auth.forgot_password'))
        
    user = User.query.get(user_id)
    
    if request.method == 'POST':
        user_answer = request.form.get('security_answer', '').strip().lower()
        new_password = request.form.get('new_password')
        
        if check_password_hash(user.security_answer, user_answer):
            user.password = generate_password_hash(new_password)
            db.session.commit()
            session.pop('reset_user_id', None)
            
            flash('Password reset successfully! You can now log in.', 'success')
            return redirect(url_for('admin.admin_login') if user.is_admin else url_for('auth.login'))
        else:
            flash('Incorrect answer to the security question.', 'danger')
            
    return render_template('reset_password.html', user=user)