# Development Setup Guide

This guide provides detailed instructions for setting up the DBTA Digital Appraisal System for local development.

## Backend Development (Django)

### Initial Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/devstephenke-sys/Digital-Appraisal-DBTA.git
   cd Digital-Appraisal-DBTA
   ```

2. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

3. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

4. **Activate the virtual environment:**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

5. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

6. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your configuration. For local development, you can leave the database fields empty to use SQLite:
   ```
   DEBUG=True
   SECRET_KEY=your-secret-key-here
   ALLOWED_HOSTS=localhost,127.0.0.1
   
   # Leave empty for SQLite
   DB_NAME=
   DB_USER=
   DB_PASSWORD=
   DB_HOST=
   DB_PORT=
   
   CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
   ```

7. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

8. **Create a superuser:**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin account.

9. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

   The server will start at http://localhost:8000

### Database Configuration

#### Using SQLite (Default for Development)
Leave all `DB_*` fields empty in `.env`. SQLite will be used automatically.

#### Using PostgreSQL
1. Install PostgreSQL 15+
2. Create a database:
   ```sql
   CREATE DATABASE dbta_appraisal;
   ```
3. Create a database user:
   ```sql
   CREATE USER dbta_user WITH PASSWORD 'your-password';
   GRANT ALL PRIVILEGES ON DATABASE dbta_appraisal TO dbta_user;
   ```
4. Update `.env`:
   ```
   DB_NAME=dbta_appraisal
   DB_USER=dbta_user
   DB_PASSWORD=your-password
   DB_HOST=localhost
   DB_PORT=5432
   ```

### Running Tests

```bash
# Run all tests
python manage.py test

# Run tests for a specific app
python manage.py test users
python manage.py test appraisals

# Run with verbose output
python manage.py test --verbosity=2
```

### Django Admin Interface

Access the admin interface at http://localhost:8000/admin/

Login with the superuser credentials you created.

### API Documentation

The API is built with Django REST Framework. Browse the API at:
- http://localhost:8000/api/auth/ - Authentication endpoints
- http://localhost:8000/api/users/ - User management endpoints

## Project Structure

```
backend/
├── config/                 # Django project settings
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py         # Main settings file
│   ├── urls.py             # Root URL configuration
│   └── wsgi.py
├── users/                  # User management app
│   ├── models.py           # User, Department, JobRole models
│   ├── serializers.py      # API serializers
│   ├── views.py            # API views
│   ├── permissions.py      # Custom permissions
│   ├── urls.py             # App URL configuration
│   └── admin.py            # Admin configuration
├── templates/              # Appraisal templates app
│   ├── models.py           # Template, Section, Indicator models
│   └── admin.py
├── appraisals/             # Appraisal data app
│   ├── models.py           # Appraisal, Rating, Result models
│   └── admin.py
├── workflow/               # Workflow and notifications app
│   ├── models.py           # Approval, Notification models
│   └── admin.py
├── audit/                  # Audit logging app
│   ├── models.py           # AuditEvent model
│   └── admin.py
├── manage.py
├── requirements.txt
├── .env.example
└── .env
```

## Common Development Tasks

### Adding a New Model

1. Define the model in the app's `models.py`
2. Create a migration:
   ```bash
   python manage.py makemigrations <app_name>
   ```
3. Apply the migration:
   ```bash
   python manage.py migrate
   ```
4. Register the model in `admin.py` (optional)

### Creating API Endpoints

1. Add a serializer in `serializers.py`
2. Add a view in `views.py`
3. Add a URL in `urls.py`
4. Include the app's URLs in `config/urls.py`

### Loading Initial Data

You can create management commands to load initial data:

```bash
python manage.py loaddata fixtures/initial_data.json
```

## Troubleshooting

### Migration Issues

If you encounter migration issues:
```bash
# Reset migrations (development only)
python manage.py migrate <app_name> zero
python manage.py migrate <app_name>
```

### Port Already in Use

If port 8000 is already in use:
```bash
python manage.py runserver 8001
```

### Permission Denied Errors

Ensure you have the correct permissions:
```bash
# On Linux/Mac
chmod +x manage.py
```

## Code Quality

### Linting (optional)

```bash
# Install flake8
pip install flake8

# Run flake8
flake8 .
```

### Type Checking (optional)

```bash
# Install mypy
pip install mypy django-stubs

# Run mypy
mypy .
```

## Next Steps

- Implement appraisal template import from Excel workbooks
- Implement scoring engine with tests
- Implement employee self-assessment workflow
- Implement supervisor cross-scoring workflow
- Implement Director dashboard
- Initialize Next.js frontend
