from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from routes.auth_routes import role_required
from models.models import db, Exam, Question, Result, User, ExamAssignment
from datetime import datetime
from sqlalchemy import func

instructor_bp = Blueprint('instructor', __name__, url_prefix='/instructor')


@instructor_bp.route('/dashboard')
@login_required
@role_required('instructor', 'admin')
def instructor_dashboard():
    """Instructor dashboard"""
    # Get instructor's exams
    exams = Exam.query.filter_by(created_by=current_user.id).order_by(Exam.created_at.desc()).all()
    
    # Statistics
    total_exams = len(exams)
    active_exams = sum(1 for exam in exams if exam.is_active)
    
    # Total students who took exams
    total_attempts = Result.query.join(Exam).filter(
        Exam.created_by == current_user.id
    ).count()
    
    # Recent results
    recent_results = Result.query.join(Exam).filter(
        Exam.created_by == current_user.id,
        Result.status == 'completed'
    ).order_by(Result.end_time.desc()).limit(10).all()
    
    return render_template('instructor_panel.html',
                          exams=exams,
                          total_exams=total_exams,
                          active_exams=active_exams,
                          total_attempts=total_attempts,
                          recent_results=recent_results)


@instructor_bp.route('/exam/create', methods=['GET', 'POST'])
@login_required
@role_required('instructor', 'admin')
def create_exam():
    """Create new exam"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        duration = request.form.get('duration', type=int)
        total_marks = request.form.get('total_marks', type=int)
        passing_marks = request.form.get('passing_marks', type=int)
        shuffle_questions = request.form.get('shuffle_questions') == 'on'
        show_results = request.form.get('show_results') == 'on'
        proctoring_enabled = request.form.get('proctoring_enabled') == 'on'
        max_attempts = request.form.get('max_attempts', type=int, default=1)
        
        if not all([title, duration, total_marks]):
            flash('Please fill in all required fields.', 'danger')
            return render_template('exam_create.html')
        
        try:
            exam = Exam(
                title=title,
                description=description,
                duration=duration,
                total_marks=total_marks,
                passing_marks=passing_marks or 0,
                created_by=current_user.id,
                shuffle_questions=shuffle_questions,
                show_results=show_results,
                proctoring_enabled=proctoring_enabled,
                max_attempts=max_attempts
            )
            
            db.session.add(exam)
            db.session.commit()
            
            flash('Exam created successfully! Now add questions.', 'success')
            return redirect(url_for('instructor.add_questions', exam_id=exam.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating exam: {str(e)}', 'danger')
    
    return render_template('exam_create.html')


@instructor_bp.route('/exam/<int:exam_id>/questions', methods=['GET', 'POST'])
@login_required
@role_required('instructor', 'admin')
def add_questions(exam_id):
    """Add questions to exam"""
    exam = Exam.query.get_or_404(exam_id)
    
    # Security check
    if exam.created_by != current_user.id and current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('instructor.instructor_dashboard'))
    
    if request.method == 'POST':
        question_text = request.form.get('question_text', '').strip()
        question_type = request.form.get('question_type', 'mcq')
        option_a = request.form.get('option_a', '').strip()
        option_b = request.form.get('option_b', '').strip()
        option_c = request.form.get('option_c', '').strip()
        option_d = request.form.get('option_d', '').strip()
        correct_answer = request.form.get('correct_answer', '').strip()
        marks = request.form.get('marks', type=int, default=1)
        
        if not question_text or not correct_answer:
            flash('Question text and correct answer are required.', 'danger')
            return render_template('exam_questions.html', exam=exam, questions=exam.questions.all())
        
        try:
            # Get current question count for ordering
            question_count = Question.query.filter_by(exam_id=exam_id).count()
            
            question = Question(
                exam_id=exam_id,
                question_text=question_text,
                question_type=question_type,
                option_a=option_a,
                option_b=option_b,
                option_c=option_c,
                option_d=option_d,
                correct_answer=correct_answer,
                marks=marks,
                order_num=question_count + 1
            )
            
            db.session.add(question)
            db.session.commit()
            
            flash('Question added successfully!', 'success')
            return redirect(url_for('instructor.add_questions', exam_id=exam_id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding question: {str(e)}', 'danger')
    
    questions = Question.query.filter_by(exam_id=exam_id).order_by(Question.order_num).all()
    return render_template('exam_questions.html', exam=exam, questions=questions)


@instructor_bp.route('/exam/<int:exam_id>/delete', methods=['POST'])
@login_required
@role_required('instructor', 'admin')
def delete_exam(exam_id):
    """Delete an exam"""
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.created_by != current_user.id and current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('instructor.instructor_dashboard'))
    
    try:
        db.session.delete(exam)
        db.session.commit()
        flash('Exam deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting exam: {str(e)}', 'danger')
    
    return redirect(url_for('instructor.instructor_dashboard'))


@instructor_bp.route('/question/<int:question_id>/delete', methods=['POST'])
@login_required
@role_required('instructor', 'admin')
def delete_question(question_id):
    """Delete a question"""
    question = Question.query.get_or_404(question_id)
    exam = question.exam
    
    if exam.created_by != current_user.id and current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        db.session.delete(question)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Question deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@instructor_bp.route('/exam/<int:exam_id>/assign', methods=['GET', 'POST'])
@login_required
@role_required('instructor', 'admin')
def assign_exam(exam_id):
    """Assign exam to students"""
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.created_by != current_user.id and current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('instructor.instructor_dashboard'))
    
    if request.method == 'POST':
        student_ids = request.form.getlist('student_ids[]')
        
        if not student_ids:
            flash('Please select at least one student.', 'warning')
            return redirect(url_for('instructor.assign_exam', exam_id=exam_id))
        
        try:
            for student_id in student_ids:
                # Check if already assigned
                existing = ExamAssignment.query.filter_by(
                    exam_id=exam_id,
                    user_id=student_id
                ).first()
                
                if not existing:
                    assignment = ExamAssignment(
                        exam_id=exam_id,
                        user_id=student_id,
                        assigned_by=current_user.id
                    )
                    db.session.add(assignment)
            
            db.session.commit()
            flash(f'Exam assigned to {len(student_ids)} student(s).', 'success')
            return redirect(url_for('instructor.exam_analytics', exam_id=exam_id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error assigning exam: {str(e)}', 'danger')
    
    # Get all students
    students = User.query.filter_by(role='student', is_active=True).all()
    
    # Get already assigned students
    assigned_ids = [ea.user_id for ea in ExamAssignment.query.filter_by(exam_id=exam_id).all()]
    
    return render_template('exam_assign.html', exam=exam, students=students, assigned_ids=assigned_ids)


@instructor_bp.route('/exam/<int:exam_id>/analytics')
@login_required
@role_required('instructor', 'admin')
def exam_analytics(exam_id):
    """View exam analytics and results"""
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.created_by != current_user.id and current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('instructor.instructor_dashboard'))
    
    # Get all results for this exam
    results = Result.query.filter_by(exam_id=exam_id, status='completed').all()
    
    # Calculate statistics
    if results:
        scores = [r.percentage for r in results]
        avg_score = sum(scores) / len(scores)
        max_score = max(scores)
        min_score = min(scores)
        
        # Pass/fail count
        pass_count = sum(1 for r in results if r.score >= exam.passing_marks)
        fail_count = len(results) - pass_count
    else:
        avg_score = max_score = min_score = 0
        pass_count = fail_count = 0
    
    return render_template('exam_analytics.html',
                          exam=exam,
                          results=results,
                          avg_score=round(avg_score, 2),
                          max_score=round(max_score, 2),
                          min_score=round(min_score, 2),
                          pass_count=pass_count,
                          fail_count=fail_count)