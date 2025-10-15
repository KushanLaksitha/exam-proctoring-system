from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import login_required, current_user
from models.models import db, Exam, Question, Result, Response, ExamAssignment
from datetime import datetime, timedelta
import random

exam_bp = Blueprint('exam', __name__)


@exam_bp.route('/exam/<int:exam_id>/start', methods=['GET', 'POST'])
@login_required
def start_exam(exam_id):
    """Start an exam - verify permissions and create result entry"""
    exam = Exam.query.get_or_404(exam_id)
    
    # Check if exam is active
    if not exam.is_active:
        flash('This exam is not currently active.', 'warning')
        return redirect(url_for('main.dashboard'))
    
    # Check if student is assigned to this exam
    assignment = ExamAssignment.query.filter_by(
        exam_id=exam_id,
        user_id=current_user.id
    ).first()
    
    if not assignment and current_user.role == 'student':
        flash('You are not assigned to this exam.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    # Check for existing attempts
    attempt_count = Result.query.filter_by(
        exam_id=exam_id,
        user_id=current_user.id
    ).count()
    
    if attempt_count >= exam.max_attempts:
        flash(f'You have reached the maximum number of attempts ({exam.max_attempts}) for this exam.', 'warning')
        return redirect(url_for('main.dashboard'))
    
    # Check for in-progress attempt
    in_progress = Result.query.filter_by(
        exam_id=exam_id,
        user_id=current_user.id,
        status='in_progress'
    ).first()
    
    if in_progress:
        # Resume exam
        return redirect(url_for('exam.take_exam', exam_id=exam_id, result_id=in_progress.id))
    
    if request.method == 'POST':
        # Webcam verification passed, start exam
        try:
            # Create result entry
            result = Result(
                exam_id=exam_id,
                user_id=current_user.id,
                total_marks=exam.total_marks,
                start_time=datetime.utcnow(),
                attempt_number=attempt_count + 1
            )
            db.session.add(result)
            db.session.commit()
            
            # Store exam start time in session
            session[f'exam_{exam_id}_start'] = datetime.utcnow().isoformat()
            
            return redirect(url_for('exam.take_exam', exam_id=exam_id, result_id=result.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error starting exam: {str(e)}', 'danger')
            return redirect(url_for('main.dashboard'))
    
    return render_template('exam_start.html', exam=exam)


@exam_bp.route('/exam/<int:exam_id>/take/<int:result_id>')
@login_required
def take_exam(exam_id, result_id):
    """Main exam interface"""
    exam = Exam.query.get_or_404(exam_id)
    result = Result.query.get_or_404(result_id)
    
    # Security check
    if result.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    if result.status != 'in_progress':
        flash('This exam attempt has already been submitted.', 'warning')
        return redirect(url_for('exam.view_result', result_id=result.id))
    
    # Check if time expired
    time_limit = timedelta(minutes=exam.duration)
    elapsed_time = datetime.utcnow() - result.start_time
    
    if elapsed_time > time_limit:
        # Auto-submit
        return redirect(url_for('exam.submit_exam', exam_id=exam_id, result_id=result_id))
    
    # Get questions
    questions = Question.query.filter_by(exam_id=exam_id).order_by(Question.order_num).all()
    
    if exam.shuffle_questions:
        random.shuffle(questions)
    
    # Get existing responses
    responses = {r.question_id: r.answer_selected for r in result.responses.all()}
    
    # Calculate remaining time
    remaining_seconds = int((time_limit - elapsed_time).total_seconds())
    
    return render_template('exam_page.html',
                          exam=exam,
                          result=result,
                          questions=questions,
                          responses=responses,
                          remaining_seconds=remaining_seconds)


@exam_bp.route('/exam/save_answer', methods=['POST'])
@login_required
def save_answer():
    """Save answer via AJAX"""
    data = request.get_json()
    
    result_id = data.get('result_id')
    question_id = data.get('question_id')
    answer = data.get('answer')
    
    try:
        result = Result.query.get(result_id)
        
        if not result or result.user_id != current_user.id:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        if result.status != 'in_progress':
            return jsonify({'success': False, 'message': 'Exam already submitted'}), 400
        
        # Check if response exists
        response = Response.query.filter_by(
            result_id=result_id,
            question_id=question_id
        ).first()
        
        if response:
            response.answer_selected = answer
            response.answered_at = datetime.utcnow()
        else:
            response = Response(
                result_id=result_id,
                question_id=question_id,
                user_id=current_user.id,
                answer_selected=answer
            )
            db.session.add(response)
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Answer saved'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@exam_bp.route('/exam/<int:exam_id>/submit/<int:result_id>', methods=['POST'])
@login_required
def submit_exam(exam_id, result_id):
    """Submit exam and calculate score"""
    result = Result.query.get_or_404(result_id)
    exam = Exam.query.get_or_404(exam_id)
    
    # Security check
    if result.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    if result.status != 'in_progress':
        flash('Exam already submitted.', 'warning')
        return redirect(url_for('exam.view_result', result_id=result_id))
    
    try:
        # Mark as completed
        result.end_time = datetime.utcnow()
        result.time_taken = int((result.end_time - result.start_time).total_seconds())
        result.status = 'completed'
        
        # Calculate score
        total_score = 0
        responses = Response.query.filter_by(result_id=result_id).all()
        
        for response in responses:
            question = Question.query.get(response.question_id)
            if question:
                # Check answer
                if response.answer_selected and response.answer_selected.strip().lower() == question.correct_answer.strip().lower():
                    response.is_correct = True
                    response.marks_obtained = question.marks
                    total_score += question.marks
                else:
                    response.is_correct = False
                    response.marks_obtained = 0
        
        result.score = total_score
        result.calculate_percentage()
        
        db.session.commit()
        
        flash('Exam submitted successfully!', 'success')
        return redirect(url_for('exam.view_result', result_id=result_id))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error submitting exam: {str(e)}', 'danger')
        return redirect(url_for('exam.take_exam', exam_id=exam_id, result_id=result_id))


@exam_bp.route('/result/<int:result_id>')
@login_required
def view_result(result_id):
    """View exam result"""
    result = Result.query.get_or_404(result_id)
    
    # Security check
    if result.user_id != current_user.id and current_user.role not in ['admin', 'instructor']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    exam = result.exam
    
    # Get all responses with questions
    responses = db.session.query(Response, Question).join(Question).filter(
        Response.result_id == result_id
    ).all()
    
    # Check if exam allows showing results
    show_answers = exam.show_results or current_user.role in ['admin', 'instructor']
    
    return render_template('results.html',
                          result=result,
                          exam=exam,
                          responses=responses,
                          show_answers=show_answers)