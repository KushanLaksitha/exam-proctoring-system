from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models.models import db, Exam, Result, ExamAssignment
from sqlalchemy import func

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard - role-based content"""
    if current_user.role == 'admin':
        return redirect(url_for('admin.admin_dashboard'))
    elif current_user.role == 'instructor':
        return redirect(url_for('instructor.instructor_dashboard'))
    else:
        return student_dashboard()


def student_dashboard():
    """Student dashboard with available exams and results"""
    # Get assigned exams
    assigned_exam_ids = [ea.exam_id for ea in 
                         db.session.query(ExamAssignment.exam_id)
                         .filter_by(user_id=current_user.id).all()]
    
    available_exams = Exam.query.filter(
        Exam.id.in_(assigned_exam_ids),
        Exam.is_active == True
    ).all() if assigned_exam_ids else []
    
    # Get completed exams
    completed_results = Result.query.filter_by(
        user_id=current_user.id,
        status='completed'
    ).order_by(Result.end_time.desc()).limit(10).all()
    
    # Get in-progress exams
    in_progress_results = Result.query.filter_by(
        user_id=current_user.id,
        status='in_progress'
    ).all()
    
    # Calculate statistics
    total_exams = len(completed_results)
    avg_score = db.session.query(func.avg(Result.percentage)).filter_by(
        user_id=current_user.id,
        status='completed'
    ).scalar() or 0
    
    return render_template('dashboard.html',
                          available_exams=available_exams,
                          completed_results=completed_results,
                          in_progress_results=in_progress_results,
                          total_exams=total_exams,
                          avg_score=round(avg_score, 2))