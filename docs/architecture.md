# System Architecture

## Overview

The DBTA Digital Employee Performance Appraisal System follows a layered architecture with clear separation of concerns. The system is designed to be secure, maintainable, and scalable for institutional use.

## Technology Stack

### Frontend
- **Framework:** React with Next.js
- **Language:** TypeScript
- **Styling:** CSS Modules or Tailwind CSS (to be determined)
- **State Management:** React Context API or Redux (to be determined)
- **Form Handling:** React Hook Form
- **Validation:** Zod or Yup

### Backend
- **Framework:** Django 5.x
- **API:** Django REST Framework
- **Authentication:** Django Authentication System
- **Permissions:** Django REST Framework permissions
- **Async Processing:** Celery (if needed for background tasks)

### Database
- **Database:** PostgreSQL 15+
- **ORM:** Django ORM
- **Migrations:** Django Migrations

### Supporting Services
- **File Storage:** Django storage backends (local, S3, or Azure Blob Storage)
- **Email:** Django Email backend
- **Logging:** Python logging module
- **Task Queue:** Celery with Redis (if needed)

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Employee   │  │  Supervisor  │  │   Director   │         │
│  │   Interface  │  │  Interface   │  │  Dashboard   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────┬───────────────────────────────────┘
                              │ HTTPS
┌─────────────────────────────┴───────────────────────────────────┐
│                      API Gateway / Load Balancer                  │
└─────────────────────────────┬───────────────────────────────────┘
                              │
┌─────────────────────────────┴───────────────────────────────────┐
│                     Application Layer (Django)                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Django REST Framework API Layer               │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐           │  │
│  │  │  Auth API  │ │ Template  │ │  Appraisal │           │  │
│  │  │            │ │   API     │ │   API     │           │  │
│  │  └────────────┘ └────────────┘ └────────────┘           │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Business Logic Layer (Services)              │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐           │  │
│  │  │  Scoring   │ │  Workflow  │ │  Audit     │           │  │
│  │  │  Engine    │ │  Service   │ │  Service   │           │  │
│  │  └────────────┘ └────────────┘ └────────────┘           │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────┬───────────────────────────────────┘
                              │
┌─────────────────────────────┴───────────────────────────────────┐
│                      Data Access Layer (Django ORM)              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐  │
│  │   User     │ │  Template │ │ Appraisal  │ │   Audit    │  │
│  │  Models    │ │  Models   │ │  Models    │ │   Models   │  │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘  │
└─────────────────────────────┬───────────────────────────────────┘
                              │
┌─────────────────────────────┴───────────────────────────────────┐
│                      Database Layer (PostgreSQL)                 │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐  │
│  │   users    │ │ templates  │ │ appraisals │ │   audit    │  │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Application Layers

### 1. Presentation Layer (Frontend)

**Responsibilities:**
- User interface rendering
- Form validation (client-side)
- State management
- API communication
- Authentication token management

**Key Components:**
- **Employee Portal:** Self-assessment forms, status viewing, results viewing
- **Supervisor Portal:** Assigned employees list, assessment forms, approval interface
- **Director Dashboard:** Progress monitoring, reports, user management, template management

### 2. API Layer (Django REST Framework)

**Responsibilities:**
- Request validation
- Authentication and authorization
- Request/response serialization
- API versioning
- Rate limiting

**Key Endpoints:**
- `/api/auth/` - Authentication (login, logout, token refresh)
- `/api/users/` - User management
- `/api/templates/` - Template management
- `/api/appraisals/` - Appraisal CRUD operations
- `/api/appraisals/{id}/submit/` - Submission workflow
- `/api/appraisals/{id}/return/` - Return for revision
- `/api/appraisals/{id}/approve/` - Approval workflow
- `/api/scoring/` - Scoring calculations
- `/api/reports/` - Report generation
- `/api/audit/` - Audit log access (admin only)

### 3. Business Logic Layer (Services)

**Responsibilities:**
- Scoring calculations
- Workflow state management
- Notification handling
- Report generation
- Audit logging

**Key Services:**

#### Scoring Engine Service
```python
class ScoringEngine:
    def calculate_indicator_score(rating, max_rating, weight_max)
    def calculate_section_score(indicator_scores)
    def calculate_overall_score(section_scores)
    def classify_score(overall_score)
    def validate_rating_range(rating, section)
```

#### Workflow Service
```python
class WorkflowService:
    def submit_self_assessment(appraisal_id)
    def submit_supervisor_assessment(appraisal_id)
    def return_for_revision(appraisal_id, reason)
    def approve_appraisal(appraisal_id)
    def finalize_appraisal(appraisal_id)
    def reopen_appraisal(appraisal_id, reason)
    def validate_state_transition(current_state, new_state)
```

#### Audit Service
```python
class AuditService:
    def log_event(actor, action, record, timestamp, previous_value, new_value, reason)
    def get_audit_trail(record_id)
    def get_audit_logs(filters)
```

#### Notification Service
```python
class NotificationService:
    def create_notification(user, message, type)
    def send_email_notification(user, subject, body)
    def get_user_notifications(user)
    def mark_notification_read(notification_id)
```

### 4. Data Access Layer (Django ORM)

**Responsibilities:**
- Database queries
- Relationship management
- Transaction management
- Data validation

**Key Models:**
- User, UserProfile, Department, JobRole
- AppraisalCycle, AppraisalTemplate, TemplateVersion
- Section, PerformanceIndicator, ScoringRule
- Appraisal, EmployeeRating, SupervisorRating, Comment
- CalculationResult, FinalScore
- ApprovalRecord, Notification
- AuditEvent

### 5. Database Layer (PostgreSQL)

**Responsibilities:**
- Data persistence
- ACID transactions
- Indexing
- Constraints
- Backup and recovery

## Security Architecture

### Authentication Flow

```
1. User submits credentials to /api/auth/login/
2. Django validates credentials
3. If valid, generate JWT or session token
4. Return token to client
5. Client includes token in Authorization header
6. API validates token on each request
7. If valid, process request; if invalid, return 401
```

### Authorization Model

**Role-Based Access Control (RBAC):**
- Employee: Can access own appraisals only
- Supervisor: Can access appraisals of assigned employees
- Director: Can access all appraisals and administrative functions

**Record-Level Authorization:**
- Supervisor assignments stored in database
- Server-side permission checks on every protected endpoint
- Custom Django permissions for specific actions

### Data Protection

- **Encryption:** TLS 1.3 for data in transit
- **Password Hashing:** bcrypt or Argon2
- **Secret Management:** Environment variables, no secrets in code
- **File Storage:** Private storage with signed URLs for downloads
- **Input Validation:** Server-side validation on all inputs
- **Output Encoding:** Context-aware output encoding to prevent XSS

## Database Schema Design

### Core Entities

**Users and Organization:**
- User (auth_user, custom profile extension)
- Department
- JobRole
- SupervisorAssignment

**Appraisal Configuration:**
- AppraisalCycle
- AppraisalTemplate
- TemplateVersion
- Section
- PerformanceIndicator
- ScoringRule

**Appraisal Data:**
- Appraisal
- EmployeeRating
- SupervisorRating
- Comment
- Evidence (file attachments)

**Results:**
- SectionResult
- FinalScore
- PerformanceClassification

**Workflow:**
- ApprovalRecord
- Notification

**Audit:**
- AuditEvent

See `database-schema.md` for detailed schema documentation.

## Workflow State Machine

```
┌──────────────┐
│ Not Started  │
└──────┬───────┘
       │ Employee starts
       ▼
┌──────────────┐
│    Draft     │◄──────────────────────┐
└──────┬───────┘                       │
       │ Employee submits              │ Return for revision
       ▼                               │
┌──────────────┐                       │
│ Self-Assess.  │                       │
│   Submitted  │                       │
└──────┬───────┘                       │
       │ Supervisor starts             │
       ▼                               │
┌──────────────┐                       │
│ Supervisor   │◄──────────────────────┘
│  Assessment  │
│   In Progress│
└──────┬───────┘
       │ Supervisor submits
       ▼
┌──────────────┐
│ Pending      │◄──────┐
│   Approval   │       │ Return for revision
└──────┬───────┘       │ (if configured)
       │ Director      │
       │ approves      │
       ▼               │
┌──────────────┐       │
│  Finalized   │───────┘
└──────┬───────┘
       │ Authorized reopen
       ▼
┌──────────────┐
│   Reopened   │
└──────────────┘
```

## Scoring Engine Architecture

### Calculation Flow

```
1. Retrieve appraisal with template version
2. Retrieve template configuration for that version
3. Validate all ratings are present
4. For each indicator:
   a. Calculate weighted score = (rating / max_rating) * weight_max
   b. Store indicator score
5. For each section:
   a. Sum weighted scores
   b. Store section score
6. Calculate overall score = sum(section scores)
7. Classify score according to rating bands
8. Store final score with template version reference
9. Log calculation in audit trail
```

### Deterministic Scoring

- Same input always produces same output
- Template version stored with result
- Historical results recalculable with original template
- No hidden variables or environmental dependencies

## Reporting Architecture

### Report Generation

```
1. User requests report (with filters)
2. Server validates permissions
3. Server queries database with filters
4. Server applies business logic (aggregations, calculations)
5. Server generates report document (PDF/Excel)
6. Server stores report in private storage
7. Server generates signed URL
8. Server returns URL to client
9. Client downloads report
10. Signed URL expires after TTL
```

### Report Types

**Individual Appraisal Report:**
- Employee information
- Appraisal cycle and template version
- Section scores and overall score
- Performance classification
- Employee vs supervisor rating comparison
- Comments and evidence references

**Department Summary Report:**
- Department-level statistics
- Score distribution
- Completion status
- Trend analysis (if historical data available)

**Supervisor Workload Report:**
- Assigned employees per supervisor
- Completion status per employee
- Overdue assessments

**Section D Summary Report:**
- Aggregated supervisor feedback
- Confidential individual responses excluded from general reports
- Access restricted to authorized users

## Deployment Architecture

### Development Environment
- Local development with Docker Compose
- PostgreSQL container
- Redis container (if using Celery)
- Frontend and backend running separately

### Production Environment (To be determined by DBTA)

**Option 1: Cloud Hosting**
- Container orchestration (Kubernetes or Docker Swarm)
- Managed PostgreSQL (RDS, Cloud SQL, etc.)
- Object storage for files (S3, Azure Blob, etc.)
- Load balancer for API

**Option 2: On-Premises**
- Virtual machines or physical servers
- Local PostgreSQL installation
- Local file storage
- Reverse proxy (Nginx)

### Backup Strategy
- Daily database backups
- Point-in-time recovery capability
- File storage backup
- Configuration backup
- Off-site backup storage

## Monitoring and Logging

### Application Logging
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Log aggregation (to be determined)
- Sensitive data redaction from logs

### Metrics
- Request/response times
- Error rates
- Database query performance
- User activity metrics
- Appraisal completion rates

### Health Checks
- Database connectivity
- API endpoint health
- File storage accessibility
- Service dependencies

## Scalability Considerations

### Horizontal Scaling
- Stateless API design
- Session storage in Redis or database
- Load balancer support
- Database connection pooling

### Vertical Scaling
- Optimize database queries
- Add database indexes
- Cache frequently accessed data
- Optimize report generation

### Data Archival
- Move historical data to archival storage
- Compress old records
- Maintain read-only access

## API Design Principles

### RESTful Design
- Resource-based URLs
- HTTP methods for actions (GET, POST, PUT, PATCH, DELETE)
- Standard status codes
- HATEOAS (optional)

### Versioning
- URL versioning: `/api/v1/...`
- Backward compatibility within major versions
- Deprecation policy for old versions

### Documentation
- OpenAPI/Swagger documentation
- Interactive API explorer
- Example requests and responses

## Error Handling

### Error Response Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid rating value",
    "details": {
      "field": "rating",
      "value": 6,
      "constraint": "Rating must be between 0 and 5"
    }
  }
}
```

### Error Codes
- VALIDATION_ERROR (400)
- AUTHENTICATION_ERROR (401)
- AUTHORIZATION_ERROR (403)
- NOT_FOUND (404)
- CONFLICT (409)
- SERVER_ERROR (500)

## Technology Justification

### Django + Django REST Framework
- Mature, well-documented framework
- Built-in authentication and authorization
- ORM with powerful query capabilities
- Admin interface for development
- Strong community and ecosystem

### React + Next.js
- Modern frontend framework
- Server-side rendering support
- TypeScript for type safety
- Strong ecosystem and tooling
- Good performance characteristics

### PostgreSQL
- ACID compliance
- Rich feature set (JSON, indexes, constraints)
- Strong reliability and performance
- Good support for complex queries
- Mature backup and recovery tools

### TypeScript
- Type safety reduces bugs
- Better IDE support
- Self-documenting code
- Easier refactoring

## Future Considerations

### Potential Enhancements
- Mobile app (React Native or PWA)
- Advanced analytics and dashboards
- Integration with HR systems
- Multi-language support
- Advanced reporting and BI integration

### Technical Debt Management
- Regular code reviews
- Refactoring iterations
- Dependency updates
- Security audits
- Performance tuning
