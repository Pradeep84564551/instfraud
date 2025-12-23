# Fraud Ad Detection in Social Media (Instagram-like Web App)

A Django-based social media platform with integrated fraud advertisement detection system.

## Features

- **User Authentication**: Sign up, login, logout
- **Social Features**: Posts, Reels, Messages, Follow/Unfollow
- **Fraud Detection**: Automatic analysis of posts for suspicious content
- **Admin Panel**: Manage posts and review flagged content
- **Responsive UI**: Clean Bootstrap-based design

## Installation & Setup

### Prerequisites
- Python 3.8+ 
- Git

### Commands for New Installation

```bash
# 1. Clone or download the project
git clone <repository-url>
cd instafraud

# 2. Create virtual environment
python -m venv .venv

# 3. Activate virtual environment
# Windows:
.\.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run migrations
python manage.py migrate

# 6. Create superuser (admin)
python manage.py createsuperuser

# 7. Run development server
python manage.py runserver

# 8. Access the application
# Open browser: http://127.0.0.1:8000
# Admin panel: http://127.0.0.1:8000/admin
```

### Quick Start (Windows PowerShell)

```powershell
# Navigate to project directory
cd C:\path\to\instafraud

# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start server
python manage.py runserver
```

## Default Credentials

- **Demo User**: username: `demo`, password: `demo12345`
- **Admin**: username: `admin`, password: `Admin@12345`

## Project Structure

```
instafraud/
├── config/           # Django project settings
├── social/           # Main social media app
├── fraud/            # Fraud detection app
├── templates/        # HTML templates
├── static/           # CSS, JS, images
├── media/            # User uploaded files
├── requirements.txt  # Python dependencies
└── manage.py         # Django management script
```

## Key URLs

- `/` - Home feed
- `/login/` - Login page
- `/signup/` - Registration
- `/post/new/` - Create post
- `/reels/` - Reels page
- `/messages/` - Chat interface
- `/profile/<username>/` - User profile
- `/admin/` - Admin dashboard

## Features Overview

### Posts
- Upload images with captions
- Automatic fraud scoring
- Visual risk indicators (green/yellow/red badges)

### Messages
- Real-time chat interface
- Start conversations with any user
- Message history

### Follow System
- Follow/unfollow users
- Follower/following counts
- Profile interactions

### Fraud Detection
- Keyword-based analysis
- Risk scoring (0.0 - 1.0)
- Admin review system

## Development

### Adding New Features
1. Create models in `social/models.py`
2. Add views in `social/views.py`
3. Update URLs in `social/urls.py`
4. Create templates in `templates/`
5. Run migrations: `python manage.py makemigrations && python manage.py migrate`

### Customizing Fraud Detection
- Edit `fraud/views.py` - `simple_fraud_score()` function
- Add ML models in `fraud/models.py`
- Update scoring logic as needed

## Production Deployment

For production:
1. Set `DEBUG = False` in `config/settings.py`
2. Configure proper database (PostgreSQL recommended)
3. Set up static file serving
4. Use environment variables for secrets
5. Deploy with Gunicorn/uWSGI

## Troubleshooting

### Common Issues
- **Port already in use**: Change port with `python manage.py runserver 8001`
- **Template errors**: Check template syntax and imports
- **Database errors**: Run `python manage.py migrate`
- **Static files not loading**: Run `python manage.py collectstatic`

### Reset Database
```bash
# Delete database file
rm db.sqlite3

# Recreate migrations
python manage.py makemigrations
python manage.py migrate

# Create new superuser
python manage.py createsuperuser
```
"# instfraud" 
