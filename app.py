"""
Gig Works Platform - Main Application
Enterprise-Grade On-Demand Gig Marketplace
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
from functools import wraps
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
# Use SQLite for testing (change to MySQL in production)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gigworks.db'
# For MySQL, use: f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 16777216))

# Ensure upload directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'profiles'), exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'documents'), exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'jobs'), exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'chat'), exist_ok=True)

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
socketio = SocketIO(app, cors_allowed_origins="*")

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============================================
# DATABASE MODELS
# ============================================

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15), unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    user_type = db.Column(db.Enum('worker', 'client'), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    profile_photo = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    worker_profile = db.relationship('WorkerProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    client_profile = db.relationship('ClientProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def get_id(self):
        return str(self.user_id)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class WorkerProfile(db.Model):
    __tablename__ = 'worker_profiles'
    
    worker_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), unique=True)
    bio = db.Column(db.Text)
    skills = db.Column(db.JSON)
    experience_years = db.Column(db.Integer)
    education = db.Column(db.String(255))
    availability_calendar = db.Column(db.JSON)
    location = db.Column(db.String(255))
    latitude = db.Column(db.Numeric(10, 8))
    longitude = db.Column(db.Numeric(11, 8))
    hourly_rate = db.Column(db.Numeric(10, 2))
    total_jobs_completed = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Numeric(3, 2), default=0.00)
    documents = db.Column(db.JSON)
    bank_details = db.Column(db.JSON)
    portfolio = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ClientProfile(db.Model):
    __tablename__ = 'client_profiles'
    
    client_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), unique=True)
    company_name = db.Column(db.String(200))
    industry = db.Column(db.String(100))
    business_registration = db.Column(db.String(100))
    company_logo = db.Column(db.String(255))
    address = db.Column(db.Text)
    total_jobs_posted = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Numeric(3, 2), default=0.00)
    verification_status = db.Column(db.Enum('pending', 'verified', 'rejected'), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    jobs = db.relationship('Job', backref='client', cascade='all, delete-orphan')

class Job(db.Model):
    __tablename__ = 'jobs'
    
    job_id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client_profiles.client_id'))
    job_title = db.Column(db.String(200), nullable=False)
    job_category = db.Column(db.String(100))
    description = db.Column(db.Text)
    required_skills = db.Column(db.JSON)
    location_text = db.Column(db.String(255))
    location_lat = db.Column(db.Numeric(10, 8))
    location_lng = db.Column(db.Numeric(11, 8))
    workers_needed = db.Column(db.Integer, default=1)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    payment_amount = db.Column(db.Numeric(10, 2))
    payment_type = db.Column(db.Enum('hourly', 'daily', 'total'))
    status = db.Column(db.Enum('open', 'in_progress', 'completed', 'cancelled'), default='open')
    special_requirements = db.Column(db.Text)
    photos = db.Column(db.JSON)
    is_draft = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('JobApplication', backref='job', cascade='all, delete-orphan')

class JobApplication(db.Model):
    __tablename__ = 'job_applications'
    
    application_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'))
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.worker_id'))
    cover_message = db.Column(db.Text)
    application_status = db.Column(db.Enum('pending', 'accepted', 'rejected', 'completed'), default='pending')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Work completion tracking
    completed_by_worker = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    confirmed_by_client = db.Column(db.Boolean, default=False)
    confirmed_at = db.Column(db.DateTime)
    payment_confirmed = db.Column(db.Boolean, default=False)
    payment_confirmed_at = db.Column(db.DateTime)
    
    # Relationships
    worker = db.relationship('WorkerProfile', backref='applications')

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    
    message_id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'))
    message_text = db.Column(db.Text)
    attachment_url = db.Column(db.String(255))
    attachment_type = db.Column(db.String(50))
    is_read = db.Column(db.Boolean, default=False)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_messages')

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    notification_type = db.Column(db.String(50))
    title = db.Column(db.String(200))
    message = db.Column(db.Text)
    related_id = db.Column(db.Integer)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='notifications')

class AdminUser(db.Model):
    __tablename__ = 'admin_users'
    
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Review(db.Model):
    __tablename__ = 'reviews'
    
    review_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'))
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    reviewee_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    rating = db.Column(db.Integer)  # Overall rating 1-5
    review_text = db.Column(db.Text)
    punctuality_rating = db.Column(db.Integer)  # 1-5
    quality_rating = db.Column(db.Integer)  # 1-5
    communication_rating = db.Column(db.Integer)  # 1-5
    professionalism_rating = db.Column(db.Integer)  # 1-5
    is_moderated = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    reviewer = db.relationship('User', foreign_keys=[reviewer_id], backref='reviews_given')
    reviewee = db.relationship('User', foreign_keys=[reviewee_id], backref='reviews_received')
    job = db.relationship('Job', backref='reviews')


# ============================================
# LOGIN MANAGER
# ============================================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ============================================
# DECORATORS
# ============================================

def worker_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.user_type != 'worker':
            flash('Access denied. Worker account required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def client_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.user_type != 'client':
            flash('Access denied. Client account required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================
# ROUTES - PUBLIC PAGES
# ============================================

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/about')
def about():
    """About Us page"""
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact Us page"""
    if request.method == 'POST':
        # Handle contact form submission
        # TODO: Save to database and send email
        flash('Thank you for contacting us! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/privacy')
def privacy():
    """Privacy Policy page"""
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    """Terms of Service page"""
    return render_template('terms.html')

@app.route('/help')
def help_center():
    """Help Center / FAQ page"""
    return render_template('help.html')

# ============================================
# ROUTES - AUTHENTICATION
# ============================================

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        # Validation
        if not all([full_name, email, password]):
            flash('All required fields must be filled.', 'error')
            return redirect(url_for('signup'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('signup'))
        
        # Create user without user_type (will be set in onboarding)
        user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            user_type='worker'  # Temporary, will be updated in onboarding
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Log the user in and redirect to type selection
        login_user(user)
        flash('Welcome! Please complete your profile setup.', 'success')
        return redirect(url_for('select_user_type'))
    
    return render_template('signup.html')

@app.route('/onboarding/select-type', methods=['GET', 'POST'])
@login_required
def select_user_type():
    """User type selection page"""
    if request.method == 'POST':
        user_type = request.form.get('user_type')
        
        if user_type not in ['worker', 'client']:
            flash('Please select a valid user type.', 'error')
            return redirect(url_for('select_user_type'))
        
        # Update user type
        current_user.user_type = user_type
        db.session.commit()
        
        # Store in session for profile creation
        session['onboarding_user_type'] = user_type
        
        return redirect(url_for('create_profile'))
    
    return render_template('onboarding/select_type.html')

@app.route('/onboarding/create-profile', methods=['GET', 'POST'])
@login_required
def create_profile():
    """Profile creation page"""
    user_type = session.get('onboarding_user_type') or current_user.user_type
    
    if request.method == 'POST':
        # Handle profile photo upload
        profile_photo = None
        if 'profile_photo' in request.files:
            file = request.files['profile_photo']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"{current_user.user_id}_{file.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'profiles', filename)
                file.save(filepath)
                profile_photo = f"uploads/profiles/{filename}"
                current_user.profile_photo = profile_photo
        
        # Get common fields
        age = request.form.get('age')
        location = request.form.get('location')
        bio = request.form.get('bio')
        
        if user_type == 'worker':
            # Check if profile exists
            worker_profile = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
            if not worker_profile:
                worker_profile = WorkerProfile(user_id=current_user.user_id)
                db.session.add(worker_profile)
            
            # Update worker profile
            worker_profile.bio = bio
            worker_profile.location = location
            worker_profile.experience_years = request.form.get('experience_years') or 0
            worker_profile.education = request.form.get('education')
            worker_profile.hourly_rate = request.form.get('hourly_rate') or 0
            
            # Handle skills (comma-separated)
            skills_str = request.form.get('skills', '')
            if skills_str:
                skills_list = [s.strip() for s in skills_str.split(',') if s.strip()]
                worker_profile.skills = skills_list
        
        else:  # client
            # Check if profile exists
            client_profile = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
            if not client_profile:
                client_profile = ClientProfile(user_id=current_user.user_id)
                db.session.add(client_profile)
            
            # Update client profile
            client_profile.company_name = request.form.get('company_name')
            client_profile.industry = request.form.get('industry')
            client_profile.business_registration = request.form.get('business_registration')
            client_profile.address = request.form.get('address')
        
        db.session.commit()
        
        # Clear onboarding session
        session.pop('onboarding_user_type', None)
        
        flash('Profile created successfully! Welcome to Gig Works!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('onboarding/create_profile.html', user_type=user_type)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated.', 'error')
                return redirect(url_for('login'))
            
            login_user(user, remember=remember)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('index'))

# ============================================
# ROUTES - ADMIN
# ============================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Hardcoded admin credentials as requested
        if username == 'admin' and password == 'admin123':
            session['admin_logged_in'] = True
            session['admin_username'] = username
            flash('Admin login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login as admin to access this page.', 'error')
        return redirect(url_for('admin_login'))
    
    # Get statistics
    total_users = User.query.count()
    total_jobs = Job.query.count()
    active_jobs = Job.query.filter_by(status='open').count()
    total_applications = JobApplication.query.count()
    
    # Calculate total revenue from completed jobs
    completed_applications = JobApplication.query.filter_by(
        application_status='completed',
        payment_confirmed=True
    ).all()
    
    total_revenue = 0
    for app in completed_applications:
        if app.job and app.job.payment_amount:
            total_revenue += float(app.job.payment_amount)
    
    # Get recent data
    recent_jobs = Job.query.order_by(Job.created_at.desc()).limit(10).all()
    recent_applications = JobApplication.query.order_by(JobApplication.applied_at.desc()).limit(10).all()
    
    # Get all users for the table
    all_users = User.query.order_by(User.created_at.desc()).all()
    
    # Get unique chat conversations (grouped by user pairs)
    from sqlalchemy import func, or_, and_
    
    # Get all messages and group them by conversation pairs
    messages = db.session.query(
        ChatMessage.sender_id,
        ChatMessage.receiver_id,
        func.count(ChatMessage.message_id).label('message_count'),
        func.max(ChatMessage.sent_at).label('last_message_time')
    ).group_by(
        ChatMessage.sender_id,
        ChatMessage.receiver_id
    ).all()
    
    # Create unique conversation pairs
    conversations_dict = {}
    for msg in messages:
        # Create a unique key for each conversation (sorted user IDs)
        user_pair = tuple(sorted([msg.sender_id, msg.receiver_id]))
        
        if user_pair not in conversations_dict:
            conversations_dict[user_pair] = {
                'user1_id': user_pair[0],
                'user2_id': user_pair[1],
                'message_count': msg.message_count,
                'last_message_time': msg.last_message_time
            }
        else:
            # Add to existing conversation count
            conversations_dict[user_pair]['message_count'] += msg.message_count
            # Update last message time if newer
            if msg.last_message_time > conversations_dict[user_pair]['last_message_time']:
                conversations_dict[user_pair]['last_message_time'] = msg.last_message_time
    
    # Convert to list and add user names
    chat_conversations = []
    for user_pair, conv_data in conversations_dict.items():
        user1 = User.query.get(conv_data['user1_id'])
        user2 = User.query.get(conv_data['user2_id'])
        
        if user1 and user2:
            # Determine which is client and which is worker
            if user1.user_type == 'client':
                client_name = user1.full_name
                worker_name = user2.full_name
            else:
                client_name = user2.full_name
                worker_name = user1.full_name
            
            chat_conversations.append({
                'user1_id': conv_data['user1_id'],
                'user2_id': conv_data['user2_id'],
                'client_name': client_name,
                'worker_name': worker_name,
                'message_count': conv_data['message_count'],
                'last_message_time': conv_data['last_message_time']
            })
    
    # Sort by last message time
    chat_conversations.sort(key=lambda x: x['last_message_time'], reverse=True)
    
    # Limit to 10 most recent conversations
    chat_conversations = chat_conversations[:10]
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_jobs=total_jobs,
                         active_jobs=active_jobs,
                         total_applications=total_applications,
                         total_revenue=total_revenue,
                         recent_jobs=recent_jobs,
                         recent_applications=recent_applications,
                         chat_conversations=chat_conversations,
                         all_users=all_users)


@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    flash('Admin logged out successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/admin/chat/<int:user1_id>/<int:user2_id>')
def admin_view_chat(user1_id, user2_id):
    """View chat history between two users"""
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login as admin to access this page.', 'error')
        return redirect(url_for('admin_login'))
    
    user1 = User.query.get_or_404(user1_id)
    user2 = User.query.get_or_404(user2_id)
    
    # Determine which is client and which is worker
    if user1.user_type == 'client':
        client_name = user1.full_name
        worker_name = user2.full_name
    else:
        client_name = user2.full_name
        worker_name = user1.full_name
    
    # Get all messages between these two users
    from sqlalchemy import or_, and_
    messages = ChatMessage.query.filter(
        or_(
            and_(ChatMessage.sender_id == user1_id, ChatMessage.receiver_id == user2_id),
            and_(ChatMessage.sender_id == user2_id, ChatMessage.receiver_id == user1_id)
        )
    ).order_by(ChatMessage.sent_at.asc()).all()
    
    return render_template('admin/chat_history.html',
                         client_name=client_name,
                         worker_name=worker_name,
                         messages=messages)

@app.route('/admin/user/<int:user_id>/suspend', methods=['POST'])
def admin_suspend_user(user_id):
    """Suspend a user account"""
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login as admin to access this page.', 'error')
        return redirect(url_for('admin_login'))
    
    user = User.query.get_or_404(user_id)
    user.is_active = False
    db.session.commit()
    
    flash(f'User {user.full_name} has been suspended.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/<int:user_id>/activate', methods=['POST'])
def admin_activate_user(user_id):
    """Activate a suspended user account"""
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login as admin to access this page.', 'error')
        return redirect(url_for('admin_login'))
    
    user = User.query.get_or_404(user_id)
    user.is_active = True
    db.session.commit()
    
    flash(f'User {user.full_name} has been activated.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
def admin_delete_user(user_id):
    """Delete a user account"""
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login as admin to access this page.', 'error')
        return redirect(url_for('admin_login'))
    
    user = User.query.get_or_404(user_id)
    user_name = user.full_name
    
    # Delete associated profile based on user type
    if user.user_type == 'worker':
        worker_profile = WorkerProfile.query.filter_by(user_id=user_id).first()
        if worker_profile:
            db.session.delete(worker_profile)
    elif user.user_type == 'client':
        client_profile = ClientProfile.query.filter_by(user_id=user_id).first()
        if client_profile:
            # Delete associated jobs and applications
            jobs = Job.query.filter_by(client_id=client_profile.client_id).all()
            for job in jobs:
                db.session.delete(job)
            db.session.delete(client_profile)
    
    # Delete user
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User {user_name} has been deleted permanently.', 'success')
    return redirect(url_for('admin_dashboard'))


# ============================================
# ROUTES - DASHBOARD
# ============================================

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - redirects based on user type"""
    if current_user.user_type == 'worker':
        return redirect(url_for('worker_dashboard'))
    else:
        return redirect(url_for('client_dashboard'))

@app.route('/worker/dashboard')
@worker_required
def worker_dashboard():
    """Worker dashboard"""
    worker = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Get worker's applications
    applications = JobApplication.query.filter_by(worker_id=worker.worker_id)\
        .order_by(JobApplication.applied_at.desc()).limit(10).all()
    
    # Get unread notifications
    notifications = Notification.query.filter_by(user_id=current_user.user_id, is_read=False)\
        .order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('worker/dashboard.html', 
                         worker=worker, 
                         applications=applications,
                         notifications=notifications)

@app.route('/client/dashboard')
@client_required
def client_dashboard():
    """Client dashboard"""
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Get client's jobs
    jobs = Job.query.filter_by(client_id=client.client_id)\
        .order_by(Job.created_at.desc()).limit(10).all()
    
    # Get unread notifications
    notifications = Notification.query.filter_by(user_id=current_user.user_id, is_read=False)\
        .order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('client/dashboard.html', 
                         client=client, 
                         jobs=jobs,
                         notifications=notifications)

# ============================================
# ROUTES - JOBS
# ============================================

@app.route('/jobs')
def browse_jobs():
    """Browse all jobs"""
    jobs = Job.query.filter_by(status='open', is_draft=False)\
        .order_by(Job.created_at.desc()).all()
    return render_template('jobs/browse.html', jobs=jobs)

@app.route('/jobs/<int:job_id>')
def job_detail(job_id):
    """Job detail page"""
    job = Job.query.get_or_404(job_id)
    return render_template('jobs/detail.html', job=job)

@app.route('/client/post-job', methods=['GET', 'POST'])
@client_required
def post_job():
    """Post a new job"""
    if request.method == 'POST':
        client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
        
        # Get form data
        job_title = request.form.get('job_title')
        job_category = request.form.get('job_category')
        description = request.form.get('description')
        required_skills = request.form.get('required_skills', '')
        location_text = request.form.get('location_text')
        job_date = request.form.get('job_date')  # Changed from start_date
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        workers_needed = request.form.get('workers_needed', 1)
        payment_amount = request.form.get('payment_amount')
        special_requirements = request.form.get('special_requirements')
        action = request.form.get('action', 'publish')
        
        # Validation (removed payment_type)
        if not all([job_title, job_category, description, location_text, job_date, payment_amount]):
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('post_job'))
        
        # Process skills (convert comma-separated string to JSON array)
        skills_list = [skill.strip() for skill in required_skills.split(',') if skill.strip()] if required_skills else []
        
        # Create job - using start_date field for job_date (backward compatible)
        job = Job(
            client_id=client.client_id,
            job_title=job_title,
            job_category=job_category,
            description=description,
            required_skills=skills_list,
            location_text=location_text,
            start_date=datetime.strptime(job_date, '%Y-%m-%d').date() if job_date else None,  # Store in start_date
            end_date=None,  # Not used anymore
            start_time=datetime.strptime(start_time, '%H:%M').time() if start_time else None,
            end_time=datetime.strptime(end_time, '%H:%M').time() if end_time else None,
            workers_needed=int(workers_needed),
            payment_amount=float(payment_amount),
            payment_type='total',  # Default value since field removed from form
            special_requirements=special_requirements,
            is_draft=(action == 'draft'),
            status='open'
        )
        
        db.session.add(job)
        
        # Update client's job count
        client.total_jobs_posted += 1
        
        db.session.commit()
        
        if action == 'draft':
            flash('Job saved as draft successfully!', 'success')
        else:
            flash('Job posted successfully! Workers can now apply.', 'success')
        
        return redirect(url_for('client_dashboard'))
    
    return render_template('client/post_job.html')

@app.route('/worker/jobs')
@worker_required
def worker_browse_jobs():
    """Browse jobs as a worker"""
    # Get all open jobs
    jobs = Job.query.filter_by(status='open', is_draft=False)\
        .order_by(Job.created_at.desc()).all()
    return render_template('worker/browse_jobs.html', jobs=jobs)

@app.route('/worker/jobs/<int:job_id>')
@worker_required
def worker_job_detail(job_id):
    """View job details as a worker"""
    job = Job.query.get_or_404(job_id)
    worker = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Check if already applied
    application = JobApplication.query.filter_by(
        job_id=job_id,
        worker_id=worker.worker_id
    ).first()
    
    return render_template('worker/job_detail.html', 
                         job=job, 
                         already_applied=application is not None,
                         application=application)

@app.route('/worker/jobs/<int:job_id>/apply', methods=['POST'])
@worker_required
def worker_apply_job(job_id):
    """Apply to a job"""
    job = Job.query.get_or_404(job_id)
    worker = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Check if already applied
    existing = JobApplication.query.filter_by(
        job_id=job_id,
        worker_id=worker.worker_id
    ).first()
    
    if existing:
        flash('You have already applied to this job.', 'warning')
        return redirect(url_for('worker_job_detail', job_id=job_id))
    
    # Create application
    cover_message = request.form.get('cover_message', '')
    application = JobApplication(
        job_id=job_id,
        worker_id=worker.worker_id,
        cover_message=cover_message,
        application_status='pending'
    )
    
    db.session.add(application)
    db.session.commit()
    
    # Create notification for client
    notification = Notification(
        user_id=job.client.user_id,
        notification_type='new_application',
        title='New Job Application',
        message=f'{current_user.full_name} applied to your job: {job.job_title}',
        related_id=application.application_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash('Application submitted successfully! Waiting for client approval.', 'success')
    return redirect(url_for('worker_job_detail', job_id=job_id))

@app.route('/client/jobs/<int:job_id>/applications')
@client_required
def client_view_applications(job_id):
    """View applications for a job"""
    job = Job.query.get_or_404(job_id)
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this job belongs to the current client
    if job.client_id != client.client_id:
        flash('Access denied.', 'error')
        return redirect(url_for('client_dashboard'))
    
    # Get all applications for this job
    applications = JobApplication.query.filter_by(job_id=job_id)\
        .order_by(JobApplication.applied_at.desc()).all()
    
    return render_template('client/applications.html', job=job, applications=applications)

@app.route('/client/applications/<int:app_id>/accept', methods=['POST'])
@client_required
def client_accept_application(app_id):
    """Accept a worker's application"""
    application = JobApplication.query.get_or_404(app_id)
    job = application.job
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this job belongs to the current client
    if job.client_id != client.client_id:
        flash('Access denied.', 'error')
        return redirect(url_for('client_dashboard'))
    
    # Update application status
    application.application_status = 'accepted'
    db.session.commit()
    
    # Create notification for worker
    notification = Notification(
        user_id=application.worker.user_id,
        notification_type='application_accepted',
        title='Application Accepted!',
        message=f'Your application for "{job.job_title}" has been accepted!',
        related_id=application.application_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash(f'Accepted {application.worker.user.full_name}\'s application!', 'success')
    return redirect(url_for('client_view_applications', job_id=job.job_id))

@app.route('/client/applications/<int:app_id>/reject', methods=['POST'])
@client_required
def client_reject_application(app_id):
    """Reject a worker's application"""
    application = JobApplication.query.get_or_404(app_id)
    job = application.job
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this job belongs to the current client
    if job.client_id != client.client_id:
        flash('Access denied.', 'error')
        return redirect(url_for('client_dashboard'))
    
    # Update application status
    application.application_status = 'rejected'
    db.session.commit()
    
    # Create notification for worker
    notification = Notification(
        user_id=application.worker.user_id,
        notification_type='application_rejected',
        title='Application Status Update',
        message=f'Thank you for your interest in "{job.job_title}". We have decided to move forward with other candidates.',
        related_id=application.application_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash('Application rejected.', 'success')
    return redirect(url_for('client_view_applications', job_id=job.job_id))

@app.route('/profile')
@login_required
def view_profile():
    """View own profile"""
    if current_user.user_type == 'worker':
        profile = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
    else:
        profile = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    return render_template('profile/view.html', profile=profile)

@app.route('/profile/edit')
@login_required
def edit_profile():
    """Edit profile - redirect to onboarding profile creation for now"""
    # Reuse the create_profile template and logic
    session['onboarding_user_type'] = current_user.user_type
    return redirect(url_for('create_profile'))

@app.route('/client/worker/<int:worker_id>/profile')
@client_required
def view_worker_profile(worker_id):
    """View worker profile (for clients to review before approving)"""
    worker = WorkerProfile.query.get_or_404(worker_id)
    return render_template('client/worker_profile.html', worker=worker)


# ============================================
# ROUTES - WORK COMPLETION
# ============================================

@app.route('/worker/application/<int:app_id>/complete', methods=['POST'])
@worker_required
def worker_complete_work(app_id):
    """Worker marks work as completed"""
    application = JobApplication.query.get_or_404(app_id)
    worker = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this application belongs to current worker
    if application.worker_id != worker.worker_id:
        flash('Access denied.', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Check if already completed
    if application.completed_by_worker:
        flash('You have already marked this work as completed.', 'warning')
        return redirect(url_for('worker_dashboard'))
    
    # Mark as completed
    application.completed_by_worker = True
    application.completed_at = datetime.utcnow()
    db.session.commit()
    
    # Notify client
    notification = Notification(
        user_id=application.job.client.user_id,
        notification_type='work_completed',
        title='Work Completed',
        message=f'{current_user.full_name} has marked the work for "{application.job.job_title}" as completed.',
        related_id=application.application_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash('Work marked as completed! Waiting for client confirmation.', 'success')
    return redirect(url_for('worker_dashboard'))

@app.route('/client/application/<int:app_id>/confirm', methods=['POST'])
@client_required
def client_confirm_work(app_id):
    """Client confirms work completion"""
    application = JobApplication.query.get_or_404(app_id)
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this job belongs to current client
    if application.job.client_id != client.client_id:
        flash('Access denied.', 'error')
        return redirect(url_for('client_dashboard'))
    
    # Check if worker marked as complete
    if not application.completed_by_worker:
        flash('Worker has not marked this work as completed yet.', 'warning')
        return redirect(url_for('client_view_applications', job_id=application.job_id))
    
    # Confirm completion
    application.confirmed_by_client = True
    application.confirmed_at = datetime.utcnow()
    application.application_status = 'completed'
    db.session.commit()
    
    # Update worker's job count
    application.worker.total_jobs_completed += 1
    db.session.commit()
    
    # Notify worker
    notification = Notification(
        user_id=application.worker.user_id,
        notification_type='work_confirmed',
        title='Work Confirmed',
        message=f'Your work for "{application.job.job_title}" has been confirmed by the client. Please confirm payment receipt.',
        related_id=application.application_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash('Work completion confirmed! Please rate the worker.', 'success')
    return redirect(url_for('rate_worker', app_id=application.application_id))


@app.route('/worker/application/<int:app_id>/confirm-payment', methods=['POST'])
@worker_required
def worker_confirm_payment(app_id):
    """Worker confirms payment received"""
    application = JobApplication.query.get_or_404(app_id)
    worker = WorkerProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this application belongs to current worker
    if application.worker_id != worker.worker_id:
        flash('Access denied.', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Check if client confirmed work
    if not application.confirmed_by_client:
        flash('Client has not confirmed work completion yet.', 'warning')
        return redirect(url_for('worker_dashboard'))
    
    # Confirm payment
    application.payment_confirmed = True
    application.payment_confirmed_at = datetime.utcnow()
    db.session.commit()
    
    # Notify client
    notification = Notification(
        user_id=application.job.client.user_id,
        notification_type='payment_confirmed',
        title='Payment Confirmed',
        message=f'{current_user.full_name} has confirmed payment receipt for "{application.job.job_title}".',
        related_id=application.application_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash('Payment confirmed! This job is now complete.', 'success')
    return redirect(url_for('worker_dashboard'))

# ============================================
# ROUTES - CHAT WITH MEDIA
# ============================================

@app.route('/chat/<int:user_id>')
@login_required
def chat(user_id):
    """Chat with another user"""
    other_user = User.query.get_or_404(user_id)
    
    # Get chat history
    messages = ChatMessage.query.filter(
        ((ChatMessage.sender_id == current_user.user_id) & (ChatMessage.receiver_id == user_id)) |
        ((ChatMessage.sender_id == user_id) & (ChatMessage.receiver_id == current_user.user_id))
    ).order_by(ChatMessage.sent_at.asc()).all()
    
    return render_template('chat/chat.html', other_user=other_user, messages=messages)

@app.route('/chat/upload', methods=['POST'])
@login_required
def chat_upload_media():
    """Upload media (image/video) for chat"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    receiver_id = request.form.get('receiver_id')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not receiver_id:
        return jsonify({'error': 'No receiver specified'}), 400
    
    # Validate file type
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi', 'webm'}
    file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    
    if file_ext not in allowed_extensions:
        return jsonify({'error': 'Invalid file type'}), 400
    
    # Determine media type
    image_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    video_extensions = {'mp4', 'mov', 'avi', 'webm'}
    
    if file_ext in image_extensions:
        attachment_type = 'image'
    elif file_ext in video_extensions:
        attachment_type = 'video'
    else:
        attachment_type = 'file'
    
    # Save file
    filename = secure_filename(f"{current_user.user_id}_{datetime.utcnow().timestamp()}_{file.filename}")
    upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'chat')
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)
    
    # Create chat message
    message = ChatMessage(
        sender_id=current_user.user_id,
        receiver_id=receiver_id,
        attachment_url=f"uploads/chat/{filename}",
        attachment_type=attachment_type
    )
    db.session.add(message)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message_id': message.message_id,
        'attachment_url': f"/static/uploads/chat/{filename}",
        'attachment_type': attachment_type
    })

@app.route('/chat/voice', methods=['POST'])
@login_required
def chat_upload_voice():
    """Upload voice recording for chat"""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio provided'}), 400
    
    audio = request.files['audio']
    receiver_id = request.form.get('receiver_id')
    
    if not receiver_id:
        return jsonify({'error': 'No receiver specified'}), 400
    
    # Save audio file
    filename = secure_filename(f"voice_{current_user.user_id}_{datetime.utcnow().timestamp()}.webm")
    upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'chat')
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    audio.save(filepath)
    
    # Create chat message
    message = ChatMessage(
        sender_id=current_user.user_id,
        receiver_id=receiver_id,
        attachment_url=f"uploads/chat/{filename}",
        attachment_type='audio'
    )
    db.session.add(message)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message_id': message.message_id,
        'attachment_url': f"/static/uploads/chat/{filename}",
        'attachment_type': 'audio'
    })

@app.route('/chat/send', methods=['POST'])
@login_required
def chat_send_message():
    """Send text message"""
    data = request.get_json()
    receiver_id = data.get('receiver_id')
    message_text = data.get('message')
    
    if not receiver_id or not message_text:
        return jsonify({'error': 'Missing required fields'}), 400
    
    message = ChatMessage(
        sender_id=current_user.user_id,
        receiver_id=receiver_id,
        message_text=message_text
    )
    db.session.add(message)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message_id': message.message_id,
        'sent_at': message.sent_at.strftime('%I:%M %p')
    })

# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('errors/500.html'), 500

# ============================================
# ROUTES - RATINGS
# ============================================

@app.route('/client/rate-worker/<int:app_id>', methods=['GET'])
@client_required
def rate_worker(app_id):
    """Rating page for client to rate worker"""
    application = JobApplication.query.get_or_404(app_id)
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this job belongs to current client
    if application.job.client_id != client.client_id:
        flash('Access denied.', 'error')
        return redirect(url_for('client_dashboard'))
    
    # Check if work was confirmed
    if not application.confirmed_by_client:
        flash('Please confirm work completion first.', 'warning')
        return redirect(url_for('client_dashboard'))
    
    # Check if already rated
    existing_review = Review.query.filter_by(
        job_id=application.job_id,
        reviewer_id=current_user.user_id,
        reviewee_id=application.worker.user_id
    ).first()
    
    if existing_review:
        flash('You have already rated this worker.', 'info')
        return redirect(url_for('client_dashboard'))
    
    return render_template('client/rate_worker.html', 
                         application=application,
                         worker=application.worker,
                         job=application.job)

@app.route('/client/submit-rating/<int:app_id>', methods=['POST'])
@client_required
def submit_rating(app_id):
    """Submit worker rating"""
    application = JobApplication.query.get_or_404(app_id)
    client = ClientProfile.query.filter_by(user_id=current_user.user_id).first()
    
    # Verify this job belongs to current client
    if application.job.client_id != client.client_id:
        flash('Access denied.', 'error')
        return redirect(url_for('client_dashboard'))
    
    # Check if work was confirmed
    if not application.confirmed_by_client:
        flash('Please confirm work completion first.', 'warning')
        return redirect(url_for('client_dashboard'))
    
    # Get rating data
    rating = request.form.get('rating', type=int)
    review_text = request.form.get('review_text', '').strip()
    punctuality_rating = request.form.get('punctuality_rating', type=int)
    quality_rating = request.form.get('quality_rating', type=int)
    communication_rating = request.form.get('communication_rating', type=int)
    professionalism_rating = request.form.get('professionalism_rating', type=int)
    
    # Validation
    if not rating or rating < 1 or rating > 5:
        flash('Please provide a valid rating (1-5 stars).', 'error')
        return redirect(url_for('rate_worker', app_id=app_id))
    
    # Create review
    review = Review(
        job_id=application.job_id,
        reviewer_id=current_user.user_id,
        reviewee_id=application.worker.user_id,
        rating=rating,
        review_text=review_text,
        punctuality_rating=punctuality_rating,
        quality_rating=quality_rating,
        communication_rating=communication_rating,
        professionalism_rating=professionalism_rating
    )
    db.session.add(review)
    db.session.commit()
    
    # Update worker's average rating
    worker_reviews = Review.query.filter_by(reviewee_id=application.worker.user_id).all()
    if worker_reviews:
        avg_rating = sum(r.rating for r in worker_reviews) / len(worker_reviews)
        application.worker.average_rating = round(avg_rating, 2)
        db.session.commit()
    
    # Notify worker about the review
    notification = Notification(
        user_id=application.worker.user_id,
        notification_type='new_review',
        title='New Review Received',
        message=f'You received a {rating}-star review for "{application.job.job_title}".',
        related_id=review.review_id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash('Thank you for rating the worker! Your review has been submitted.', 'success')
    return redirect(url_for('client_dashboard'))

# ============================================
# TEMPLATE FILTERS
# ============================================

@app.template_filter('datetime')
def format_datetime(value, format='%B %d, %Y at %I:%M %p'):
    if value is None:
        return ""
    return value.strftime(format)

@app.template_filter('timeago')
def timeago(value):
    if value is None:
        return ""
    
    now = datetime.utcnow()
    diff = now - value
    
    if diff.days > 365:
        return f"{diff.days // 365} year{'s' if diff.days // 365 > 1 else ''} ago"
    elif diff.days > 30:
        return f"{diff.days // 30} month{'s' if diff.days // 30 > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        return f"{diff.seconds // 3600} hour{'s' if diff.seconds // 3600 > 1 else ''} ago"
    elif diff.seconds > 60:
        return f"{diff.seconds // 60} minute{'s' if diff.seconds // 60 > 1 else ''} ago"
    else:
        return "Just now"

# ============================================
# MAIN
# ============================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("Starting server on http://0.0.0.0:5000")
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
