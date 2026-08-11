from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db
from models.subject import Subject, Module
from models.result import Result
from werkzeug.security import generate_password_hash

student_bp = Blueprint('student', __name__)

@student_bp.route('/dashboard')
@login_required
def dashboard():
    results = Result.query.filter_by(user_id=current_user.id).order_by(Result.timestamp.desc()).all()
    total_quizzes = len(results)
    avg_score = round(sum([r.percentage for r in results]) / total_quizzes, 1) if total_quizzes > 0 else 0
    
    subjects = Subject.query.filter_by(class_level=current_user.class_level).all()
    
    # Calculate performance stats for Chart.js
    score_labels = [r.timestamp.strftime('%d %b') for r in results[:5]][::-1]
    score_data = [r.percentage for r in results[:5]][::-1]

    return render_template('dashboard.html', 
                           results=results[:5], 
                           total_quizzes=total_quizzes, 
                           avg_score=avg_score, 
                           subjects=subjects,
                           score_labels=score_labels,
                           score_data=score_data)

@student_bp.route('/subjects')
@login_required
def subjects():
    class_filter = request.args.get('class_level', current_user.class_level, type=int)
    subject_list = Subject.query.filter_by(class_level=class_filter).all()
    return render_template('subjects.html', subjects=subject_list, selected_class=class_filter)

@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.class_level = int(request.form.get('class_level'))
        
        new_pw = request.form.get('password')
        if new_pw:
            current_user.password = generate_password_hash(new_pw, method='scrypt')
            
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student.profile'))
        
    return render_template('profile.html')