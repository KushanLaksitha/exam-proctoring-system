from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from models.models import db, ProctorLog, Result
from datetime import datetime
import os
import base64
from PIL import Image
import io

proctor_bp = Blueprint('proctor', __name__, url_prefix='/proctor')


@proctor_bp.route('/log_alert', methods=['POST'])
@login_required
def log_alert():
    """Log proctoring alert"""
    data = request.get_json()
    
    result_id = data.get('result_id')
    exam_id = data.get('exam_id')
    alert_type = data.get('alert_type')
    description = data.get('description', '')
    severity = data.get('severity', 'medium')
    
    try:
        # Verify result belongs to user
        result = Result.query.get(result_id)
        if not result or result.user_id != current_user.id:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Create proctor log
        log = ProctorLog(
            user_id=current_user.id,
            exam_id=exam_id,
            result_id=result_id,
            alert_type=alert_type,
            description=description,
            severity=severity
        )
        
        db.session.add(log)
        
        # Update result alert count
        result.proctor_alerts += 1
        
        # Update tab switches if applicable
        if alert_type == 'tab_switch':
            result.tab_switches += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Alert logged',
            'total_alerts': result.proctor_alerts
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@proctor_bp.route('/capture_snapshot', methods=['POST'])
@login_required
def capture_snapshot():
    """Capture and save webcam snapshot"""
    data = request.get_json()
    
    result_id = data.get('result_id')
    exam_id = data.get('exam_id')
    image_data = data.get('image')
    alert_type = data.get('alert_type', 'suspicious_activity')
    
    try:
        # Verify result belongs to user
        result = Result.query.get(result_id)
        if not result or result.user_id != current_user.id:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Decode base64 image
        if image_data and image_data.startswith('data:image'):
            # Remove data:image/png;base64, prefix
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        
        # Save image
        upload_folder = current_app.config['UPLOAD_FOLDER']
        proctor_folder = os.path.join(upload_folder, 'proctor_images')
        os.makedirs(proctor_folder, exist_ok=True)
        
        filename = f'proctor_{current_user.id}_{exam_id}_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.jpg'
        filepath = os.path.join(proctor_folder, filename)
        
        # Save image file
        image = Image.open(io.BytesIO(image_bytes))
        image.save(filepath, 'JPEG')
        
        # Create proctor log
        log = ProctorLog(
            user_id=current_user.id,
            exam_id=exam_id,
            result_id=result_id,
            alert_type=alert_type,
            image_path=filepath,
            description='Webcam snapshot captured',
            severity='medium'
        )
        
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Snapshot saved',
            'filename': filename
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@proctor_bp.route('/verify_webcam', methods=['POST'])
@login_required
def verify_webcam():
    """Verify webcam is working before starting exam"""
    data = request.get_json()
    image_data = data.get('image')
    
    try:
        if not image_data:
            return jsonify({'success': False, 'message': 'No image provided'}), 400
        
        # Simple verification - just check if we can decode the image
        if image_data.startswith('data:image'):
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Verify image has content
        if image.size[0] > 0 and image.size[1] > 0:
            return jsonify({
                'success': True,
                'message': 'Webcam verified successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid image captured'
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Webcam verification failed: {str(e)}'
        }), 500


@proctor_bp.route('/exam/<int:exam_id>/logs')
@login_required
def view_logs(exam_id):
    """View proctoring logs for an exam (instructor/admin only)"""
    if current_user.role not in ['instructor', 'admin']:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    # Get all logs for this exam
    logs = ProctorLog.query.filter_by(exam_id=exam_id).order_by(ProctorLog.timestamp.desc()).all()
    
    log_data = []
    for log in logs:
        log_data.append({
            'id': log.id,
            'student': log.student.full_name,
            'timestamp': log.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': log.alert_type,
            'description': log.description,
            'severity': log.severity,
            'image_path': log.image_path
        })
    
    return jsonify({'success': True, 'logs': log_data})