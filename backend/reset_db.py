from app import create_app, db
from app.models import User, Patient, Appointment, Medication
from datetime import datetime, timedelta
import random

def reset_database():
    print("🔄 Resetting database...")
    
    app = create_app()
    
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        
        print("✅ Database reset complete!")
        print("📦 Seeding data...")
        
        # Create admin user
        admin = User(
            email='admin@hospital.com',
            name='System Administrator',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Create clinician users
        clinicians = [
            User(email='dr.smith@hospital.com', name='Dr. Sarah Smith', role='clinician'),
            User(email='dr.johnson@hospital.com', name='Dr. Mike Johnson', role='clinician'),
            User(email='nurse.jones@hospital.com', name='Nurse Emily Jones', role='clinician')
        ]
        
        for clinician in clinicians:
            clinician.set_password('demo123')
            db.session.add(clinician)
        
        # Create sample patients
        first_names = ['John', 'Jane', 'Robert', 'Sarah', 'Michael', 'Emily', 'David', 'Lisa']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
        
        patients = []
        for i in range(15):
            patient = Patient(
                mrn=f'MRN{1000 + i}',
                name=f'{random.choice(first_names)} {random.choice(last_names)}',
                date_of_birth=datetime.now() - timedelta(days=random.randint(7300, 25550)),
                gender=random.choice(['male', 'female']),
                phone=f'555-01{random.randint(10, 99)}',
                email=f'patient{i}@example.com'
            )
            patients.append(patient)
            db.session.add(patient)
        
        # Create sample appointments
        for i in range(10):
            appointment = Appointment(
                patient_id=random.randint(1, 15),
                doctor_name=random.choice(['Dr. Sarah Smith', 'Dr. Mike Johnson']),
                appointment_date=datetime.now() + timedelta(days=random.randint(1, 30), hours=random.randint(9, 16)),
                duration=30,
                type=random.choice(['Checkup', 'Consultation', 'Follow-up'])
            )
            db.session.add(appointment)
        
        db.session.commit()
        print("✅ Database seeded successfully!")
        print("👤 Admin login: admin@hospital.com / admin123")
        print("👨‍⚕️ Clinician login: dr.smith@hospital.com / demo123")

if __name__ == '__main__':
    reset_database()