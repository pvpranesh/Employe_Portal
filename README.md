# Unique Fabricators Web Application

A Flask + SQLite company portal with Login, Registration, Dashboard, Profile and Forgot Password help page.

## Requirements
- Python 3.10+
- VS Code

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and replace `SECRET_KEY` with a long random value. Update company contact details.

## Run
```powershell
python app.py
```
Open http://127.0.0.1:5000

## Pages
- `/` redirects to Login or Dashboard
- `/login`
- `/register`
- `/dashboard` (login required)
- `/profile` (login required)
- `/forgot-password`
- `/logout` (POST only)

## Notes
- Passwords are stored as Werkzeug password hashes, never as plain text.
- Flask-WTF CSRF protection is enabled for forms.
- SQLite statements use parameter placeholders.
- For production, set `COOKIE_SECURE=true`, `FLASK_DEBUG=false`, and configure a strong `SECRET_KEY`.
- Render's ephemeral filesystem can reset SQLite data on redeploy/restart. Use a persistent disk or PostgreSQL for durable production data.
- Replace the sample SVG images in `static/images/` with approved company photographs and logo before publishing.
