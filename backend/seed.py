from app import create_app, db
from app.models import User, Patient, Appointment
from datetime import datetime, timedelta
import random

def seed_database():
    print("Starting database seeding...")
    
    app = create_app()
    
    with app.app_context():
        try:
            print("Creating tables...")
            db.drop_all()
            db.create_all()
            
            print("Creating admin user...")
            # Create admin user
            admin = User(
                email='admin@hospital.com',
                name='System Administrator',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create clinician user
            print("Creating clinician user...")
            clinician = User(
                email='dr.smith@hospital.com',
                name='Dr. Sarah Smith', 
                role='clinician'
            )
            clinician.set_password('demo123')
            db.session.add(clinician)
            
            # Create sample patients
            print("Creating sample patients...")
            patients_data = [
                {'name': 'John Smith', 'mrn': 'MRN1001', 'gender': 'male'},
                {'name': 'Jane Johnson', 'mrn': 'MRN1002', 'gender': 'female'},
                {'name': 'Robert Brown', 'mrn': 'MRN1003', 'gender': 'male'}
            ]
            
            for i, patient_data in enumerate(patients_data):
                patient = Patient(
                    mrn=patient_data['mrn'],
                    name=patient_data['name'],
                    date_of_birth=datetime.now() - timedelta(days=10000),
                    gender=patient_data['gender'],
                    phone=f'555-010{i+1}',
                    email=f'patient{i+1}@example.com'
                )
                db.session.add(patient)
            
            print("Committing to database...")
            db.session.commit()
            
            print("✅ Database seeded successfully!")
            print("👤 Admin login: admin@hospital.com / admin123")
            print("👨‍⚕️ Clinician login: dr.smith@hospital.com / demo123")
            
        except Exception as e:
            print(f"❌ Error during seeding: {str(e)}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    seed_database()