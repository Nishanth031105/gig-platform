# Gig Works Platform - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install MySQL (if not already installed)
1. Download MySQL from: https://dev.mysql.com/downloads/installer/
2. Install MySQL Server and MySQL Workbench
3. Remember your root password!

### Step 2: Run Setup Script
Double-click `setup.bat` or run in terminal:
```bash
setup.bat
```

This will:
- Create a virtual environment
- Install all Python dependencies
- Create necessary directories

### Step 3: Create Database
Open MySQL Workbench or Command Line:

```sql
CREATE DATABASE gigworks_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Step 4: Import Database Schema
In Command Prompt:
```bash
cd c:\Users\Welcome\OneDrive\Desktop\gig
mysql -u root -p gigworks_db < database\schema.sql
```
Enter your MySQL password when prompted.

### Step 5: Configure Environment
Edit `.env` file and update these values:
```env
DB_USER=root
DB_PASSWORD=your_mysql_password_here
```

### Step 6: Run the Application
```bash
venv\Scripts\activate
python app.py
```

### Step 7: Access the Application
Open your browser and go to:
```
http://localhost:5000
```

## 🎉 You're Ready!

### Test Accounts
Create accounts using the signup page:
- **Worker Account**: Choose "Find Work" option
- **Client Account**: Choose "Hire Workers" option

### Admin Access
- URL: http://localhost:5000/admin (to be implemented)
- Username: admin
- Password: Admin@123

## 🎨 Features to Explore

1. **Landing Page** - Beautiful hero section with animations
2. **Sign Up** - Create worker or client account
3. **Login** - Access your dashboard
4. **Worker Dashboard** - View stats and applications
5. **Client Dashboard** - Manage jobs and workers
6. **Browse Jobs** - Find available gigs
7. **Dark Mode** - Toggle theme in navigation

## 🛠️ Troubleshooting

### MySQL Connection Error
- Check if MySQL service is running
- Verify credentials in `.env` file
- Ensure database `gigworks_db` exists

### Import Error
- Make sure virtual environment is activated
- Run: `pip install -r requirements.txt`

### Port Already in Use
- Change port in `app.py`: `socketio.run(app, port=5001)`

## 📝 Next Steps

1. Complete worker profile setup
2. Post your first job (as client)
3. Apply for jobs (as worker)
4. Explore the premium UI/UX design
5. Test dark/light mode toggle

## 🎯 Development Roadmap

See `implementation_plan.md` in `.agent/workflows/` for the complete development roadmap.

Current Phase: **Foundation Complete**
- ✅ Database schema
- ✅ Authentication system
- ✅ Landing page
- ✅ Premium design system
- ✅ Basic dashboards

Next Phase: **Advanced Features**
- Job posting and management
- Real-time chat
- Payment integration
- Admin dashboard
- Analytics

## 💡 Tips

- Use Chrome/Edge for best experience
- Test responsive design on mobile
- Explore the premium animations
- Check out the design system in `static/css/style.css`

## 📞 Need Help?

Check `README.md` for detailed documentation.

---

**Enjoy building with Gig Works Platform! 🚀**
