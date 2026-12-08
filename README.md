# Nexora People – Smart HR & Payroll SaaS (Django + PostgreSQL)

Nexora People is a multi-tenant HR and payroll web app. Each business signs up, pays PKR 6,000 per month, and sees only its own data.

## Folder structure
- `backend/` – Django project (models, JSON API, subscription checks, super admin API)
- `frontend/` – public website (Home, About, Features, Services, Contact) and `app/` screens
- `database/schema.sql` – reference PostgreSQL schema (for learning)

## How to run (beginner steps)

1. **Install PostgreSQL** and create a database:
   ```sql
   CREATE DATABASE nexora_people;
   ```
2. **Install Python 3.11+**, then open a terminal in `backend/`:
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows   (Linux/Mac: source venv/bin/activate)
   pip install -r requirements.txt
   ```
3. **Create your settings file:** copy `.env.example` to `.env` and set your PostgreSQL password and a secret key.
4. **Create the tables:**
   ```bash
   python manage.py makemigrations core
   python manage.py migrate
   python manage.py seed_demo
   ```
5. **Run the API server:**
   ```bash
   python manage.py runserver
   ```
6. **Open the front-end:** open `frontend/index.html` in the browser (or serve the `frontend` folder with any static server, e.g. `python -m http.server 5500 -d frontend`). The pages call the API at `http://127.0.0.1:8000/api/`.

### Demo logins
- Super admin: `admin@codeaibc.local` / `Admin12345!` (super admin panel at `app/admin.html`)
- HR officer of Demo Company: `demo@company.pk` / `Demo12345!`

## Security notes
- Passwords are hashed with PBKDF2 (never stored in plain text).
- CSRF protection is on for every POST/PUT/DELETE; the front-end sends the token in `X-CSRFToken`.
- Every table has `tenant_id`; every query filters by the logged-in user's tenant.
- Blocked or expired tenants get HTTP 402 from the subscription middleware.
- Run tests with `python manage.py test core`.