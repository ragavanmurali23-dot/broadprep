from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.quiz import Quiz, Question
from models.result import Result

quiz_bp = Blueprint('quiz', __name__)

@quiz_bp.route('/quiz/<int:quiz_id>')
@login_required
def take_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    return render_template('quiz.html', quiz=quiz)

@quiz_bp.route('/mocktest')
@login_required
def mocktest():
    mock_quizzes = Quiz.query.filter_by(is_mocktest=True).all()
    return render_template('mocktest.html', quizzes=mock_quizzes)

@quiz_bp.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
@login_required
def submit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions
    score = 0
    total = len(questions)
    
    breakdown = []
    
    for q in questions:
        user_ans = request.form.get(f'q_{q.id}')
        is_correct = (user_ans == q.correct_option)
        if is_correct:
            score += 1
        breakdown.append({
            'question': q.question_text,
            'user_ans': user_ans,
            'correct': q.correct_option,
            'is_correct': is_correct,
            'explanation': q.explanation
        })
        
    percentage = round((score / total) * 100, 2) if total > 0 else 0
    
    if percentage >= 80:
        recommendation = "Outstanding performance! Revisit weak areas to maintain precision."
    elif percentage >= 50:
        recommendation = "Fair attempt. Review core lesson notes before re-attempting."
    else:
        recommendation = "Requires immediate revision. Go over fundamental concept guides again."
        
    result = Result(
        user_id=current_user.id,
        quiz_id=quiz.id,
        score=score,
        total_questions=total,
        percentage=percentage,
        recommendation=recommendation
    )
    db.session.add(result)
    db.session.commit()
    
    return render_template('result.html', result=result, quiz=quiz, breakdown=breakdown)