# DBTA Digital Employee Performance Appraisal System

## Overview

The Don Bosco Tech Africa (DBTA) Digital Employee Performance Appraisal System is a web application that digitizes the existing Excel-based employee appraisal process. The system allows employees to complete self-assessments, supervisors to cross-score assessments, and the Director to monitor appraisal progress and manage the process.

## Features

- **Employee Self-Assessment:** Complete Sections A, B, and C with ratings and comments
- **Supervisor Cross-Scoring:** Independent assessment with workflow management
- **Director Dashboard:** Organization-wide monitoring and reporting
- **Role-Specific Templates:** 12 role-specific appraisal templates derived from Excel workbooks
- **Scoring Engine:** Validated scoring formulas with versioning
- **Audit Trail:** Comprehensive logging of all significant events
- **Confidentiality:** Secure access controls and Section D confidentiality safeguards

## Technology Stack

- **Frontend:** React with Next.js, TypeScript
- **Backend:** Python with Django and Django REST Framework
- **Database:** PostgreSQL

## Project Structure

```
.
├── appraisalform.zip              # Source Excel workbooks (do not modify)
├── *.xlsx                         # Extracted Excel workbooks
├── docs/                          # Documentation
│   ├── requirements.md            # Functional and non-functional requirements
│   ├── source-workbook-inventory.md  # Workbook inventory
│   ├── scoring-audit.md           # Formula and weight audit
│   ├── architecture.md            # System architecture
│   ├── database-schema.md         # Data model and relationships
│   ├── security-and-privacy.md    # Security controls and privacy measures
│   ├── user-guide.md              # Employee and supervisor instructions
│   └── admin-guide.md             # Director and administrator instructions
├── backend/                       # Django backend
│   ├── config/                    # Django project configuration
│   ├── users/                     # User management app
│   ├── templates/                 # Appraisal templates app
│   ├── appraisals/                # Appraisal data app
│   ├── workflow/                  # Workflow and notifications app
│   ├── audit/                     # Audit logging app
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
├── frontend/                      # Next.js frontend (to be created)
├── full_criteria_extraction.json  # Extracted template data
└── README.md                      # This file
```

## Documentation

- [Requirements](docs/requirements.md) - Functional and non-functional requirements
- [Source Workbook Inventory](docs/source-workbook-inventory.md) - Workbook and worksheet inventory
- [Scoring Audit](docs/scoring-audit.md) - Formula, weight, and rating audit
- [Architecture](docs/architecture.md) - System architecture and design decisions
- [Database Schema](docs/database-schema.md) - Data model and relationships
- [Security and Privacy](docs/security-and-privacy.md) - Security controls and privacy measures

## Installation

### Prerequisites

- Python 3.11+
- Node.js 18+ (for frontend - to be implemented)
- PostgreSQL 15+ (optional - will use SQLite for development if not configured)
- Git

### Backend Setup (Django)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
# On Windows: venv\Scripts\activate
# On Linux/Mac: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env
# Edit .env with your configuration
# For development, you can leave DB_* fields empty to use SQLite

# Run migrations
python manage.py migrate

# Create superuser (for admin access)
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

**Access Points:**
- Django Admin: http://localhost:8000/admin/
- API Root: http://localhost:8000/api/

**Default Admin Credentials:**
- Username: admin
- Password: Admin@123 (change this in production!)

### Frontend Setup (Next.js)

Frontend implementation is pending. See Project Status below.

## Development

### Running Tests

**Backend:**
```bash
cd backend
python manage.py test
```

**Frontend:**
```bash
cd frontend
npm test
```

### Code Quality

**Backend:**
```bash
# Linting
flake8
# Type checking
mypy
# Formatting
black .
```

**Frontend:**
```bash
# Linting
npm run lint
# Type checking
npm run type-check
# Formatting
npm run format
```

## Deployment

### Production Deployment

Deployment procedures will be documented once the hosting environment is determined by DBTA.

Key considerations:
- Environment variable configuration
- Database migrations
- Static file serving
- SSL/TLS configuration
- Backup procedures
- Monitoring setup

## Testing

### Test Coverage

- Authentication and permissions
- Workflow transitions
- Scoring calculations
- Reporting accuracy
- Security controls

### Test Data

Use clearly identified fictional test data. Do not use pre-filled source-workbook data as production data without authorization.

## Security

- No production credentials in repository
- Environment variables for secrets
- Server-side permission checks
- Audit logging for sensitive actions
- TLS encryption for all traffic

See [Security and Privacy](docs/security-and-privacy.md) for detailed security documentation.

## Contributing

This is an internal DBTA project. Contribution guidelines will be established by DBTA.

## License

Copyright © 2026 Don Bosco Tech Africa. All rights reserved.

## Support

For support, contact DBTA IT department or refer to the user and administrator guides.

## Status

**Phase:** Implementation in Progress

### Completed (Milestone 1)
- ✅ Django backend project structure initialized
- ✅ Database models implemented (users, templates, appraisals, workflow, audit)
- ✅ Database migrations created and applied
- ✅ Authentication and permissions framework implemented
- ✅ Basic API endpoints for user management
- ✅ Admin interface configured

### In Progress
- 🔄 Development environment documentation
- ⏳ Next.js frontend initialization
- ⏳ Appraisal template import from Excel workbooks
- ⏳ Scoring engine implementation
- ⏳ Employee self-assessment workflow
- ⏳ Supervisor cross-scoring workflow
- ⏳ Director dashboard
- ⏳ Automated tests

### Backend API Endpoints (Implemented)
- `/api/admin/` - Django Admin interface
- `/api/auth/` - Authentication endpoints (login/logout)
- `/api/users/` - User management
  - `/api/users/departments/` - Department CRUD
  - `/api/users/job-roles/` - Job role CRUD
  - `/api/users/profiles/` - User profile management
  - `/api/users/profiles/me/` - Current user's profile
  - `/api/users/supervisor-assignments/` - Supervisor assignments

### Pending Implementation
- Template management API endpoints
- Appraisal workflow API endpoints
- Scoring engine service
- Workflow state management
- Audit logging service
- Section D supervisor feedback workflow
- Director dashboard statistics
- Reports and exports
- Frontend (Next.js)

## Decisions Requiring DBTA Approval

The following decisions require explicit approval from DBTA:

1. Must every supervisor-submitted appraisal receive Director approval before finalization?
2. When should employees be allowed to see supervisor ratings and final results?
3. Should Section D responses be anonymous, confidential but attributable, or identified to the Director?
4. Who may reopen a submitted or finalized appraisal?
5. What are the approved retention and deletion periods for appraisal records and evidence?
6. Which users may export individual appraisal reports?
7. Are the current Excel formulas and weights approved as written, or should corrections be applied?
8. What hosting environment, sign-in method, and notification service are approved by DBTA?

These decisions are documented in [requirements.md](docs/requirements.md) Section 6.
