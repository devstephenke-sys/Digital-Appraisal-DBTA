# Database Schema

## Overview

This document describes the normalized database schema for the DBTA Digital Employee Performance Appraisal System. The schema is designed to support the appraisal workflow, preserve historical records, and maintain audit trails.

## Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   User      │──────▶│  UserProfile│──────▶│ Department  │
└─────────────┘       └─────────────┘       └─────────────┘
       │                       │
       │                       │
       ▼                       ▼
┌─────────────┐       ┌─────────────┐
│ Supervisor  │◀──────│  JobRole    │
│ Assignment  │       └─────────────┘
└─────────────┘               │
                              │
                              ▼
                     ┌─────────────┐
                     │ Appraisal   │
                     │  Template   │
                     └─────────────┘
                              │
                              │
                              ▼
                     ┌─────────────┐
                     │TemplateVers.│
                     └─────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
     ┌────────────┐  ┌────────────┐  ┌────────────┐
     │  Section   │  │  Section   │  │  Section   │
     │     A      │  │     B      │  │     C      │
     └────────────┘  └────────────┘  └────────────┘
              │               │               │
              └───────────────┼───────────────┘
                              │
                              ▼
                     ┌─────────────┐
                     │ Performance │
                     │  Indicator  │
                     └─────────────┘
                              │
                              │
                              ▼
                     ┌─────────────┐
                     │  Appraisal  │
                     └─────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
     ┌────────────┐  ┌────────────┐  ┌────────────┐
     │ Employee   │  │ Supervisor │  │   Comment  │
     │  Rating    │  │  Rating    │  │            │
     └────────────┘  └────────────┘  └────────────┘
                              │
                              ▼
                     ┌─────────────┐
                     │  FinalScore │
                     └─────────────┘
                              │
                              ▼
                     ┌─────────────┐
                     │ AuditEvent  │
                     └─────────────┘
```

## Core Tables

### 1. Users and Organization

#### `auth_user` (Django default)
```sql
-- Django's built-in User model
CREATE TABLE auth_user (
    id SERIAL PRIMARY KEY,
    username VARCHAR(150) UNIQUE NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    email VARCHAR(254),
    password VARCHAR(128) NOT NULL,
    is_staff BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    last_login TIMESTAMP,
    date_joined TIMESTAMP NOT NULL
);
```

#### `user_profile`
```sql
CREATE TABLE user_profile (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE,
    employee_id VARCHAR(50) UNIQUE,
    department_id INTEGER REFERENCES department(id),
    job_role_id INTEGER REFERENCES job_role(id),
    supervisor_id INTEGER REFERENCES auth_user(id),
    hire_date DATE,
    employment_status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_profile_department ON user_profile(department_id);
CREATE INDEX idx_user_profile_job_role ON user_profile(job_role_id);
CREATE INDEX idx_user_profile_supervisor ON user_profile(supervisor_id);
```

#### `department`
```sql
CREATE TABLE department (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `job_role`
```sql
CREATE TABLE job_role (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `supervisor_assignment`
```sql
CREATE TABLE supervisor_assignment (
    id SERIAL PRIMARY KEY,
    supervisor_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE,
    employee_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE,
    effective_date DATE NOT NULL,
    end_date DATE,
    is_primary BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(supervisor_id, employee_id, effective_date)
);

CREATE INDEX idx_supervisor_assignment_supervisor ON supervisor_assignment(supervisor_id);
CREATE INDEX idx_supervisor_assignment_employee ON supervisor_assignment(employee_id);
CREATE INDEX idx_supervisor_assignment_dates ON supervisor_assignment(effective_date, end_date);
```

### 2. Appraisal Configuration

#### `appraisal_cycle`
```sql
CREATE TABLE appraisal_cycle (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    self_assessment_deadline DATE,
    supervisor_assessment_deadline DATE,
    approval_deadline DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_by INTEGER REFERENCES auth_user(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_appraisal_cycle_dates ON appraisal_cycle(start_date, end_date);
CREATE INDEX idx_appraisal_cycle_active ON appraisal_cycle(is_active);
```

#### `appraisal_template`
```sql
CREATE TABLE appraisal_template (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    job_role_id INTEGER REFERENCES job_role(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_by INTEGER REFERENCES auth_user(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_appraisal_template_job_role ON appraisal_template(job_role_id);
CREATE INDEX idx_appraisal_template_active ON appraisal_template(is_active);
```

#### `template_version`
```sql
CREATE TABLE template_version (
    id SERIAL PRIMARY KEY,
    template_id INTEGER REFERENCES appraisal_template(id) ON DELETE CASCADE,
    version_number VARCHAR(20) NOT NULL,
    effective_date DATE NOT NULL,
    approved_by INTEGER REFERENCES auth_user(id),
    approval_date TIMESTAMP,
    change_description TEXT,
    configuration_snapshot JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(template_id, version_number)
);

CREATE INDEX idx_template_version_template ON template_version(template_id);
CREATE INDEX idx_template_version_effective ON template_version(effective_date);
CREATE INDEX idx_template_version_active ON template_version(is_active);
```

#### `section`
```sql
CREATE TABLE section (
    id SERIAL PRIMARY KEY,
    template_version_id INTEGER REFERENCES template_version(id) ON DELETE CASCADE,
    section_code VARCHAR(10) NOT NULL, -- 'A', 'B', 'C', 'D'
    section_name VARCHAR(200) NOT NULL,
    description TEXT,
    weight DECIMAL(5,4) NOT NULL, -- 0.80, 0.15, 0.05
    rating_min DECIMAL(5,2) NOT NULL,
    rating_max DECIMAL(5,2) NOT NULL,
    order_index INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_section_template_version ON section(template_version_id);
CREATE INDEX idx_section_code ON section(section_code);
```

#### `performance_indicator`
```sql
CREATE TABLE performance_indicator (
    id SERIAL PRIMARY KEY,
    section_id INTEGER REFERENCES section(id) ON DELETE CASCADE,
    parent_indicator_id INTEGER REFERENCES performance_indicator(id), -- For subsections
    indicator_text TEXT NOT NULL,
    weight DECIMAL(5,4),
    order_index INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_performance_indicator_section ON performance_indicator(section_id);
CREATE INDEX idx_performance_indicator_parent ON performance_indicator(parent_indicator_id);
```

#### `scoring_rule`
```sql
CREATE TABLE scoring_rule (
    id SERIAL PRIMARY KEY,
    section_id INTEGER REFERENCES section(id) ON DELETE CASCADE,
    rule_name VARCHAR(100) NOT NULL,
    formula TEXT NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_scoring_rule_section ON scoring_rule(section_id);
```

#### `rating_band`
```sql
CREATE TABLE rating_band (
    id SERIAL PRIMARY KEY,
    template_version_id INTEGER REFERENCES template_version(id) ON DELETE CASCADE,
    min_score DECIMAL(5,2) NOT NULL,
    max_score DECIMAL(5,2) NOT NULL,
    classification VARCHAR(50) NOT NULL,
    description TEXT,
    order_index INTEGER NOT NULL
);

CREATE INDEX idx_rating_band_template_version ON rating_band(template_version_id);
```

### 3. Appraisal Data

#### `appraisal`
```sql
CREATE TABLE appraisal (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE,
    supervisor_id INTEGER REFERENCES auth_user(id),
    cycle_id INTEGER REFERENCES appraisal_cycle(id),
    template_version_id INTEGER REFERENCES template_version(id),
    status VARCHAR(50) NOT NULL, -- enum: NOT_STARTED, DRAFT, SELF_SUBMITTED, SUPERVISOR_IN_PROGRESS, RETURNED, PENDING_APPROVAL, FINALIZED, REOPENED
    status_history JSONB,
    self_submitted_at TIMESTAMP,
    supervisor_submitted_at TIMESTAMP,
    approved_at TIMESTAMP,
    finalized_at TIMESTAMP,
    reopened_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_appraisal_employee ON appraisal(employee_id);
CREATE INDEX idx_appraisal_supervisor ON appraisal(supervisor_id);
CREATE INDEX idx_appraisal_cycle ON appraisal(cycle_id);
CREATE INDEX idx_appraisal_template_version ON appraisal(template_version_id);
CREATE INDEX idx_appraisal_status ON appraisal(status);
CREATE INDEX idx_appraisal_dates ON appraisal(self_submitted_at, supervisor_submitted_at, finalized_at);
```

#### `employee_rating`
```sql
CREATE TABLE employee_rating (
    id SERIAL PRIMARY KEY,
    appraisal_id INTEGER REFERENCES appraisal(id) ON DELETE CASCADE,
    indicator_id INTEGER REFERENCES performance_indicator(id),
    rating DECIMAL(5,2),
    comment TEXT,
    evidence_file_paths JSONB, -- Array of file paths
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(appraisal_id, indicator_id)
);

CREATE INDEX idx_employee_rating_appraisal ON employee_rating(appraisal_id);
CREATE INDEX idx_employee_rating_indicator ON employee_rating(indicator_id);
```

#### `supervisor_rating`
```sql
CREATE TABLE supervisor_rating (
    id SERIAL PRIMARY KEY,
    appraisal_id INTEGER REFERENCES appraisal(id) ON DELETE CASCADE,
    indicator_id INTEGER REFERENCES performance_indicator(id),
    rating DECIMAL(5,2),
    comment TEXT,
    observations TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(appraisal_id, indicator_id)
);

CREATE INDEX idx_supervisor_rating_appraisal ON supervisor_rating(appraisal_id);
CREATE INDEX idx_supervisor_rating_indicator ON supervisor_rating(indicator_id);
```

#### `section_result`
```sql
CREATE TABLE section_result (
    id SERIAL PRIMARY KEY,
    appraisal_id INTEGER REFERENCES appraisal(id) ON DELETE CASCADE,
    section_id INTEGER REFERENCES section(id),
    raw_score DECIMAL(10,4),
    weighted_score DECIMAL(10,4),
    max_score DECIMAL(10,4),
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(appraisal_id, section_id)
);

CREATE INDEX idx_section_result_appraisal ON section_result(appraisal_id);
CREATE INDEX idx_section_result_section ON section_result(section_id);
```

#### `final_score`
```sql
CREATE TABLE final_score (
    id SERIAL PRIMARY KEY,
    appraisal_id INTEGER REFERENCES appraisal(id) ON DELETE CASCADE,
    overall_score DECIMAL(10,4),
    classification VARCHAR(50),
    template_version_id INTEGER REFERENCES template_version(id),
    calculation_snapshot JSONB, -- Stores the exact configuration used
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(appraisal_id)
);

CREATE INDEX idx_final_score_appraisal ON final_score(appraisal_id);
CREATE INDEX idx_final_score_template_version ON final_score(template_version_id);
```

### 4. Workflow and Approval

#### `approval_record`
```sql
CREATE TABLE approval_record (
    id SERIAL PRIMARY KEY,
    appraisal_id INTEGER REFERENCES appraisal(id) ON DELETE CASCADE,
    approver_id INTEGER REFERENCES auth_user(id),
    action VARCHAR(50) NOT NULL, -- APPROVED, REJECTED, RETURNED
    decision TEXT,
    previous_status VARCHAR(50),
    new_status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_approval_record_appraisal ON approval_record(appraisal_id);
CREATE INDEX idx_approval_record_approver ON approval_record(approver_id);
```

#### `notification`
```sql
CREATE TABLE notification (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE,
    appraisal_id INTEGER REFERENCES appraisal(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_notification_user ON notification(user_id);
CREATE INDEX idx_notification_appraisal ON notification(appraisal_id);
CREATE INDEX idx_notification_read ON notification(is_read, read_at);
```

### 5. Audit Trail

#### `audit_event`
```sql
CREATE TABLE audit_event (
    id SERIAL PRIMARY KEY,
    actor_id INTEGER REFERENCES auth_user(id),
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id INTEGER,
    previous_value JSONB,
    new_value JSONB,
    reason TEXT,
    request_id VARCHAR(100),
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_event_actor ON audit_event(actor_id);
CREATE INDEX idx_audit_event_entity ON audit_event(entity_type, entity_id);
CREATE INDEX idx_audit_event_action ON audit_event(action);
CREATE INDEX idx_audit_event_created ON audit_event(created_at);
```

### 6. Section D (Supervisor Feedback)

#### `supervisor_evaluation`
```sql
CREATE TABLE supervisor_evaluation (
    id SERIAL PRIMARY KEY,
    evaluator_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE, -- Employee providing feedback
    supervisor_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE, -- Supervisor being evaluated
    cycle_id INTEGER REFERENCES appraisal_cycle(id),
    status VARCHAR(50) NOT NULL,
    submitted_at TIMESTAMP,
    is_anonymous BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_supervisor_evaluation_evaluator ON supervisor_evaluation(evaluator_id);
CREATE INDEX idx_supervisor_evaluation_supervisor ON supervisor_evaluation(supervisor_id);
CREATE INDEX idx_supervisor_evaluation_cycle ON supervisor_evaluation(cycle_id);
```

#### `supervisor_evaluation_rating`
```sql
CREATE TABLE supervisor_evaluation_rating (
    id SERIAL PRIMARY KEY,
    evaluation_id INTEGER REFERENCES supervisor_evaluation(id) ON DELETE CASCADE,
    assessment_area VARCHAR(200) NOT NULL,
    weight DECIMAL(5,4),
    rating DECIMAL(5,2),
    weighted_score DECIMAL(10,4),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_supervisor_eval_rating_evaluation ON supervisor_evaluation_rating(evaluation_id);
```

## Database Constraints

### Foreign Key Constraints
All foreign key relationships are enforced with `ON DELETE CASCADE` or `ON DELETE SET NULL` as appropriate for the entity lifecycle.

### Unique Constraints
- `(username)` in `auth_user`
- `(employee_id)` in `user_profile`
- `(code)` in `department`
- `(code)` in `job_role`
- `(supervisor_id, employee_id, effective_date)` in `supervisor_assignment`
- `(template_id, version_number)` in `template_version`
- `(appraisal_id, indicator_id)` in `employee_rating`
- `(appraisal_id, indicator_id)` in `supervisor_rating`
- `(appraisal_id, section_id)` in `section_result`
- `(appraisal_id)` in `final_score`

### Check Constraints
- Rating values must be within valid ranges for their section
- Weights must be positive
- Dates must be logical (end_date >= start_date)

## Indexes

Indexes are created on:
- Foreign key columns for join performance
- Frequently queried columns (status, dates, is_active)
- Composite indexes for common query patterns
- JSONB columns for GIN indexing (if needed)

## Data Types

### JSONB Usage
- `status_history` in `appraisal`: Array of status change events
- `configuration_snapshot` in `template_version`: Complete template configuration
- `calculation_snapshot` in `final_score`: Scoring configuration used
- `evidence_file_paths` in `employee_rating`: Array of file paths
- `previous_value` and `new_value` in `audit_event`: Flexible value storage

### Date/Time Types
- `DATE`: For dates without time (deadlines, effective dates)
- `TIMESTAMP`: For timestamps with time (created_at, updated_at)

### Numeric Types
- `DECIMAL(5,2)`: For ratings (supports 0.00-99.99)
- `DECIMAL(5,4)`: For weights (supports 0.0000-9.9999)
- `DECIMAL(10,4)`: For scores (supports 0.0000-9999.9999)

## Migration Strategy

### Django Migrations
- Use Django's built-in migration system
- Each schema change requires a migration
- Migrations are version-controlled
- Rollback capability for development

### Data Migration
- Use Django data migrations for data transformations
- Backup before major data migrations
- Test migrations on staging environment

## Backup Strategy

### Database Backups
- Daily full backups
- Point-in-time recovery using WAL (Write-Ahead Log)
- Off-site backup storage
- Backup retention policy (to be determined)

### Restore Procedure
1. Stop application
2. Restore from backup
3. Verify data integrity
4. Restart application
5. Monitor for issues

## Performance Considerations

### Query Optimization
- Use `select_related` and `prefetch_related` for related objects
- Optimize N+1 queries
- Use database indexes effectively
- Analyze slow queries with `EXPLAIN ANALYZE`

### Connection Pooling
- Use connection pooling (PgBouncer or Django's connection pool)
- Configure appropriate pool size
- Monitor connection usage

### Caching
- Cache frequently accessed data (templates, lookup tables)
- Use Redis or Django's cache framework
- Cache invalidation strategy

## Security Considerations

### Row-Level Security
- Implement server-side permission checks
- Use Django's permission framework
- Custom permissions for sensitive operations

### Data Encryption
- TLS for data in transit
- Consider encryption for sensitive fields at rest (if required)
- Encrypt file storage (if using cloud storage)

### Audit Trail
- All modifications to sensitive data logged
- Audit log append-only
- Regular audit log review

## Scaling Considerations

### Database Partitioning
- Consider partitioning large tables by date (audit_event, notification)
- Partition by cycle_id for appraisal-related tables

### Archival Strategy
- Move historical appraisals to archival tables
- Compress old records
- Maintain read-only access to archived data

### Read Replicas
- Consider read replicas for reporting queries
- Reduce load on primary database
- Improve reporting performance
