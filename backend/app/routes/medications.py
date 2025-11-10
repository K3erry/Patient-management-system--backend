from flask import Blueprint, request, jsonify
from app.models import db, Medication, Patient
from app.auth import token_required, role_required
from datetime import datetime

bp = Blueprint('medications', __name__, url_prefix='/api/medications')

@bp.route('', methods=['GET'])
@token_required
def get_medications(current_user):
    try:
        patient_id = request.args.get('patient_id')
        
        query = Medication.query
        
        if patient_id:
            query = query.filter_by(patient_id=patient_id)
        
        medications = query.order_by(Medication.created_at.desc()).all()
        
        return jsonify({
            'medications': [med.to_dict() for med in medications]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('', methods=['POST'])
@token_required
@role_required(['admin', 'clinician'])
def create_medication(current_user):
    try:
        data = request.get_json()
        
        # Verify patient exists
        patient = Patient.query.get(data['patient_id'])
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Convert date strings
        start_date = None
        end_date = None
        
        if data.get('start_date'):
            start_date = datetime.fromisoformat(data['start_date'].replace('Z', '+00:00')).date()
        if data.get('end_date'):
            end_date = datetime.fromisoformat(data['end_date'].replace('Z', '+00:00')).date()
        
        medication = Medication(
            patient_id=data['patient_id'],
            name=data['name'],
            dosage=data.get('dosage'),
            frequency=data.get('frequency'),
            route=data.get('route'),
            start_date=start_date,
            end_date=end_date,
            prescribed_by=data.get('prescribed_by', current_user.name),
            instructions=data.get('instructions'),
            status=data.get('status', 'active')
        )
        
        db.session.add(medication)
        db.session.commit()
        
        return jsonify({
            'message': 'Medication added successfully',
            'medication': medication.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:medication_id>', methods=['PUT'])
@token_required
@role_required(['admin', 'clinician'])
def update_medication(current_user, medication_id):
    try:
        medication = Medication.query.get_or_404(medication_id)
        data = request.get_json()
        
        # Update fields
        updatable_fields = ['name', 'dosage', 'frequency', 'route', 'instructions', 'status']
        for field in updatable_fields:
            if field in data:
                setattr(medication, field, data[field])
        
        # Update dates if provided
        if 'start_date' in data:
            medication.start_date = datetime.fromisoformat(data['start_date'].replace('Z', '+00:00')).date() if data['start_date'] else None
        if 'end_date' in data:
            medication.end_date = datetime.fromisoformat(data['end_date'].replace('Z', '+00:00')).date() if data['end_date'] else None
        
        db.session.commit()
        
        return jsonify({
            'message': 'Medication updated successfully',
            'medication': medication.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:medication_id>', methods=['DELETE'])
@token_required
@role_required(['admin', 'clinician'])
def delete_medication(current_user, medication_id):
    try:
        medication = Medication.query.get_or_404(medication_id)
        
        db.session.delete(medication)
        db.session.commit()
        
        return jsonify({'message': 'Medication deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500