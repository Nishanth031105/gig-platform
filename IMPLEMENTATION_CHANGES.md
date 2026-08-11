# Gig Works Platform - Major Feature Updates

## Overview
This document outlines all the major changes requested for the Gig Works Platform.

## Completed Changes ✅

### 1. Landing Page (index.html)
- ✅ Replaced "Find Work" and "Hire Workers" buttons with single "Get Started" button
- ✅ Button now routes to signup page

### 2. Footer (base.html)
- ✅ Updated copyright year to 2025

## Pending Changes 🚧

### 3. Admin Login System
**Location**: `app.py`, `templates/login.html`, new `templates/admin/`
- [ ] Add admin login link below "Already have an account? Login" on login page
- [ ] Create admin login route in app.py
- [ ] Admin credentials: username="admin", password="admin123"
- [ ] Create admin dashboard template showing:
  - All client activities
  - All worker activities
  - Job postings
  - Applications
  - Chat messages
  - Payment statuses

### 4. Onboarding Flow Redesign
**Location**: `app.py`, `templates/signup.html`, new `templates/onboarding/`
- [ ] Remove user type selection from signup form
- [ ] After initial signup, redirect to user type selection page
  - "Join as Client" button
  - "Join as Worker" button
- [ ] After selecting user type, redirect to profile creation page
  - Profile picture upload
  - Name (auto-filled from signup)
  - Age
  - Location
  - Bio
  - Skills (for workers)
  - Company name (for clients)
  - Other relevant fields

### 5. Dashboard Enhancements
**Location**: `templates/worker/dashboard.html`, `templates/client/dashboard.html`
- [ ] Add profile icon/avatar at top of dashboard
- [ ] Clicking profile icon shows dropdown with:
  - View Profile
  - Edit Profile
  - Account Settings
  - Logout

### 6. Job Posting Form Updates
**Location**: `templates/client/post_job.html`, `app.py`
- [ ] Update job categories dropdown to include:
  - Registration Work
  - Corporate
  - Event Support
  - Promotion Activities
  - Client Helping
  - Distribution Works
  - Others
- [ ] Remove "start_date" and "end_date" fields
- [ ] Add single "date" field
- [ ] Remove "payment_type" field
- [ ] Update database model (Job) accordingly

### 7. Worker Job Browsing
**Location**: New `templates/worker/browse_jobs.html`, `app.py`
- [ ] Show all posted jobs on worker dashboard
- [ ] Add "View Details" button for each job
- [ ] Job details page shows:
  - Full job information
  - Client information
  - "Accept" button at bottom
- [ ] After clicking Accept:
  - Create job application
  - Show "Waiting for client approval" status

### 8. Client Application Management
**Location**: `templates/client/applications.html`, `app.py`
- [ ] Show list of workers who applied to each job
- [ ] Add "View Profile" button for each applicant
- [ ] Worker profile modal/page shows:
  - Profile photo
  - Name
  - Age
  - Skills
  - Experience
  - Ratings
  - "Accept" or "Reject" buttons
- [ ] After accepting a worker:
  - Update application status to "accepted"
  - Show "Chat with Worker" button

### 9. Chat System Enhancements
**Location**: New `templates/chat.html`, `app.py`, `static/js/chat.js`
- [ ] Add image upload icon in chat box
- [ ] Add video upload icon in chat box  
- [ ] Add voice recording icon in chat box
- [ ] Implement image upload functionality
- [ ] Implement video upload functionality
- [ ] Implement voice recording functionality
- [ ] Store media files in `static/uploads/chat/`
- [ ] Display uploaded media in chat messages
- [ ] Add "Chat with Client" button for workers
- [ ] Add "Chat with Worker" button for clients

### 10. Work Completion System
**Location**: `templates/worker/job_detail.html`, `templates/client/job_detail.html`, `app.py`
- [ ] Add "Mark Work as Completed" button for workers
- [ ] Add "Confirm Work Completion" checkbox/button for clients
- [ ] Add "Payment Completed" checkbox/button for workers
- [ ] Workflow:
  1. Worker marks work as completed
  2. Client confirms completion
  3. Worker marks payment as received
- [ ] Update job application status throughout the workflow
- [ ] Update database models to track:
  - work_completed_by_worker (boolean)
  - work_confirmed_by_client (boolean)
  - payment_confirmed_by_worker (boolean)

## Database Schema Updates Needed

### Update Job Model
```python
# Remove:
- payment_type
# Add:
- job_date (Date) - single date instead of start/end
```

### Update JobApplication Model
```python
# Add:
- work_completed_by_worker (Boolean, default=False)
- work_completed_at (DateTime)
- work_confirmed_by_client (Boolean, default=False)
- work_confirmed_at (DateTime)
- payment_completed (Boolean, default=False)
- payment_completed_at (DateTime)
```

### Update ChatMessage Model
```python
# Already has:
- attachment_url
- attachment_type
# These should support: image, video, audio
```

## New Routes Required in app.py

```python
# Admin Routes
@app.route('/admin/login')
@app.route('/admin/dashboard')

# Onboarding Routes
@app.route('/onboarding/select-type')
@app.route('/onboarding/create-profile')

# Job Application Routes
@app.route('/worker/jobs')
@app.route('/worker/jobs/<int:job_id>')
@app.route('/worker/jobs/<int:job_id>/apply')
@app.route('/client/applications/<int:job_id>')
@app.route('/client/applications/<int:app_id>/accept')
@app.route('/client/applications/<int:app_id>/reject')

# Chat Routes
@app.route('/chat/<int:user_id>')
@app.route('/chat/upload', methods=['POST'])
@app.route('/chat/record-voice', methods=['POST'])

# Work Completion Routes
@app.route('/worker/complete-work/<int:app_id>')
@app.route('/client/confirm-work/<int:app_id>')
@app.route('/worker/confirm-payment/<int:app_id>')

# Profile Routes
@app.route('/profile')
@app.route('/profile/edit')
@app.route('/profile/<int:user_id>')  # View other user's profile
```

## Implementation Order (Recommended)

1. ✅ Landing page button change
2. ✅ Footer copyright update
3. Admin login system
4. Database schema updates
5. Onboarding flow redesign
6. Job posting form updates
7. Worker job browsing
8. Client application management
9. Profile viewing and editing
10. Chat system enhancements
11. Work completion system

## Testing Checklist

- [ ] Admin can login and view dashboard
- [ ] New users go through onboarding flow
- [ ] Job categories are correct
- [ ] Single date field works for jobs
- [ ] Workers can view and apply to jobs
- [ ] Clients can view and accept/reject applications
- [ ] Chat works with image/video/voice
- [ ] Work completion workflow functions correctly
- [ ] Payment tracking works
- [ ] Profile editing works

## Notes
- All media uploads should be validated for file type and size
- Voice recording should use HTML5 MediaRecorder API
- Consider adding loading states for all async operations
- Add proper error handling for file uploads
- Implement proper permissions (workers can't access client features and vice versa)
