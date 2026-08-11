from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, login_required, current_user
from werkzeug.security import check_password_hash
from models import db
from models.user import User
from models.subject import Subject, Module
from models.quiz import Quiz, Question

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        admin = User.query.filter_by(email=email, is_admin=True).first()
        
        if admin and check_password_hash(admin.password, password):
            login_user(admin)
            return redirect(url_for('admin.admin_dashboard'))
        flash('Invalid Admin Credentials.', 'danger')
    return render_template('admin_login.html')

@admin_bp.route('/admin/dashboard', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access restricted to administrators.', 'danger')
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add_subject':
            name = request.form.get('name')
            class_level = int(request.form.get('class_level'))
            description = request.form.get('description')
            db.session.add(Subject(name=name, class_level=class_level, description=description))
            db.session.commit()
            flash('Subject created!', 'success')
            
        elif action == 'add_module':
            subject_id = int(request.form.get('subject_id'))
            title = request.form.get('title')
            notes = request.form.get('lesson_notes')
            db.session.add(Module(subject_id=subject_id, title=title, lesson_notes=notes))
            db.session.commit()
            flash('Module created!', 'success')
            
        elif action == 'add_quiz':
            module_id = int(request.form.get('module_id'))
            title = request.form.get('title')
            is_mock = 'is_mocktest' in request.form
            db.session.add(Quiz(module_id=module_id, title=title, is_mocktest=is_mock))
            db.session.commit()
            flash('Quiz created!', 'success')

        elif action == 'add_question':
            quiz_id = int(request.form.get('quiz_id'))
            q = Question(
                quiz_id=quiz_id,
                question_text=request.form.get('question_text'),
                option_a=request.form.get('option_a'),
                option_b=request.form.get('option_b'),
                option_c=request.form.get('option_c'),
                option_d=request.form.get('option_d'),
                correct_option=request.form.get('correct_option'),
                explanation=request.form.get('explanation')
            )
            db.session.add(q)
            db.session.commit()
            flash('Question added to quiz!', 'success')

    subjects = Subject.query.all()
    modules = Module.query.all()
    quizzes = Quiz.query.all()
    students = User.query.filter_by(is_admin=False).all()
    
    return render_template('admin_dashboard.html', subjects=subjects, modules=modules, quizzes=quizzes, students=students)