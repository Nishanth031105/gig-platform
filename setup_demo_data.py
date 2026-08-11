"""
Demo Data Setup Script for Gig Works Platform
Creates sample users, jobs, and applications for testing
"""

from app import app, db, User, WorkerProfile, ClientProfile, Job, JobApplication, ChatMessage
from datetime import datetime, timedelta
import random

def setup_demo_data():
    """Create demo data for testing"""
    with app.app_context():
        print("[*] Setting up demo data for Gig Works Platform...")
        
        # Clear existing data (optional)
        print("[*] Creating database tables...")
        db.create_all()
        
        # Create Worker Users
        print("\n[*] Creating Worker Accounts...")
        workers_data = [
            {"name": "Rahul Sharma", "email": "rahul@example.com", "phone": "9876543210", "skills": ["Event Staff", "Promoter"], "rate": 500},
            {"name": "Priya Patel", "email": "priya@example.com", "phone": "9876543211", "skills": ["Data Entry", "Photography"], "rate": 600},
            {"name": "Amit Kumar", "email": "amit@example.com", "phone": "9876543212", "skills": ["Delivery", "Labor Work"], "rate": 400},
            {"name": "Sneha Reddy", "email": "sneha@example.com", "phone": "9876543213", "skills": ["Design", "Photography"], "rate": 800},
            {"name": "Vikram Singh", "email": "vikram@example.com", "phone": "9876543214", "skills": ["Event Staff", "Labor Work"], "rate": 450},
        ]
        
        workers = []
        for w_data in workers_data:
            user = User(
                full_name=w_data["name"],
                email=w_data["email"],
                phone=w_data["phone"],
                user_type="worker",
                is_verified=True,
                is_active=True
            )
            user.set_password("password123")
            db.session.add(user)
            db.session.flush()
            
            worker_profile = WorkerProfile(
                user_id=user.user_id,
                bio=f"Experienced professional in {', '.join(w_data['skills'])}",
                skills=w_data["skills"],
                experience_years=random.randint(1, 5),
                location="Mumbai, India",
                hourly_rate=w_data["rate"],
                total_jobs_completed=random.randint(5, 50),
                average_rating=round(random.uniform(4.0, 5.0), 2)
            )
            db.session.add(worker_profile)
            workers.append((user, worker_profile))
            print(f"[+] Created worker: {w_data['name']}")
        
        # Create Client Users
        print("\n[*] Creating Client Accounts...")
        clients_data = [
            {"name": "Tech Events Co.", "email": "techevents@example.com", "phone": "9876540001", "company": "Tech Events Co.", "industry": "Events"},
            {"name": "Digital Marketing Hub", "email": "marketing@example.com", "phone": "9876540002", "company": "Digital Marketing Hub", "industry": "Marketing"},
            {"name": "Quick Delivery Services", "email": "delivery@example.com", "phone": "9876540003", "company": "Quick Delivery Pvt Ltd", "industry": "Logistics"},
        ]
        
        clients = []
        for c_data in clients_data:
            user = User(
                full_name=c_data["name"],
                email=c_data["email"],
                phone=c_data["phone"],
                user_type="client",
                is_verified=True,
                is_active=True
            )
            user.set_password("password123")
            db.session.add(user)
            db.session.flush()
            
            client_profile = ClientProfile(
                user_id=user.user_id,
                company_name=c_data["company"],
                industry=c_data["industry"],
                total_jobs_posted=random.randint(3, 15),
                average_rating=round(random.uniform(4.0, 5.0), 2),
                verification_status="verified"
            )
            db.session.add(client_profile)
            clients.append((user, client_profile))
            print(f"[+] Created client: {c_data['name']}")
        
        db.session.commit()
        
        # Create Sample Jobs
        print("\n[*] Creating Sample Jobs...")
        jobs_data = [
            {
                "title": "Event Staff Needed for Tech Conference",
                "category": "Event Staff",
                "description": "We need 10 enthusiastic staff members for our upcoming tech conference. Responsibilities include registration desk management, guiding attendees, and general event support.",
                "skills": ["Event Staff", "Communication"],
                "location": "Bandra Kurla Complex, Mumbai",
                "workers": 10,
                "start_date": datetime.now() + timedelta(days=7),
                "end_date": datetime.now() + timedelta(days=9),
                "payment": 1500,
                "payment_type": "daily"
            },
            {
                "title": "Promotional Campaign Staff Required",
                "category": "Promoters",
                "description": "Looking for energetic promoters for our new product launch campaign. Will involve distributing flyers and engaging with potential customers.",
                "skills": ["Promoter", "Marketing"],
                "location": "Phoenix Mall, Mumbai",
                "workers": 5,
                "start_date": datetime.now() + timedelta(days=3),
                "end_date": datetime.now() + timedelta(days=5),
                "payment": 800,
                "payment_type": "daily"
            },
            {
                "title": "Data Entry Operators - Work from Home",
                "category": "Data Entry",
                "description": "Need skilled data entry operators for a 2-week project. Must have good typing speed and accuracy. All work can be done remotely.",
                "skills": ["Data Entry", "MS Excel"],
                "location": "Remote / Work from Home",
                "workers": 3,
                "start_date": datetime.now() + timedelta(days=2),
                "end_date": datetime.now() + timedelta(days=16),
                "payment": 300,
                "payment_type": "hourly"
            },
            {
                "title": "Delivery Personnel for Weekend Rush",
                "category": "Delivery",
                "description": "Urgent requirement for delivery personnel for weekend operations. Must have own vehicle (bike/scooter). Fuel reimbursement provided.",
                "skills": ["Delivery", "Driving License"],
                "location": "Andheri, Mumbai",
                "workers": 15,
                "start_date": datetime.now() + timedelta(days=5),
                "end_date": datetime.now() + timedelta(days=6),
                "payment": 1200,
                "payment_type": "daily"
            },
            {
                "title": "Photographers for Wedding Event",
                "category": "Photography",
                "description": "Looking for experienced photographers for a big fat Indian wedding. Must have professional equipment and portfolio.",
                "skills": ["Photography", "Videography"],
                "location": "Marriott Hotel, Juhu",
                "workers": 2,
                "start_date": datetime.now() + timedelta(days=20),
                "end_date": datetime.now() + timedelta(days=22),
                "payment": 5000,
                "payment_type": "daily"
            },
            {
                "title": "Graphic Designers for Social Media Campaign",
                "category": "Design",
                "description": "Need creative designers to create social media graphics for our month-long campaign. Portfolio required.",
                "skills": ["Design", "Adobe Photoshop", "Social Media"],
                "location": "Remote",
                "workers": 2,
                "start_date": datetime.now() + timedelta(days=1),
                "end_date": datetime.now() + timedelta(days=30),
                "payment": 25000,
                "payment_type": "total"
            },
        ]
        
        jobs = []
        for idx, job_data in enumerate(jobs_data):
            client = clients[idx % len(clients)][1]  # Distribute jobs among clients
            
            job = Job(
                client_id=client.client_id,
                job_title=job_data["title"],
                job_category=job_data["category"],
                description=job_data["description"],
                required_skills=job_data["skills"],
                location_text=job_data["location"],
                workers_needed=job_data["workers"],
                start_date=job_data["start_date"].date(),
                end_date=job_data["end_date"].date(),
                start_time=datetime.strptime("09:00", "%H:%M").time(),
                end_time=datetime.strptime("18:00", "%H:%M").time(),
                payment_amount=job_data["payment"],
                payment_type=job_data["payment_type"],
                status="open",
                is_draft=False
            )
            db.session.add(job)
            jobs.append(job)
            print(f"[+] Created job: {job_data['title']}")
        
        db.session.commit()
        
        # Create Some Applications
        print("\n[*] Creating Job Applications...")
        for job in jobs[:4]:  # Create applications for first 4 jobs
            num_applications = random.randint(2, 4)
            selected_workers = random.sample(workers, num_applications)
            
            for worker_user, worker_profile in selected_workers:
                application = JobApplication(
                    job_id=job.job_id,
                    worker_id=worker_profile.worker_id,
                    cover_message=f"I am interested in this position. I have {worker_profile.experience_years} years of experience.",
                    application_status=random.choice(["pending", "pending", "accepted"])
                )
                db.session.add(application)
            print(f"[+] Added applications to: {job.job_title[:50]}...")
        
        db.session.commit()
        
        print("\n" + "="*60)
        print("[SUCCESS] Demo data setup completed successfully!")
        print("="*60)
        print("\n[SUMMARY]")
        print(f"   * {len(workers)} Workers created")
        print(f"   * {len(clients)} Clients created")
        print(f"   * {len(jobs)} Jobs posted")
        print("\n[LOGIN CREDENTIALS] (all passwords: password123)")
        print("\n   Workers:")
        for user, _ in workers:
            print(f"   * {user.email}")
        print("\n   Clients:")
        for user, _ in clients:
            print(f"   * {user.email}")
        print("\n[SERVER] Access the platform at: http://127.0.0.1:5000")
        print("="*60 + "\n")

if __name__ == "__main__":
    setup_demo_data()

