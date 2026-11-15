import os
from datetime import datetime, date, timedelta
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.donor import Donor
from app.models.admin import Admin
from app.models.blood_request import BloodRequest
from app.models.donor_response import DonorResponse
from app.models.donation import Donation
from app.models.notification import Notification
from app.models.activity_log import ActivityLog
from config import Config

def seed_database():
    """Seeds the database with administrative account and fictional demo records."""
    app = create_app()

    with app.app_context():
        print("🌱 Seeding CrimsonFlow database...")
        # Create all tables if not existing
        db.create_all()

        # 1. Create or update Admin User
        admin_email = Config.ADMIN_EMAIL
        admin_user = User.query.filter_by(email=admin_email).first()
        if not admin_user:
            admin_user = User(
                full_name=Config.ADMIN_NAME,
                email=admin_email,
                phone="+1 (555) 019-2831",
                role='admin',
                city='Boston',
                is_active=True
            )
            admin_user.set_password(Config.ADMIN_PASSWORD)
            db.session.add(admin_user)
            db.session.flush()

            admin_profile = Admin(
                user_id=admin_user.id,
                admin_level='Super Admin'
            )
            db.session.add(admin_profile)
            print(f"✅ Admin account created: {admin_email}")
        else:
            print(f"ℹ️ Admin account already exists: {admin_email}")

        # 2. Seed Requesters
        requester_data = [
            {
                'name': 'Rachel Green',
                'email': 'requester@example.com',
                'phone': '+1 (555) 234-5678',
                'city': 'Boston',
                'password': 'password123'
            },
            {
                'name': 'Daniel Miller',
                'email': 'daniel.miller@example.com',
                'phone': '+1 (555) 345-6789',
                'city': 'New York',
                'password': 'password123'
            },
            {
                'name': 'Sophia Patel',
                'email': 'sophia.patel@example.com',
                'phone': '+1 (555) 456-7890',
                'city': 'Chicago',
                'password': 'password123'
            },
            {
                'name': 'Alexander Hayes',
                'email': 'alex.hayes@example.com',
                'phone': '+1 (555) 567-8901',
                'city': 'Los Angeles',
                'password': 'password123'
            }
        ]

        requester_objects = {}
        for req_info in requester_data:
            existing = User.query.filter_by(email=req_info['email']).first()
            if not existing:
                u = User(
                    full_name=req_info['name'],
                    email=req_info['email'],
                    phone=req_info['phone'],
                    role='requester',
                    city=req_info['city'],
                    is_active=True
                )
                u.set_password(req_info['password'])
                db.session.add(u)
                db.session.flush()
                requester_objects[req_info['email']] = u
            else:
                requester_objects[req_info['email']] = existing

        # 3. Seed Donors across all 8 blood groups
        donors_data = [
            {
                'name': 'Marcus Vance',
                'email': 'donor@example.com',  # default demo donor
                'phone': '+1 (555) 111-2233',
                'city': 'Boston',
                'area': 'Beacon Hill',
                'blood_group': 'A+',
                'age': 28,
                'gender': 'Male',
                'availability': True,
                'consent': True,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'Elena Rostova',
                'email': 'elena.rostova@example.com',
                'phone': '+1 (555) 222-3344',
                'city': 'Boston',
                'area': 'Back Bay',
                'blood_group': 'A-',
                'age': 32,
                'gender': 'Female',
                'availability': True,
                'consent': True,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'Carlos Mendez',
                'email': 'carlos.mendez@example.com',
                'phone': '+1 (555) 333-4455',
                'city': 'Boston',
                'area': 'Fenway',
                'blood_group': 'B+',
                'age': 26,
                'gender': 'Male',
                'availability': True,
                'consent': True,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'Priya Sharma',
                'email': 'priya.sharma@example.com',
                'phone': '+1 (555) 444-5566',
                'city': 'New York',
                'area': 'Brooklyn Heights',
                'blood_group': 'B-',
                'age': 29,
                'gender': 'Female',
                'availability': True,
                'consent': True,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'David Kim',
                'email': 'david.kim@example.com',
                'phone': '+1 (555) 555-6677',
                'city': 'Los Angeles',
                'area': 'Downtown',
                'blood_group': 'AB+',
                'age': 35,
                'gender': 'Male',
                'availability': True,
                'consent': True,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'Sarah Jenkins',
                'email': 'sarah.jenkins@example.com',
                'phone': '+1 (555) 666-7788',
                'city': 'Chicago',
                'area': 'Lincoln Park',
                'blood_group': 'AB-',
                'age': 24,
                'gender': 'Female',
                'availability': True,
                'consent': True,
                'status': 'Pending',  # Demo pending donor for admin verification
                'password': 'password123'
            },
            {
                'name': 'Jonathan Doe',
                'email': 'jonathan.doe@example.com',
                'phone': '+1 (555) 777-8899',
                'city': 'Chicago',
                'area': 'Loop',
                'blood_group': 'O+',
                'age': 30,
                'gender': 'Male',
                'availability': True,
                'consent': True,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'Maria Gonzalez',
                'email': 'maria.gonzalez@example.com',
                'phone': '+1 (555) 888-9900',
                'city': 'New York',
                'area': 'Manhattan',
                'blood_group': 'O-',
                'age': 27,
                'gender': 'Female',
                'availability': True,
                'consent': True,
                'status': 'Verified',  # Universal donor
                'password': 'password123'
            },
            {
                'name': 'Emily Watson',
                'email': 'emily.watson@example.com',
                'phone': '+1 (555) 999-0011',
                'city': 'Boston',
                'area': 'Cambridge',
                'blood_group': 'O+',
                'age': 22,
                'gender': 'Female',
                'availability': False,  # Demo unavailable status
                'consent': False,
                'status': 'Verified',
                'password': 'password123'
            },
            {
                'name': 'Michael Chang',
                'email': 'michael.chang@example.com',
                'phone': '+1 (555) 000-1122',
                'city': 'New York',
                'area': 'Queens',
                'blood_group': 'B+',
                'age': 34,
                'gender': 'Male',
                'availability': True,
                'consent': True,
                'status': 'Rejected',  # Demo rejected status
                'password': 'password123'
            }
        ]

        donor_objects = {}
        for d_info in donors_data:
            existing_user = User.query.filter_by(email=d_info['email']).first()
            if not existing_user:
                u = User(
                    full_name=d_info['name'],
                    email=d_info['email'],
                    phone=d_info['phone'],
                    role='donor',
                    city=d_info['city'],
                    is_active=True
                )
                u.set_password(d_info['password'])
                db.session.add(u)
                db.session.flush()

                d = Donor(
                    user_id=u.id,
                    age=d_info['age'],
                    blood_group=d_info['blood_group'],
                    gender=d_info['gender'],
                    area=d_info['area'],
                    availability_status=d_info['availability'],
                    contact_consent=d_info['consent'],
                    verification_status=d_info['status'],
                    verified_at=datetime.utcnow() if d_info['status'] == 'Verified' else None
                )
                db.session.add(d)
                db.session.flush()
                donor_objects[d_info['email']] = d
            else:
                donor_objects[d_info['email']] = existing_user.donor_profile

        # 4. Seed Blood Requests
        req_rachel = requester_objects.get('requester@example.com')
        req_daniel = requester_objects.get('daniel.miller@example.com')
        req_sophia = requester_objects.get('sophia.patel@example.com')
        req_alex = requester_objects.get('alex.hayes@example.com')

        requests_data = [
            {
                'requester': req_rachel,
                'patient_name': 'Emma Vance',
                'blood_group': 'B+',
                'units': 2,
                'hospital': 'Massachusetts General Hospital',
                'location': '55 Fruit St, Boston, MA',
                'contact': '+1 (555) 234-5678',
                'date': date.today() + timedelta(days=1),
                'emergency': 'Critical',
                'notes': 'Accident trauma patient in ICU ward 4. Urgent blood needed.',
                'status': 'In Progress'
            },
            {
                'requester': req_daniel,
                'patient_name': 'Robert Taylor',
                'blood_group': 'O-',
                'units': 3,
                'hospital': 'Mount Sinai Hospital',
                'location': '1468 Madison Ave, New York, NY',
                'contact': '+1 (555) 345-6789',
                'date': date.today() + timedelta(days=2),
                'emergency': 'Critical',
                'notes': 'Scheduled cardiovascular surgery requiring O- universal donor reserves.',
                'status': 'Pending'
            },
            {
                'requester': req_rachel,
                'patient_name': 'Chloe Bennett',
                'blood_group': 'A+',
                'units': 1,
                'hospital': 'Boston Medical Center',
                'location': '1 Boston Medical Center Pl, Boston, MA',
                'contact': '+1 (555) 234-5678',
                'date': date.today() + timedelta(days=3),
                'emergency': 'High',
                'notes': 'Oncology patient needing packed red blood cells.',
                'status': 'Accepted'
            },
            {
                'requester': req_alex,
                'patient_name': 'Liam Nelson',
                'blood_group': 'AB+',
                'units': 2,
                'hospital': 'Cedars-Sinai Medical Center',
                'location': '8700 Beverly Blvd, Los Angeles, CA',
                'contact': '+1 (555) 567-8901',
                'date': date.today() - timedelta(days=5),
                'emergency': 'Medium',
                'notes': 'Orthopedic surgical operation blood reserve.',
                'status': 'Completed'
            },
            {
                'requester': req_sophia,
                'patient_name': 'Grace Kelly',
                'blood_group': 'O+',
                'units': 1,
                'hospital': 'Northwestern Memorial Hospital',
                'location': '251 E Huron St, Chicago, IL',
                'contact': '+1 (555) 456-7890',
                'date': date.today() + timedelta(days=4),
                'emergency': 'Low',
                'notes': 'Severe anemia treatment plan.',
                'status': 'Pending'
            },
            {
                'requester': req_rachel,
                'patient_name': 'Oliver Stone',
                'blood_group': 'A-',
                'units': 2,
                'hospital': 'Brigham and Women Hospital',
                'location': '75 Francis St, Boston, MA',
                'contact': '+1 (555) 234-5678',
                'date': date.today() - timedelta(days=12),
                'emergency': 'High',
                'notes': 'Post-accident stabilization.',
                'status': 'Completed'
            }
        ]

        created_requests = []
        for r_info in requests_data:
            if not r_info['requester']:
                continue
            existing_req = BloodRequest.query.filter_by(
                requester_id=r_info['requester'].id,
                patient_name=r_info['patient_name']
            ).first()
            if not existing_req:
                br = BloodRequest(
                    requester_id=r_info['requester'].id,
                    patient_name=r_info['patient_name'],
                    blood_group=r_info['blood_group'],
                    units_required=r_info['units'],
                    hospital_name=r_info['hospital'],
                    hospital_location=r_info['location'],
                    contact_number=r_info['contact'],
                    required_date=r_info['date'],
                    emergency_level=r_info['emergency'],
                    additional_information=r_info['notes'],
                    status=r_info['status']
                )
                db.session.add(br)
                db.session.flush()
                created_requests.append(br)
            else:
                created_requests.append(existing_req)

        # 5. Seed Donor Responses
        donor_carlos = donor_objects.get('carlos.mendez@example.com')
        donor_marcus = donor_objects.get('donor@example.com')
        donor_elena = donor_objects.get('elena.rostova@example.com')
        donor_david = donor_objects.get('david.kim@example.com')
        donor_maria = donor_objects.get('maria.gonzalez@example.com')

        if created_requests and len(created_requests) >= 4:
            req_emma = created_requests[0]  # B+
            req_robert = created_requests[1]  # O-
            req_chloe = created_requests[2]  # A+
            req_liam = created_requests[3]  # AB+ completed
            req_oliver = created_requests[5] if len(created_requests) > 5 else None

            # Carlos responded to Emma's request
            if donor_carlos and not DonorResponse.query.filter_by(request_id=req_emma.id, donor_id=donor_carlos.id).first():
                resp1 = DonorResponse(
                    request_id=req_emma.id,
                    donor_id=donor_carlos.id,
                    response_status='Accepted',
                    response_message="I am nearby in Fenway and can donate blood at MGH today."
                )
                db.session.add(resp1)

            # Marcus responded to Chloe's request
            if donor_marcus and not DonorResponse.query.filter_by(request_id=req_chloe.id, donor_id=donor_marcus.id).first():
                resp2 = DonorResponse(
                    request_id=req_chloe.id,
                    donor_id=donor_marcus.id,
                    response_status='Accepted',
                    response_message="Available tomorrow morning. Happy to help Chloe."
                )
                db.session.add(resp2)

            # Maria responded to Robert's request
            if donor_maria and not DonorResponse.query.filter_by(request_id=req_robert.id, donor_id=donor_maria.id).first():
                resp3 = DonorResponse(
                    request_id=req_robert.id,
                    donor_id=donor_maria.id,
                    response_status='Accepted',
                    response_message="O- Universal donor ready at Mount Sinai."
                )
                db.session.add(resp3)

            # David responded to Liam's request (which was completed)
            if donor_david and not DonorResponse.query.filter_by(request_id=req_liam.id, donor_id=donor_david.id).first():
                resp4 = DonorResponse(
                    request_id=req_liam.id,
                    donor_id=donor_david.id,
                    response_status='Accepted',
                    response_message="Donating at Cedars-Sinai on schedule."
                )
                db.session.add(resp4)

            # 6. Seed Completed Donations
            if donor_david and not Donation.query.filter_by(request_id=req_liam.id, donor_id=donor_david.id).first():
                don1 = Donation(
                    request_id=req_liam.id,
                    donor_id=donor_david.id,
                    units_donated=2,
                    donation_date=date.today() - timedelta(days=5),
                    hospital_name='Cedars-Sinai Medical Center',
                    status='Completed',
                    verified_by=admin_user.id
                )
                db.session.add(don1)

            if req_oliver and donor_elena and not Donation.query.filter_by(request_id=req_oliver.id, donor_id=donor_elena.id).first():
                don2 = Donation(
                    request_id=req_oliver.id,
                    donor_id=donor_elena.id,
                    units_donated=2,
                    donation_date=date.today() - timedelta(days=12),
                    hospital_name='Brigham and Women Hospital',
                    status='Completed',
                    verified_by=admin_user.id
                )
                db.session.add(don2)

        # 7. Seed Notifications
        demo_notifications = [
            {
                'user_id': donor_marcus.user_id if donor_marcus else None,
                'title': 'Urgent Blood Match (A+)',
                'message': 'Patient Chloe Bennett at Boston Medical Center needs 1 unit of A+ blood. Emergency Level: High.',
                'type': 'request_match'
            },
            {
                'user_id': req_rachel.id if req_rachel else None,
                'title': 'Donor Accepted Your Request',
                'message': 'Carlos Mendez accepted your blood request for Emma Vance at Massachusetts General Hospital.',
                'type': 'response_update'
            },
            {
                'user_id': donor_elena.user_id if donor_elena else None,
                'title': 'Donation Verified: Thank You!',
                'message': 'Your 2 units blood donation at Brigham and Women Hospital has been verified. You saved a life!',
                'type': 'status_change'
            }
        ]

        for n_info in demo_notifications:
            if n_info['user_id']:
                existing_n = Notification.query.filter_by(
                    user_id=n_info['user_id'],
                    title=n_info['title']
                ).first()
                if not existing_n:
                    n = Notification(
                        user_id=n_info['user_id'],
                        title=n_info['title'],
                        message=n_info['message'],
                        notification_type=n_info['type'],
                        is_read=False
                    )
                    db.session.add(n)

        # 8. Seed Activity Logs
        demo_logs = [
            (admin_user.id, "SYSTEM_SEED", "Database seeded with demonstration accounts, donors, and requests."),
            (admin_user.id, "DONOR_VERIFIED", "Admin verified donor Marcus Vance (A+)."),
            (admin_user.id, "DONATION_VERIFIED", "Admin confirmed 2 units blood donation for Liam Nelson at Cedars-Sinai."),
            (req_rachel.id if req_rachel else None, "REQUEST_CREATED", "Rachel Green submitted blood request for Emma Vance (B+)."),
        ]

        for uid, action, desc in demo_logs:
            if uid:
                log = ActivityLog(user_id=uid, action=action, description=desc)
                db.session.add(log)

        db.session.commit()
        print("🎉 Database seeding completed successfully!")
        print("\n🔑 Demo Login Credentials:")
        print("  1. Admin:     admin@example.com      / system123")
        print("  2. Donor:     donor@example.com      / password123")
        print("  3. Requester: requester@example.com  / password123")

if __name__ == '__main__':
    seed_database()
