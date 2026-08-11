# 🧪 TESTING GUIDE - Gig Works Platform

## 🚀 Quick Start

### 1. Server Status
The application should already be running at:
- **Main Application**: http://127.0.0.1:5000
- **Admin Portal**: http://127.0.0.1:5000/admin/login

If not running, start with:
```bash
python app.py
```

---

## 📋 Pre-Testing Checklist

Before you begin testing, make sure:
- ✅ Server is running (check terminal for "wsgi starting up")
- ✅ Database is initialized (should auto-create on first run)
- ✅ No error messages in terminal
- ✅ Port 5000 is available

---

## 🎯 Test Scenarios

### Test 1: New Worker Signup & Profile Creation
**Time**: ~3 minutes

1. Open http://127.0.0.1:5000
2. Click **"Get Started"** button
3. Fill signup form:
   - Full Name: "John Worker"
   - Email: "john.worker@test.com"
   - Password: "password123"
4. Click **"Create Account"**
5. You should be redirected to **User Type Selection**
6. Click **"Join as a Worker"** card
7. Fill profile:
   - Upload a profile photo (optional but recommended)
   - Age: 25
   - Location: "Mumbai, Maharashtra"
   - Bio: "Experienced event worker..."
   - Skills: "Event Management, Customer Service, Team Coordination"
   - Experience: Select "3-5 years"
   - Education: "Bachelor's Degree"
   - Hourly Rate: 500
8. Click **"Complete Profile Setup"**
9. ✅ You should land on **Worker Dashboard**

**Expected Results**:
- Profile photo displayed if uploaded
- Welcome message with name
- Dashboard shows "Browse Jobs" option

---

### Test 2: New Client Signup & Profile Creation
**Time**: ~3 minutes

1. **Logout** from worker account (or open incognito window)
2. Go to http://127.0.0.1:5000
3. Click **"Get Started"**
4. Fill signup form:
   - Full Name: "Sarah Client"
   - Email: "sarah.client@test.com"
   - Password: "password123"
5. Click **"Create Account"**
6. Click **"Join as a Client"** card
7. Fill profile:
   - Upload profile photo
   - Age: 30
   - Location: "Mumbai, Maharashtra"
   - Bio: "Event organizer..."
   - Company Name: "ABC Events"
   - Industry: "Events & Weddings"
   - Business Registration: "GST123456"
   - Address: "123 Main St, Mumbai"
8. Click **"Complete Profile Setup"**
9. ✅ You should land on **Client Dashboard**

**Expected Results**:
- Client dashboard displays
- "Post a Job" button visible
- Profile information saved

---

### Test 3: Post a Job (as Client)
**Time**: ~2 minutes

1. From **Client Dashboard**, click **"Post a Job"**
2. Fill job details:
   - Job Title: "Event Staff for Wedding"
   - Category: **"Event Support"**
   - Description: "Need 5 staff members to help with wedding event setup..."
   - Skills: "Customer Service, Physical Fitness"
   - Location: "Andheri, Mumbai"
   - Job Date: Select tomorrow's date
   - Start Time: 10:00 AM
   - End Time: 6:00 PM
   - Workers Needed: 5
   - Payment Amount: 5000
   - Special Requirements: "Professional attire required"
3. Click **"Publish Job"**
4. ✅ Job should appear on your dashboard

**Expected Results**:
- Success message displayed
- Job visible in "My Jobs" section
- Status shows "Open"

---

### Test 4: Browse & Apply for Jobs (as Worker)
**Time**: ~3 minutes

1. **Logout** and login as worker (john.worker@test.com)
2. From dashboard, look for **"Browse Jobs"** link
3. You should see the wedding event job posted by Sarah
4. **Test Search**: Type "wedding" in search box
   - ✅ Job should appear
5. **Test Filter**: Select "Event Support" category
   - ✅ Job should appear
6. Click **"View Details"** on the job
7. Review job information
8. Type cover message: "I have 5 years of event experience..."
9. Click **"Apply for This Job"**
10. ✅ Should see "Application submitted successfully!"

**Expected Results**:
- Job details page shows all information
- Cover message box available
- After applying, page shows "Application Pending" status
- Can't apply twice to same job

---

### Test 5: View & Accept Applications (as Client)
**Time**: ~3 minutes

1. **Logout** and login as client (sarah.client@test.com)
2. Go to **Client Dashboard**
3. Find your posted job
4. Click **"View Applications"** (or similar link)
5. ✅ You should see John Worker's application
6. Review his profile:
   - Photo
   - Skills
   - Experience
   - Cover message
7. Click **"Accept"** button
8. ✅ Success message should appear
9. ✅ "Chat with Worker" button should now be visible

**Expected Results**:
- Application shows worker's full profile
- Stats displayed (experience, rating, etc.)
- Accept/Reject buttons work
- Status changes to "Accepted"

---

### Test 6: View Profile
**Time**: ~1 minute

1. While logged in (as any user)
2. Look for profile icon/link in navigation
3. Click **"Profile"** or go to http://127.0.0.1:5000/profile
4. ✅ Your complete profile should display
5. Click **"Edit Profile"**
6. ✅ Should go to profile editing page
7. Make a change and save
8. ✅ Changes should be reflected

**Expected Results**:
- All profile information displayed correctly
- Different sections for workers vs clients
- Edit button works

---

### Test 7: Admin Dashboard Access
**Time**: ~2 minutes

1. **Logout** from any account
2. Go to http://127.0.0.1:5000/login
3. Click **"Admin Login"** link at bottom
4. Login with:
   - Username: `admin`
   - Password: `admin123`
5. ✅ You should see **Admin Dashboard**
6. Check what's visible:
   - Total users count
   - Total jobs count
   - Recent users (should see John and Sarah)
   - Recent jobs (should see wedding event)
   - Recent applications (should see John's application)
7. Try **search functionality** in the all users table
8. Type "John" and verify it filters correctly

**Expected Results**:
- All statistics showing correct numbers
- Recent activity visible
- Search works
- All platform data accessible

---

## ✅ Feature Checklist

After completing all tests, verify these features work:

### Onboarding
- [ ] Signup with basic info
- [ ] User type selection
- [ ] Profile creation for workers
- [ ] Profile creation for clients
- [ ] Profile photo upload
- [ ] Auto-login after signup

### Job Management
- [ ] Post job with new categories
- [ ] Single date field (not start/end)
- [ ] No payment type dropdown
- [ ] Job appears on dashboard

### Worker Features
- [ ] Browse all jobs page
- [ ] Search jobs
- [ ] Filter by category
- [ ] Sort by payment/date
- [ ] View job details
- [ ] Apply with cover message
- [ ] Can't apply twice
- [ ] See application status

### Client Features
- [ ] View job applications
- [ ] See worker profiles
- [ ] Worker stats display
- [ ] Accept applications
- [ ] Reject applications
- [ ] Notifications sent
- [ ] Chat button after accept

### Profile
- [ ] View own profile
- [ ] Different displays for worker/client
- [ ] Edit profile button
- [ ] Profile updates saved

### Admin
- [ ] Admin login works
- [ ] Dashboard shows stats
- [ ] Recent activity visible
- [ ] Search users works
- [ ] All data accessible

### UI/UX
- [ ] Single "Get Started" button on landing
- [ ] Footer shows 2025
- [ ] Responsive design
- [ ] No broken links
- [ ] Flash messages work

---

## 🐛 Common Issues & Solutions

### Issue: "Template not found"
**Solution**: Make sure you're in the correct directory when running `python app.py`

### Issue: Database errors
**Solution**: Delete `instance/gigworks.db` and restart the app to recreate fresh database

### Issue: Profile photos not showing
**Solution**: 
- Check that `static/uploads/profiles/` directory exists
- Verify permissions on uploads folder

### Issue: "Page not found" (404)
**Solution**: Check that you're using correct URLs from this guide

### Issue: Can't login
**Solution**: 
- Verify email/password are correct
- Check terminal for any database errors
- Try creating a new account

---

## 📊 Expected Test Results Summary

After all tests, you should have:
- **2 User Accounts**: 1 worker, 1 client
- **1 Job Posted**: Wedding event by Sarah
- **1 Application**: John applied to wedding job
- **1 Accepted Application**: Sarah accepted John
- **Admin Access**: Viewing all above data

---

## 📝 What to Report

Please test each scenario and note:

### ✅ Working Features
List anything that works perfectly

### ⚠️ Issues Found
For any issues, provide:
1. What you were doing
2. What you expected
3. What actually happened
4. Any error messages
5. Screenshots if possible

### 💡 Suggestions
Any improvements or changes you'd like

---

## 🎯 Next Steps After Testing

Based on your testing results, we can:

1. **Fix Bugs**: Address any issues you find
2. **Complete Remaining Features**: 
   - Chat media uploads
   - Work completion workflow
3. **Refine UI/UX**: Polish based on your feedback
4. **Add More Features**: Anything else you need

---

## 📞 Ready to Test!

Everything is set up and ready. Start with **Test 1** and work through each scenario.

**Estimated Total Testing Time**: 15-20 minutes for all tests

Good luck! 🚀
