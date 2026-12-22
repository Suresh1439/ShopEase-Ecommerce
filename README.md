# ShopEase

ShopEase is a responsive electronics storefront built with Flask and SQLite. It supports customer accounts, product discovery, a persistent cart and wishlist, Cash on Delivery checkout, order history, and a protected administrator dashboard. The existing catalog is seeded with 20 products using an idempotent initialization command.

## Screenshots

Capture the homepage, catalogue, product detail, checkout, and admin dashboard after starting the app and add images to this section. No screenshots are included in the repository yet.

## Features

- Customer registration and login with hashed passwords and Flask-Login sessions
- Search, category filters, product details, related products, sale prices, stock and demo ratings
- Persistent cart with quantity controls, wishlist, checkout validation and COD order placement
- Order status history and stock reduction after placing an order
- Role-protected admin overview with sales, recent orders, inventory, customers and product management
- CSRF protection, ORM-backed queries and validated product image uploads
- Responsive home, catalogue, customer and admin views

## Technology

Python 3, Flask, Flask-SQLAlchemy, SQLite, Flask-Login, Flask-WTF, Jinja templates, CSS and JavaScript.

## Installation

From the project directory in PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set a unique `SECRET_KEY` in `.env`. The checked-in `.env.example` contains a placeholder only. The existing `shopease.db` is preserved by this project and ignored by Git.

## Database setup and run

```powershell
flask --app app init-db
flask --app app run
```

The initialization command creates tables and starter catalog entries when needed, then inserts any missing requested products by unique slug. Running it again does not duplicate the 20 products. Open `http://127.0.0.1:5000`.

## Admin account

Create an administrator from a trusted local terminal. The command prompts for the password without echoing it.

```powershell
flask --app app create-admin
```

Sign in through the normal login page and choose Admin in the navigation. There is no public admin registration.

## Tests

Install pytest in the active environment, then run:

```powershell
python -m pip install pytest
python -m pytest -q
```

Tests use an isolated in-memory SQLite database. They cover authentication, catalogue search and detail, cart, wishlist, COD checkout and admin authorization.

## Deployment

Use a Python WSGI host, set `SECRET_KEY`, `DATABASE_URL`, `FLASK_DEBUG=0` and `COOKIE_SECURE=true`, install `requirements.txt`, run `flask --app app init-db`, then start with `gunicorn app:app`. SQLite is suitable for local demonstrations and a single app instance. For multi-instance production, use a managed database and add schema migrations before changing models. Online payment is not active. The app accepts COD only until a real gateway and verified callback flow are configured.

## Future improvements

- Add schema migrations and PostgreSQL deployment configuration
- Add verified customer reviews and real payment sandbox integration
- Add order detail and cancellation workflows
- Add email subscriptions with consent and secure storage
- Capture and include production screenshots
