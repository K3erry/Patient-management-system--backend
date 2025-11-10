from flask import Blueprint, request, jsonify
from app.models import db, Patient, Appointment, Medication
from app.auth import token_required
from datetime import datetime, timedelta
from sqlalchemy import func

bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@bp.route('/patient-statistics', methods=['GET'])
@token_required
def get_patient_statistics(current_user):
    try:
        # Total patients
        total_patients = Patient.query.count()
        
        # Patients by gender
        gender_stats = db.session.query(
            Patient.gender, 
            func.count(Patient.id)
        ).group_by(Patient.gender).all()
        
        # New patients this month
        start_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        new_patients_this_month = Patient.query.filter(
            Patient.created_at >= start_of_month
        ).count()
        
        # Patients with appointments
        patients_with_appointments = db.session.query(
            func.count(func.distinct(Appointment.patient_id))
        ).scalar()
        
        return jsonify({
            'total_patients': total_patients,
            'gender_distribution': {gender: count for gender, count in gender_stats if gender},
            'new_patients_this_month': new_patients_this_month,
            'patients_with_appointments': patients_with_appointments
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/appointment-statistics', methods=['GET'])
@token_required
def get_appointment_statistics(current_user):
    try:
        # Appointments by status
        status_stats = db.session.query(
            Appointment.status, 
            func.count(Appointment.id)
        ).group_by(Appointment.status).all()
        
        # Appointments by type
        type_stats = db.session.query(
            Appointment.type, 
            func.count(Appointment.id)
        ).group_by(Appointment.type).all()
        
        # Monthly appointment trend (last 6 months)
        six_months_ago = datetime.now() - timedelta(days=180)
        monthly_trend = db.session.query(
            func.date_trunc('month', Appointment.appointment_date),
            func.count(Appointment.id)
        ).filter(
            Appointment.appointment_date >= six_months_ago
        ).group_by(
            func.date_trunc('month', Appointment.appointment_date)
        ).order_by(
            func.date_trunc('month', Appointment.appointment_date)
        ).all()
        
        return jsonify({
            'status_distribution': {status: count for status, count in status_stats},
            'type_distribution': {appt_type: count for appt_type, count in type_stats if appt_type},
            'monthly_trend': [
                {'month': month.strftime('%Y-%m'), 'count': count} 
                for month, count in monthly_trend
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/medication-statistics', methods=['GET'])
@token_required
def get_medication_statistics(current_user):
    try:
        # Total medications
        total_medications = Medication.query.count()
        
        # Medications by status
        status_stats = db.session.query(
            Medication.status, 
            func.count(Medication.id)
        ).group_by(Medication.status).all()
        
        # Most prescribed medications
        top_medications = db.session.query(
            Medication.name,
            func.count(Medication.id)
        ).group_by(Medication.name).order_by(
            func.count(Medication.id).desc()
        ).limit(10).all()
        
        return jsonify({
            'total_medications': total_medications,
            'status_distribution': {status: count for status, count in status_stats},
            'top_medications': [{'name': name, 'count': count} for name, count in top_medications]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/patient-list', methods=['GET'])
@token_required
def get_patient_list_report(current_user):
    try:
        patients = Patient.query.order_by(Patient.name).all()
        
        patient_data = []
        for patient in patients:
            # Get appointment count for each patient
            appointment_count = Appointment.query.filter_by(patient_id=patient.id).count()
            # Get medication count for each patient
            medication_count = Medication.query.filter_by(patient_id=patient.id).count()
            
            patient_data.append({
                'id': patient.id,
                'name': patient.name,
                'mrn': patient.mrn,
                'gender': patient.gender,
                'phone': patient.phone,
                'email': patient.email,
                'appointment_count': appointment_count,
                'medication_count': medication_count,
                'created_at': patient.created_at.isoformat() if patient.created_at else None
            })
        
        return jsonify({
            'patients': patient_data,
            'total_count': len(patient_data),
            'generated_at': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500