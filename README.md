# Qatar Foundation Admin Portal Backend

## Overview
This project provides a Flask backend for an admin portal with secure authentication and opportunity management. It includes user signup, login, password reset, and CRUD operations for opportunities.

## Project Structure
- `app.py` - Application entry point, Flask app creation, login manager and database initialization.
- `config.py` - Application configuration, secret key, and SQLite database URI.
- `models.py` - SQLAlchemy models for `Admin` and `Opportunity`.
- `routes.py` - API endpoints and page routes for authentication and opportunity management.
- `requirements.txt` - Python dependencies.
- `templates/` - Simple HTML pages for the UI.
- `static/` - CSS and JavaScript for client-side interactions.

## Setup
1. Create a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open the browser at `http://127.0.0.1:5000/`.

## API Endpoints
- `POST /signup`
- `POST /login`
- `POST /logout`
- `POST /reset-password`
- `POST /reset-password/confirm`
- `GET /api/opportunities`
- `POST /api/opportunities`
- `GET /api/opportunities/<id>`
- `PUT|POST /api/opportunities/<id>/edit`
- `DELETE /api/opportunities/<id>`

## Notes
- Passwords are hashed with Werkzeug before saving.
- Opportunity routes are protected by login and only return records for the current admin.
- Reset password requests always return success to prevent email enumeration.
- The project is designed to work with AJAX-based UI updates.
