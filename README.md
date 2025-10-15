# 🎓 Online Examination & Proctoring System

A comprehensive web-based examination platform with AI-assisted proctoring, built with Flask and MySQL.

## 📸 Screenshots

![Admin_Dashboard](screenshots/admin_Dashboard.png) 
![Assign Exam](screenshots/Assign_Exam.png)
![Create New Exam](screenshots/Create_New_Exam.png) 
![Exam Result](screenshots/Exam_Result.png) 
![Instructor Dashboard](screenshots/Instructor_Dashboard.png) 
![Login](screenshots/login.png) 
![Manage Questions](screenshots/Manage_Questions.png) 
![Manage Exams](screenshots/manage_exams.png) 
![My Profile](screenshots/my_profile.png) 
![Exam](screenshots/Python_Programming_Basics.png) 
![Register](screenshots/register.png) 
![Reports Analysis](screenshots/reports_analysis.png) 
![Student Dashboard](screenshots/Student_Dashboard.png) 


## ✨ Features

### 👨‍🎓 For Students
- Take exams with timer-based interface
- Real-time answer saving
- Webcam-based proctoring
- View detailed results and analytics
- Question navigation system

### 👨‍🏫 For Instructors
- Create and manage exams
- Add multiple question types (MCQ, True/False, Short Answer)
- Assign exams to students
- View detailed analytics and reports
- Monitor proctoring alerts

### 🔧 For Admins
- User management (Students, Instructors, Admins)
- System-wide analytics
- Exam approval and monitoring
- Proctoring logs review

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, Flask
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Real-time**: Flask-SocketIO
- **Authentication**: Flask-Login
- **ORM**: SQLAlchemy
- **Image Processing**: Pillow, OpenCV (optional)

## 📋 Prerequisites

- Python 3.8 or higher
- MySQL 5.7 or higher
- Modern web browser with webcam support
- pip package manager

## 🚀 Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/KushanLaksitha/exam-proctoring-system.git
cd exam-proctoring-system
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup MySQL Database

```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE exam_proctoring_db;

# Create user (optional)
CREATE USER 'exam_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON exam_proctoring_db.* TO 'exam_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### Step 5: Configure Environment Variables

```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your configurations
# Update DATABASE_URL with your MySQL credentials
```

### Step 6: Initialize Database

```bash
# Run the initialization script
python init_db.py
```

This will create all tables and add sample data including:
- Admin account
- Instructor account
- 5 Student accounts
- Sample exam with 10 questions

### Step 7: Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 👥 Default Credentials

After running `init_db.py`, use these credentials:

### Admin
- **Username**: admin
- **Password**: admin123

### Instructor
- **Username**: instructor1
- **Password**: instructor123

### Students
- **Username**: student1 to student5
- **Password**: student123

**⚠️ Important**: Change these passwords after first login!

## 📁 Project Structure

```
Online_Exam_Proctoring/
│
├── app.py                      # Main application file
├── config.py                   # Configuration settings
├── init_db.py                  # Database initialization
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── README.md                  # This file
│
├── models/
│   └── models.py              # Database models
│
├── routes/
│   ├── auth_routes.py         # Authentication routes
│   ├── main_routes.py         # Main dashboard routes
│   ├── exam_routes.py         # Exam taking routes
│   ├── instructor_routes.py   # Instructor panel routes
│   ├── admin_routes.py        # Admin panel routes
│   └── proctor_routes.py      # Proctoring routes
│
├── static/
│   ├── css/
│   │   └── styles.css         # Custom styles
│   ├── js/
│   │   ├── exam.js            # Exam interface logic
│   │   └── webcam.js          # Webcam functionality
│   └── uploads/               # File uploads directory
│
└── templates/
    ├── base.html              # Base template
    ├── login.html             # Login page
    ├── register.html          # Registration page
    ├── dashboard.html         # Student dashboard
    ├── exam_start.html        # Exam start page
    ├── exam_page.html         # Exam interface
    ├── results.html           # Results page
    ├── instructor_panel.html  # Instructor dashboard
    ├── exam_create.html       # Create exam form
    ├── exam_questions.html    # Manage questions
    └── admin_panel.html       # Admin dashboard
```

## 🔒 Security Features

- Password hashing with Werkzeug
- Session management with Flask-Login
- CSRF protection
- SQL injection prevention via SQLAlchemy ORM
- Tab switch detection
- Webcam monitoring
- Right-click and keyboard shortcut blocking during exams

## 📸 Proctoring Features

1. **Webcam Verification**: Students must verify webcam before starting
2. **Periodic Snapshots**: Automatic image capture every 30 seconds
3. **Tab Switch Detection**: Monitors and logs tab switching
4. **Alert System**: Categorized alerts (low, medium, high severity)
5. **Proctoring Logs**: Detailed logs for instructor review

## 🎯 Usage Guide

### For Students

1. **Login** with your credentials
2. **View available exams** on dashboard
3. **Start exam** and complete webcam verification
4. **Answer questions** within time limit
5. **Submit** when finished
6. **View results** and correct answers (if enabled)

### For Instructors

1. **Create exam** with title, duration, and settings
2. **Add questions** (MCQ, True/False, Short Answer)
3. **Assign to students**
4. **Monitor submissions** and view analytics
5. **Review proctoring logs** for suspicious activity

### For Admins

1. **Manage users** (create, activate, deactivate)
2. **Monitor all exams** and results
3. **View system-wide reports**
4. **Review proctoring alerts**

## 🔧 Configuration Options

Edit `config.py` to customize:

- **Session timeout**: `PERMANENT_SESSION_LIFETIME`
- **File upload size**: `MAX_CONTENT_LENGTH`
- **Proctoring interval**: `PROCTOR_SNAPSHOT_INTERVAL`
- **Max tab switches**: `MAX_TAB_SWITCHES`
- **Email settings**: SMTP configuration

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check MySQL service is running
# Verify credentials in .env file
# Ensure database exists
```

### Webcam Not Working
```bash
# Check browser permissions
# Use HTTPS in production
# Verify webcam is not in use by another application
```

### Module Not Found Error
```bash
# Activate virtual environment
# Reinstall requirements
pip install -r requirements.txt
```

## 📊 Database Schema

Key tables:
- **users**: User authentication and roles
- **exams**: Exam details and settings
- **questions**: Exam questions and answers
- **results**: Student exam attempts
- **responses**: Individual question responses
- **proctor_logs**: Proctoring alerts and snapshots
- **exam_assignments**: Exam-student mappings

## 🚀 Deployment

### For Production:

1. **Set environment to production** in `.env`
2. **Use strong SECRET_KEY**
3. **Enable HTTPS** for webcam access
4. **Configure email** for notifications
5. **Set up reverse proxy** (Nginx/Apache)
6. **Use production WSGI server** (Gunicorn/uWSGI)

Example with Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License.

## 👨‍💻 Developer

Created as a comprehensive Flask + MySQL project for educational purposes.

## 👨‍💻 Author

- **Name:** Kushan Kumarasiri
- **Email:** [kushanlaksitha32@gmail.com](mailto:kushanlaksitha32@gmail.com)
- **LinkedIn:** [https://www.linkedin.com/in/kushan-kumarasiri-542780258/](https://www.linkedin.com/in/kushan-kumarasiri-542780258/)


## 📧 Support

For issues and questions, please open an issue on GitHub.

---

**⭐ If you find this project useful, please give it a star!**