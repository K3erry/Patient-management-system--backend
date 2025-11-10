from flask import Blueprint, request, jsonify
from app.models import db, Appointment, Patient
from app.auth import token_required, role_required
from datetime import datetime

bp = Blueprint('appointments', __name__, url_prefix='/api/appointments')

@bp.route('', methods=['GET'])
@token_required
def get_appointments(current_user):
    try:
        appointments = Appointment.query.order_by(
            Appointment.appointment_date.asc()
        ).all()
        
        return jsonify({
            'appointments': [a.to_dict() for a in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('', methods=['POST'])
@token_required
@role_required(['admin', 'clinician', 'receptionist'])
def create_appointment(current_user):
    try:
        data = request.get_json()
        
        # Verify patient exists
        patient = Patient.query.get(data['patient_id'])
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Convert datetime string
        appointment_date = datetime.fromisoformat(data['appointment_date'].replace('Z', '+00:00'))
        
        appointment = Appointment(
            patient_id=data['patient_id'],
            doctor_name=data['doctor_name'],
            appointment_date=appointment_date,
            duration=data.get('duration', 30),
            type=data.get('type', 'consultation'),
            notes=data.get('notes', '')
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment scheduled successfully',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:appointment_id>', methods=['PUT'])
@token_required
@role_required(['admin', 'clinician', 'receptionist'])
def update_appointment(current_user, appointment_id):
    try:
        appointment = Appointment.query.get_or_404(appointment_id)
        data = request.get_json()
        
        if 'status' in data:
            appointment.status = data['status']
        if 'notes' in data:
            appointment.notes = data['notes']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment updated successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500