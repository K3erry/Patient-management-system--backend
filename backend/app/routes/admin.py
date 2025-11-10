from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, Patient, Appointment
from app import db
from datetime import datetime, timedelta

bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# Admin authentication endpoint
@bp.route('/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # Hardcoded admin credentials
    admin_users = {
        'Nivlek': {'password': 'KEVOwan4816.', 'name': 'Main System Administrator', 'role': 'admin'},
        'superadmin': {'password': 'super123', 'name': 'Super Admin', 'role': 'superadmin'}
    }
    
    if username in admin_users and admin_users[username]['password'] == password:
        # Create admin token payload
        from flask_jwt_extended import create_access_token
        
        admin_data = {
            'id': 1,
            'username': username,
            'name': admin_users[username]['name'],
            'role': admin_users[username]['role'],
            'is_admin': True
        }
        
        # Generate JWT token for admin
        access_token = create_access_token(identity=admin_data)
        
        return jsonify({
            'message': 'Admin login successful',
            'access_token': access_token,
            'admin': admin_data
        }), 200
    else:
        return jsonify({'error': 'Invalid admin credentials'}), 401

# Admin stats endpoint
@bp.route('/stats', methods=['GET'])
@jwt_required()
def admin_stats():
    current_user = get_jwt_identity()
    
    # Check if user is admin
    if not current_user.get('is_admin'):
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        # Get statistics from your database
        total_users = User.query.count()
        total_patients = Patient.query.count()
        total_appointments = Appointment.query.count()
        
        # Today's appointments
        today = datetime.today().date()
        todays_appointments = Appointment.query.filter(
            Appointment.appointment_date >= today
        ).count()
        
        # Recent activity (last 7 days)
        week_ago = datetime.today() - timedelta(days=7)
        recent_users = User.query.filter(User.created_at >= week_ago).count()
        recent_appointments = Appointment.query.filter(
            Appointment.created_at >= week_ago
        ).count()
        
        stats = {
            'totalUsers': total_users,
            'totalPatients': total_patients,
            'totalDoctors': 0,  # Set to 0 since you don't have Doctor model
            'totalAppointments': total_appointments,
            'todaysAppointments': todays_appointments,
            'recentUsers': recent_users,
            'recentAppointments': recent_appointments,
            'systemUptime': '99.8%'
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Get all users (admin only) - FIXED VERSION
@bp.route('/users', methods=['GET'])
@jwt_required()
def admin_users():
    current_user = get_jwt_identity()
    
    if not current_user.get('is_admin'):
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        users = User.query.all()
        users_data = []
        
        for user in users:
            user_data = {
                'id': user.id,
                'name': getattr(user, 'name', 'Unknown'),
                'email': getattr(user, 'email', 'No email'),
                'role': getattr(user, 'role', 'user'),
            }
            
            # Safely handle created_at
            if hasattr(user, 'created_at') and user.created_at:
                user_data['created_at'] = user.created_at.isoformat()
            else:
                user_data['created_at'] = None
                
            # Safely handle last_login (might not exist)
            if hasattr(user, 'last_login') and user.last_login:
                user_data['last_login'] = user.last_login.isoformat()
            else:
                user_data['last_login'] = None
                
            users_data.append(user_data)
        
        return jsonify({'users': users_data}), 200
        
    except Exception as e:
        print(f"Error in admin_users: {str(e)}")  # Log the error
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# Get all patients (admin only) - FIXED VERSION
@bp.route('/patients', methods=['GET'])
@jwt_required()
def admin_patients():
    current_user = get_jwt_identity()
    
    if not current_user.get('is_admin'):
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        patients = Patient.query.all()
        patients_data = []
        
        for patient in patients:
            patient_data = {
                'id': patient.id,
                'name': getattr(patient, 'name', 'Unknown'),
                'email': getattr(patient, 'email', 'No email'),
                'phone': getattr(patient, 'phone', 'No phone'),
            }
            
            # Safely handle optional fields
            optional_fields = ['date_of_birth', 'address', 'emergency_contact', 'medical_history', 'created_at']
            for field in optional_fields:
                if hasattr(patient, field) and getattr(patient, field):
                    patient_data[field] = getattr(patient, field)
                    if field in ['date_of_birth', 'created_at'] and hasattr(patient_data[field], 'isoformat'):
                        patient_data[field] = patient_data[field].isoformat()
                else:
                    patient_data[field] = None
                    
            patients_data.append(patient_data)
        
        return jsonify({'patients': patients_data}), 200
        
    except Exception as e:
        print(f"Error in admin_patients: {str(e)}")  # Log the error
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# Get all appointments (admin only) - FIXED VERSION
@bp.route('/appointments', methods=['GET'])
@jwt_required()
def admin_appointments():
    current_user = get_jwt_identity()
    
    if not current_user.get('is_admin'):
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        appointments = Appointment.query.all()
        appointments_data = []
        
        for appointment in appointments:
            appointment_data = {
                'id': appointment.id,
                'status': getattr(appointment, 'status', 'scheduled'),
                'type': getattr(appointment, 'type', 'consultation'),
            }
            
            # Safely handle patient relationship
            if hasattr(appointment, 'patient') and appointment.patient:
                appointment_data['patient_name'] = appointment.patient.name
            else:
                appointment_data['patient_name'] = 'Unknown Patient'
            
            # Safely handle doctor_name (direct field)
            appointment_data['doctor_name'] = getattr(appointment, 'doctor_name', 'Unknown Doctor')
            
            # Safely handle optional fields
            optional_fields = ['appointment_date', 'appointment_time', 'notes', 'created_at']
            for field in optional_fields:
                if hasattr(appointment, field) and getattr(appointment, field):
                    value = getattr(appointment, field)
                    if field in ['appointment_date', 'created_at'] and hasattr(value, 'isoformat'):
                        appointment_data[field] = value.isoformat()
                    else:
                        appointment_data[field] = value
                else:
                    appointment_data[field] = None
                    
            appointments_data.append(appointment_data)
        
        return jsonify({'appointments': appointments_data}), 200
        
    except Exception as e:
        print(f"Error in admin_appointments: {str(e)}")  # Log the error
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# Delete user (admin only)
@bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def admin_delete_user(user_id):
    current_user = get_jwt_identity()
    
    if not current_user.get('is_admin'):
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500