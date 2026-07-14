from flask import Blueprint, jsonify, request, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.models import db, User, Trek, Booking
import os
import time
from datetime import datetime, timedelta
# Tasks will be imported locally inside route handlers to avoid circular imports

jobs_bp = Blueprint('jobs', __name__)

# Ensure directories exist
def ensure_directories():
    static_folder = current_app.static_folder or os.path.join(current_app.root_path, 'static')
    reports_dir = os.path.join(static_folder, 'reports')
    exports_dir = os.path.join(static_folder, 'exports')
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(exports_dir, exist_ok=True)
    return static_folder, reports_dir, exports_dir


@jobs_bp.route('/jobs/export-bookings', methods=['POST'])
@jwt_required()
def trigger_export():
    from tasks import export_history_csv_task
    user_id = int(get_jwt_identity())
    _, _, exports_dir = ensure_directories()
    
    task_id = f"export_{int(time.time())}_{user_id}"
    
    # Dispatch Celery Task
    export_history_csv_task.apply_async(
        args=[user_id, task_id, exports_dir],
        task_id=task_id
    )
    
    return jsonify({
        "message": "CSV export batch job triggered via Celery.",
        "task_id": task_id
    }), 202


@jobs_bp.route('/jobs/task-status/<task_id>', methods=['GET'])
@jwt_required()
def get_task_status(task_id):
    from tasks import export_history_csv_task
    result = export_history_csv_task.AsyncResult(task_id)
    
    state = result.state
    download_url = None
    
    if state == 'SUCCESS':
        info = result.result
        if isinstance(info, dict):
            download_url = info.get("download_url")
    elif state == 'FAILURE':
        state = f"FAILED: {str(result.info)}"
        
    return jsonify({
        "status": state,
        "download_url": download_url
    }), 200


# Daily Reminders Route (triggers the Celery job)
@jobs_bp.route('/jobs/trigger-reminders', methods=['POST'])
@jwt_required()
def trigger_daily_reminders():
    from tasks import send_daily_reminders_task
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"message": "Admin access required"}), 403

    try:
        # Dispatch task and wait for completion to show logs in UI
        task = send_daily_reminders_task.delay()
        res = task.get(timeout=6)
        
        return jsonify({
            "message": res.get("message"),
            "reminders": res.get("reminders")
        }), 200
    except Exception as e:
        return jsonify({"message": f"Celery task execution failed: {str(e)}", "reminders": []}), 500


# Monthly Activity Report Route (triggers the Celery job)
@jobs_bp.route('/jobs/trigger-monthly-report', methods=['POST'])
@jwt_required()
def trigger_monthly_report():
    from tasks import generate_monthly_report_task
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"message": "Admin access required"}), 403

    _, reports_dir, _ = ensure_directories()
    
    try:
        # Dispatch task and wait for completion
        task = generate_monthly_report_task.delay(reports_dir)
        res = task.get(timeout=6)
        
        return jsonify({
            "message": "Monthly activity report generated successfully via Celery.",
            "report_url": res.get("report_url"),
            "filename": res.get("filename")
        }), 200
    except Exception as e:
        return jsonify({"message": f"Celery task execution failed: {str(e)}"}), 500
