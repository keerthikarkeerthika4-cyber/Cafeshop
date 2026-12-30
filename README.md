# THE SAFFRON NOOK

A responsive, multi-page cafe website with a Django authentication backend — designed in a coffee-brown, cream, beige, and off-white aesthetic.

> **Tagline:** *"A Little Taste of Happiness in Every Bite."*
> **Quote:** *"Life is better with coffee and sweet moments."*

## Project Structure

```text
MyWebsite/
├── index.html              # Landing page (hero, info strip, menu preview, combos, reviews, cities)
├── menu.html               # Full food menu with 7 category filters
├── combos.html             # Curated combo offers with original/discounted prices
├── reviews.html            # Rating summary, sample reviews & preview form
├── about.html              # Brand story, ambition, mission, vision & photography
├── locations.html          # Interactive India map + 7 branches (placeholder addresses)
├── contact.html            # Placeholder contact details & preview form
├── login.html              # Sign-in page (username + password) — Django template
├── signup.html             # New-user registration page — Django template
├── css/styles.css          # Shared design tokens, layout, cards, forms, auth pages & transitions
├── js/main.js              # Navigation, page transitions, filters, reveals, password toggle, toasts
├── js/data.js              # Structured sample menu, combo, review & branch data
├── images/                 # Cohesive cafe interior, food & combo photography
│
├── manage.py               # Django entry point
├── saffron_nook/           # Django project (settings, urls, wsgi, asgi)
├── accounts/               # Authentication app (forms, views, urls, tests)
├── requirements.txt        # Django + python-dotenv
├── requirements-mysql.txt  # Same as above + mysqlclient (only needed for MySQL)
├── .env.example            # Copy to .env and fill in values
├── .env                    # Your local settings (not committed)
└── db.sqlite3              # Local SQLite database (created by migrate)
```

## Authentication

| Page / action | URL | What it does |
| --- | --- | --- |
| Sign in | `/login/` | Username + password login (Django `LoginView`). Supports `?next=` redirects. |
| Create account | `/signup/` | Choose a username and password (entered twice). Sends you to `/login/` with a welcome message. |
| Sign out | `/logout/` | POST-only logout, returns to the landing page. |
| Landing & inner pages | `/`, `/menu.html`, … | Show **Sign In / Sign Up** when signed out, and **username + Logout** when signed in. |

- Users are stored in Django's built-in `auth_user` table. Passwords are hashed with **PBKDF2-SHA256** (never stored in plain text).
- **Current database:** MySQL 8.4 at `127.0.0.1:3308`, database `car_showroom_db` (configured in `.env`).
- Sign-up enforces unique usernames (up to 30 chars: letters, digits and `@ . + - _`), a minimum 8-character password, and rejects common or all-number passwords.
- All forms are CSRF-protected and rendered with Django's template engine, styled with the landing page's cream / espresso / saffron design system.

## Run It Locally

```powershell
# 1. Create and activate a virtual environment (skip if .venv already exists)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install requirements (use requirements-mysql.txt when DB_ENGINE=mysql)
pip install -r requirements-mysql.txt

# 3. Create your .env (skip if .env already exists)
Copy-Item .env.example .env
#    then set SECRET_KEY to a long random string:
#    python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 4. Create the database tables
python manage.py migrate

# 5. Start the site
python manage.py runserver
```

Open **http://127.0.0.1:8000/** — use the **Sign Up** button in the header to create an account, then **Sign In**.

Optional: `python manage.py createsuperuser` gives you access to `/admin/` to view registered users.

## Database Configuration (`.env`)

The database is controlled entirely by `.env`; no Python code changes are needed.

**Currently active — MySQL** (the local MySQL 8.4 instance listens on **port 3308**; port 3306 is not running):

```dotenv
DB_ENGINE=mysql
DB_NAME=car_showroom_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3308
```

- Install the driver with `pip install -r requirements-mysql.txt`, then run `python manage.py migrate`.
- `car_showroom_db` is shared with the separate `car_showroom` project. Its `showroom_*` tables are untouched; Saffron Nook only uses Django's `auth_*` / session tables.

**To use SQLite instead**, set `DB_ENGINE=sqlite` in `.env`, install `requirements.txt`, and run `python manage.py migrate` — it creates `db.sqlite3` with a separate user list.

## Tests

```powershell
.\.venv\Scripts\python.exe manage.py test accounts
```

Covers page rendering for every route, sign-up validation (duplicate/weak/mismatched/CSRF), password hashing, login success/failure, `next` redirects, and POST-only logout.

## Notes on Placeholder Content

- Branch addresses, phone numbers, email (`hello@thesaffronnook.example`), LinkedIn URL, and HQ address are **placeholders**.
- Displayed menu prices, ratings, and reviews are sample frontend entries.
- The `car_showroom/` folder is a separate Django project and is not used by this site.
- In development (`DEBUG=True`), Django serves `/css/`, `/js/` and `/images/` directly. For production, run `python manage.py collectstatic` and serve static files from your web server or CDN.
