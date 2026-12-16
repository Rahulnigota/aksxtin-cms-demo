# aksxtin-cms-demo

markdown
# ⚽ AKSXTIN Football Club — CMS Portal

A full-stack Content Management System for **AKSXTIN Football Club** (Agra, Uttar Pradesh).  
Built with **Flask**, **SQLite**, and **Flask-Login**. Admins can upload images and publish blog posts through a web panel — no code changes required.

---

## ✨ Features

- **Admin Panel** — Secure login, dashboard with stats, image manager, blog editor
- **Image Upload** — Drag-and-drop style upload with automatic UUID renaming and extension whitelist
- **Blog Publishing** — Create, edit, delete posts with cover images, slugs, and draft/publish toggle
- **Dynamic Frontend** — Homepage gallery and blog section load from the database
- **Animations** — Page loader, scroll reveal, staggered cards, counter animation, ripple buttons, page transitions
- **Responsive Design** — Mobile-friendly navigation and layout
- **Security** — Password hashing (Werkzeug), login protection on all admin routes, file upload validation

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3 |
| Database | SQLite + Flask-SQLAlchemy |
| Auth | Flask-Login + Werkzeug password hashing |
| Templates | Jinja2 |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Fonts / Icons | Google Fonts (Bebas Neue, Inter), Font Awesome 6 |
| Deployment | Render (Gunicorn) |

---

## 📁 Project Structure
aksxtin-cms/
├── app.py # Flask routes & app logic
├── models.py # Database models (Admin, Image, Blog)
├── requirements.txt # Python dependencies
├── Procfile # Render start command
├── .gitignore
├── cms.db # SQLite database (auto-created)
├── static/
│ ├── css/animations.css # Animation system
│ ├── js/animations.js # Loader, scroll reveal, counters, ripple
│ └── uploads/images/ # Uploaded images
└── templates/
├── base.html # Shared layout
├── index.html # Homepage
├── blog_list.html # Blog listing
├── blog_detail.html # Single blog post
└── admin/
├── login.html
├── dashboard.html
├── images.html
├── upload_image.html
├── blogs.html
├── blog_form.html
└── settings.html

text

---

## 🚀 Getting Started (Local)

### 1. Clone the repository

```bash
git clone https://github.com/your-username/aksxtin-cms.git
cd aksxtin-cms
2. Create a virtual environment
bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
3. Install dependencies
bash
pip install -r requirements.txt
4. Run the app
bash
python app.py
Open http://127.0.0.1:5000 in your browser.

5. Log in to the admin panel
URL: http://127.0.0.1:5000/admin/login

Default username: admin
Default password: admin123

⚠️ Change the default password immediately via the Settings page or by running python setup_admin.py.

🌐 Deployment on Render
Prerequisites
GitHub account

Render account (free tier works)

Steps
Push code to GitHub

bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/your-username/aksxtin-cms.git
git push -u origin main
Create a Web Service on Render

Go to render.com → New → Web Service
Connect your GitHub repository
Runtime: Python 3
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
Plan: Free
Set environment variables (Render Dashboard → Environment)

Key	Value
SECRET_KEY	A long random string (generate with python -c "import secrets; print(secrets.token_hex(32))")
Deploy — Render will build and start your app. You'll get a URL like https://aksxtin-fc.onrender.com.

⚠️ Free Tier Limitations
SQLite data is not persistent — uploaded images and blog posts may be lost when the service restarts. For production use, migrate to PostgreSQL.

Service sleeps after 15 minutes of inactivity — first visit takes 30–60 seconds to wake up.

🔐 Environment Variables
Variable	Purpose	Default
SECRET_KEY	Flask session signing key	dev-fallback-key
PORT	Server port (set by Render)	5000
📸 Screenshots
Add screenshots of your homepage and admin dashboard here.

🧠 How It Works
text
Admin browser  →  /admin/images/upload  →  saves file to static/uploads/images/
                                        →  writes row to cms.db
                                        →  redirects to image list

Public browser →  /                     →  queries cms.db
                                        →  renders index.html with Jinja2
                                        →  browser shows latest images & blogs
🛠 Common Issues
Issue	Fix
ModuleNotFoundError	Run pip freeze > requirements.txt and redeploy
gunicorn: command not found	Ensure gunicorn is in requirements.txt
502 Bad Gateway	Check Render logs for Python traceback
Uploaded images disappear	Free tier SQLite is ephemeral — migrate to PostgreSQL
Login fails	Run python setup_admin.py or delete cms.db and restart

📄 License
This project is for educational and personal use. All rights reserved © 2025 AKSXTIN Football Club.

👤 Author
Rahul Singh Nigota
GitHub: @Rahulsinghnigota
Location: Agra, Uttar Pradesh, India

🙏 Acknowledgements
Flask
Flask-SQLAlchemy
Flask-Login

Unsplash for placeholder images

Font Awesome
