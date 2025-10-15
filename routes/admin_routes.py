from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from routes.auth_routes import role_required
from models.models import db, User, Exam, Result, ProctorLog
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    """Admin dashboard with system statistics"""
    # User statistics
    total_users = User.query.count()
    total_students = User.query.filter_by(role='student').count()
    total_instructors = User.query.filter_by(role='instructor').count()
    total_admins = User.query.filter_by(role='admin').count()
    
    # Exam statistics
    total_exams = Exam.query.count()
    active_exams = Exam.query.filter_by(is_active=True).count()
    
    # Result statistics
    total_attempts = Result.query.count()
    completed_attempts = Result.query.filter_by(status='completed').count()
    
    # Recent activity
    recent_results = Result.query.filter_by(status='completed').order_by(
        Result.end_time.desc()
    ).limit(10).all()
    
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    
    # Proctoring alerts
    total_alerts = ProctorLog.query.count()
    high_severity_alerts = ProctorLog.query.filter_by(severity='high').count()
    
    return render_template('admin_panel.html',
                          total_users=total_users,
                          total_students=total_students,
                          total_instructors=total_instructors,
                          total_admins=total_admins,
                          total_exams=total_exams,
                          active_exams=active_exams,
                          total_attempts=total_attempts,
                          completed_attempts=completed_attempts,
                          recent_results=recent_results,
                          recent_users=recent_users,
                          total_alerts=total_alerts,
                          high_severity_alerts=high_severity_alerts)


@admin_bp.route('/users')
@login_required
@role_required('admin')
def manage_users():
    """Manage all users"""
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=users)


@admin_bp.route('/user/create', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def create_user():
    """Create new user (any role)"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        full_name = request.form.get('full_name', '').strip()
        role = request.form.get('role', 'student')
        
        if not all([username, email, password, full_name]):
            flash('All fields are required.', 'danger')
            return render_template('admin_create_user.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return render_template('admin_create_user.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('admin_create_user.html')
        
        try:
            user = User(
                username=username,
                email=email,
                full_name=full_name,
                role=role
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            flash(f'User {username} created successfully!', 'success')
            return redirect(url_for('admin.manage_users'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating user: {str(e)}', 'danger')
    
    return render_template('admin_create_user.html')


@admin_bp.route('/user/<int:user_id>/toggle_status', methods=['POST'])
@login_required
@role_required('admin')
def toggle_user_status(user_id):
    """Activate/deactivate user"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        return jsonify({'success': False, 'message': 'Cannot deactivate your own account'}), 400
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        
        status = 'activated' if user.is_active else 'deactivated'
        return jsonify({
            'success': True,
            'message': f'User {status} successfully',
            'is_active': user.is_active
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_user(user_id):
    """Delete user"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        return jsonify({'success': False, 'message': 'Cannot delete your own account'}), 400
    
    try:
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'User deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/exams')
@login_required
@role_required('admin')
def manage_exams():
    """View and manage all exams"""
    exams = Exam.query.order_by(Exam.created_at.desc()).all()
    return render_template('admin_exams.html', exams=exams)


@admin_bp.route('/exam/<int:exam_id>/toggle_status', methods=['POST'])
@login_required
@role_required('admin')
def toggle_exam_status(exam_id):
    """Activate/deactivate exam"""
    exam = Exam.query.get_or_404(exam_id)
    
    try:
        exam.is_active = not exam.is_active
        db.session.commit()
        
        status = 'activated' if exam.is_active else 'deactivated'
        return jsonify({
            'success': True,
            'message': f'Exam {status} successfully',
            'is_active': exam.is_active
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/reports')
@login_required
@role_required('admin')
def system_reports():
    """Generate system-wide reports"""
    # Performance by exam
    exam_stats = db.session.query(
        Exam.title,
        func.count(Result.id).label('attempts'),
        func.avg(Result.percentage).label('avg_score')
    ).join(Result).filter(Result.status == 'completed').group_by(Exam.id).all()
    
    # Top performing students
    top_students = db.session.query(
        User.full_name,
        User.username,
        func.avg(Result.percentage).label('avg_score'),
        func.count(Result.id).label('exams_taken')
    ).join(Result).filter(
        Result.status == 'completed',
        User.role == 'student'
    ).group_by(User.id).order_by(func.avg(Result.percentage).desc()).limit(10).all()
    
    # Proctoring alerts summary
    alert_summary = db.session.query(
        ProctorLog.alert_type,
        func.count(ProctorLog.id).label('count')
    ).group_by(ProctorLog.alert_type).all()
    
    return render_template('admin_reports.html',
                          exam_stats=exam_stats,
                          top_students=top_students,
                          alert_summary=alert_summary)