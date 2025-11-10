from flask import Blueprint, jsonify
from app.models import Patient, Appointment, Medication
from app.auth import token_required
from datetime import datetime, timedelta
from sqlalchemy import func

bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@bp.route('/stats', methods=['GET'])
@token_required
def get_dashboard_stats(current_user):
    try:
        # Total patients
        total_patients = Patient.query.count()
        
        # Today's appointments
        today = datetime.utcnow().date()
        todays_appointments = Appointment.query.filter(
            func.date(Appointment.appointment_date) == today,
            Appointment.status == 'scheduled'
        ).count()
        
        # Upcoming appointments (next 7 days)
        next_week = today + timedelta(days=7)
        upcoming_appointments = Appointment.query.filter(
            Appointment.appointment_date >= datetime.utcnow(),
            Appointment.appointment_date <= next_week,
            Appointment.status == 'scheduled'
        ).count()
        
        # Total medications
        total_medications = Medication.query.count()
        
        # Active medications
        active_medications = Medication.query.filter_by(status='active').count()
        
        # New patients this month
        start_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        new_patients_month = Patient.query.filter(
            Patient.created_at >= start_of_month
        ).count()

        return jsonify({
            'stats': {
                'total_patients': total_patients,
                'todays_appointments': todays_appointments,
                'upcoming_appointments': upcoming_appointments,
                'total_medications': total_medications,
                'active_medications': active_medications,
                'new_patients_month': new_patients_month
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/recent-appointments', methods=['GET'])
@token_required
def get_recent_appointments(current_user):
    try:
        appointments = Appointment.query.filter(
            Appointment.appointment_date >= datetime.utcnow(),
            Appointment.status == 'scheduled'
        ).order_by(Appointment.appointment_date.asc()).limit(5).all()
        
        return jsonify({
            'appointments': [a.to_dict() for a in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/recent-medications', methods=['GET'])
@token_required
def get_recent_medications(current_user):
    try:
        medications = Medication.query.filter(
            Medication.status == 'active'
        ).order_by(Medication.created_at.desc()).limit(5).all()
        
        return jsonify({
            'medications': [m.to_dict() for m in medications]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500