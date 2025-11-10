from flask import Blueprint, request, jsonify
from app.models import db, Patient
from app.auth import token_required, role_required
import uuid
from datetime import datetime

bp = Blueprint('patients', __name__, url_prefix='/api/patients')

@bp.route('', methods=['GET'])
@token_required
def get_patients(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '')
        
        query = Patient.query
        
        if search:
            query = query.filter(Patient.name.ilike(f'%{search}%'))
        
        patients = query.order_by(Patient.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'patients': [p.to_dict() for p in patients.items],
            'total': patients.total,
            'pages': patients.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:patient_id>', methods=['GET'])
@token_required
def get_patient(current_user, patient_id):
    try:
        patient = Patient.query.get_or_404(patient_id)
        return jsonify({'patient': patient.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('', methods=['POST'])
@token_required
@role_required(['admin', 'clinician', 'receptionist'])
def create_patient(current_user):
    try:
        data = request.get_json()
        
        # Generate MRN if not provided
        if not data.get('mrn'):
            data['mrn'] = f"MRN-{uuid.uuid4().hex[:8].upper()}"
        
        # Convert date string to date object
        if 'date_of_birth' in data:
            data['date_of_birth'] = datetime.fromisoformat(data['date_of_birth'].replace('Z', '+00:00')).date()
        
        patient = Patient(**data)
        db.session.add(patient)
        db.session.commit()
        
        return jsonify({
            'message': 'Patient created successfully',
            'patient': patient.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500