# Security and Privacy

## Overview

This document describes the security controls, privacy measures, and data protection practices implemented in the DBTA Digital Employee Performance Appraisal System.

## Security Architecture

### Defense in Depth

The system implements multiple layers of security controls:

1. **Network Security:** TLS encryption, firewall rules
2. **Application Security:** Authentication, authorization, input validation
3. **Data Security:** Encryption at rest, access controls, audit logging
4. **Operational Security:** Monitoring, incident response, backup procedures

## Authentication

### Password Security

- **Hashing Algorithm:** bcrypt or Argon2
- **Salt:** Unique salt per password
- **Minimum Password Length:** 12 characters
- **Password Complexity:** Require uppercase, lowercase, numbers, special characters
- **Password Expiration:** Configurable (default: 90 days)
- **Password History:** Prevent reuse of last 10 passwords
- **Account Lockout:** After 5 failed attempts (15-minute lockout)

### Session Management

- **Session Tokens:** JWT or secure session cookies
- **Session Timeout:** 30 minutes of inactivity
- **Session Storage:** Server-side sessions or encrypted JWT
- **Secure Cookie Flags:** HttpOnly, Secure, SameSite=Strict
- **Token Refresh:** Automatic refresh before expiration

### Multi-Factor Authentication (Optional)

If approved by DBTA, MFA can be implemented using:
- TOTP (Time-based One-Time Password)
- SMS-based codes
- Hardware tokens (YubiKey)

## Authorization

### Role-Based Access Control (RBAC)

**Role Definitions:**

| Role | Permissions |
|------|-------------|
| Employee | View own appraisals, complete self-assessments, view released results |
| Supervisor | View assigned employees' appraisals, complete supervisor assessments, return for revision |
| Director | All appraisals, user management, template management, reports, audit logs |

### Record-Level Authorization

- **Employee:** Can only access their own appraisal records
- **Supervisor:** Can only access appraisals of employees assigned to them
- **Director:** Can access all appraisal records

**Implementation:**
- Server-side permission checks on every protected endpoint
- Custom Django permissions for specific actions
- Query filtering based on user's authorization scope

### Permission Enforcement

```python
# Example: Supervisor can only access their assigned employees
def get_queryset(self):
    if self.request.user.role == 'SUPERVISOR':
        return Appraisal.objects.filter(
            employee__supervisor=self.request.user
        )
    elif self.request.user.role == 'DIRECTOR':
        return Appraisal.objects.all()
    else:
        return Appraisal.objects.filter(employee=self.request.user)
```

## Data Protection

### Encryption

**Data in Transit:**
- TLS 1.3 for all HTTPS connections
- Strong cipher suites
- HSTS (HTTP Strict Transport Security)
- Certificate pinning (optional)

**Data at Rest:**
- Database encryption (PostgreSQL encryption or disk encryption)
- File storage encryption (if using cloud storage)
- Backup encryption

### Access Controls

**Database Access:**
- Principle of least privilege
- Separate read/write accounts
- No direct database access from application servers
- Connection string stored in environment variables

**File Storage:**
- Private storage with signed URLs
- URL expiration (TTL: 1 hour)
- No public access to evidence files
- File type validation

**API Access:**
- API rate limiting
- IP-based restrictions (optional)
- API key authentication for external integrations (if needed)

## Input Validation

### Validation Layers

1. **Client-Side Validation:** User experience improvement
2. **Server-Side Validation:** Security enforcement
3. **Database Validation:** Final integrity check

### Validation Rules

- **Rating Ranges:** Section A (0-5), Section B (0-4), Section C (0.0-1.0)
- **Required Fields:** All ratings required before submission
- **Data Types:** Strict type checking
- **Length Limits:** Text fields with maximum lengths
- **File Uploads:** Type validation, size limits, virus scanning

### Output Encoding

- Context-aware output encoding to prevent XSS
- HTML escaping for user-generated content
- JSON encoding for API responses
- Safe template rendering (Django auto-escaping)

## Protection Against Vulnerabilities

### OWASP Top 10 Mitigation

| Vulnerability | Mitigation |
|---------------|-------------|
| Injection | Parameterized queries, ORM |
| Broken Authentication | Secure session management, MFA |
| Sensitive Data Exposure | Encryption, no secrets in code |
| XML External Entities (XXE) | Disable XML entity processing |
| Broken Access Control | Server-side permission checks |
| Security Misconfiguration | Hardened configuration, security headers |
| Cross-Site Scripting (XSS) | Output encoding, CSP |
| Insecure Deserialization | Avoid unsafe deserialization |
| Using Components with Known Vulnerabilities | Dependency updates, security audits |
| Insufficient Logging & Monitoring | Comprehensive audit logging |

### Security Headers

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), microphone=(), camera=()
```

## Confidentiality

### Data Classification

| Classification | Data Examples | Protection Level |
|----------------|---------------|-----------------|
| Public | Job roles, department names | Standard |
| Internal | Appraisal templates, scoring rules | Standard |
| Confidential | Employee appraisals, ratings, comments | High |
| Restricted | Audit logs, security events | High |

### Section D Confidentiality

Section D (Supervisor Performance Appraisal) requires additional safeguards:

- Access restricted to Director and authorized users
- Individual responses not exposed in general reports
- Option for anonymous submissions (per DBTA policy)
- Separate access logging for Section D views
- Confidentiality flag in database records

### Data Minimization

- Collect only necessary data
- Retain data only for required period
- Anonymize or delete data when retention period expires
- Purpose limitation: use data only for intended purposes

## Audit Trail

### Audit Events

The system logs the following events:

**Authentication Events:**
- Login success/failure
- Logout
- Password change
- Account lockout/unlock

**User Management Events:**
- User creation
- Role changes
- Supervisor assignment changes
- Profile updates

**Appraisal Events:**
- Appraisal creation
- Self-assessment submission
- Supervisor assessment submission
- Return for revision
- Approval/finalization
- Reopening

**Data Changes:**
- Rating changes (after reopening)
- Comment changes
- Status transitions

**Configuration Changes:**
- Template creation/updates
- Weight changes
- Formula changes
- Approval workflow changes

**Security Events:**
- Permission denials
- Suspicious activity
- Data export
- Report generation

### Audit Log Format

```json
{
  "id": 12345,
  "actor_id": 456,
  "actor_name": "John Doe",
  "action": "SUBMIT_SUPERVISOR_ASSESSMENT",
  "entity_type": "Appraisal",
  "entity_id": 789,
  "previous_value": null,
  "new_value": {"status": "SUPERVISOR_IN_PROGRESS"},
  "reason": null,
  "request_id": "req_abc123",
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "created_at": "2026-12-10T10:30:00Z"
}
```

### Audit Log Protection

- Append-only (no modifications or deletions)
- Separate database table with restricted access
- Regular backups of audit logs
- Log rotation and archival
- Tamper-evident logging (hash-based verification)

## Compliance

### Kenya Data Protection Act, 2019

The system is designed to support compliance with Kenya's Data Protection Act:

**Data Subject Rights:**
- Right to access: Employees can view their own appraisals
- Right to rectification: Appraisals can be returned for revision
- Right to erasure: Data deletion after retention period (subject to legal requirements)
- Right to restrict processing: Appraisals can be reopened and modified with authorization
- Right to data portability: Export functionality for appraisal data

**Data Protection Principles:**
- Lawfulness, fairness, and transparency
- Purpose limitation
- Data minimization
- Accuracy
- Storage limitation
- Integrity and confidentiality
- Accountability

**Implementation:**
- Privacy policy documentation
- Data processing agreements
- Consent management (if required)
- Data breach notification procedures
- Data Protection Officer designation (if required)

### Other Considerations

- **Cross-Border Data Transfer:** If using cloud storage outside Kenya, ensure adequate protection
- **Privacy Impact Assessment:** Conduct PIA before deployment
- **Legal Review:** Consult with legal counsel for compliance verification

## Secrets Management

### Secrets Storage

- **Never** commit secrets to version control
- Store secrets in environment variables
- Use secret management service in production (AWS Secrets Manager, Azure Key Vault, HashiCorp Vault)
- Encrypt secrets at rest

### Secrets Required

- Database credentials
- Secret key for Django
- Email server credentials (if using email)
- File storage credentials (if using cloud storage)
- API keys for external services (if any)

### Secrets Rotation

- Regular secret rotation (quarterly or annually)
- Automated rotation where possible
- Rotation procedures documented
- Testing after rotation

## Incident Response

### Incident Types

- Security breach (unauthorized access)
- Data breach (data exposure)
- Service disruption (availability)
- Policy violation (access abuse)

### Incident Response Process

1. **Detection:** Monitoring alerts, user reports
2. **Containment:** Isolate affected systems
3. **Investigation:** Determine scope and impact
4. **Remediation:** Address root cause
5. **Recovery:** Restore normal operations
6. **Post-Incident:** Document lessons learned

### Incident Response Team

- Security Lead
- System Administrator
- Data Protection Officer
- Legal Counsel (if needed)
- Communications (if public disclosure needed)

## Backup and Recovery

### Backup Strategy

- **Database:** Daily full backups, hourly incremental backups
- **File Storage:** Daily backups
- **Configuration:** Version-controlled
- **Code:** Version-controlled (Git)

### Backup Storage

- On-site backup storage
- Off-site backup storage (cloud or remote location)
- Backup encryption
- Backup integrity verification

### Recovery Procedures

1. **Database Recovery:** Point-in-time recovery from backups
2. **File Recovery:** Restore from backup storage
3. **System Recovery:** Rebuild from configuration backups
4. **Testing:** Regular recovery testing

### Recovery Time Objectives

- **RPO (Recovery Point Objective):** 1 hour maximum data loss
- **RTO (Recovery Time Objective):** 4 hours to restore critical services

## Monitoring

### Security Monitoring

- Failed login attempts
- Permission denials
- Unusual access patterns
- API rate limit violations
- Data export activities

### Performance Monitoring

- Response times
- Error rates
- Database query performance
- Disk usage
- Memory usage

### Alerting

- Automated alerts for security events
- Alert escalation procedures
- On-call rotation for critical alerts

## Testing

### Security Testing

- **Static Analysis:** Code scanning (Bandit, SonarQube)
- **Dynamic Analysis:** Vulnerability scanning (OWASP ZAP)
- **Penetration Testing:** Annual penetration testing
- **Dependency Scanning:** Regular vulnerability scans (Snyk, Dependabot)

### Security Testing Checklist

- [ ] Authentication bypass attempts
- [ ] Authorization bypass attempts
- [ ] SQL injection attempts
- [ ] XSS attempts
- [ ] CSRF attempts
- [ ] File upload vulnerabilities
- [ ] Rate limiting effectiveness
- [ ] Session hijacking attempts

## Deployment Security

### Secure Deployment

- Use HTTPS only (no HTTP)
- Secure configuration management
- Automated deployment with validation
- Post-deployment security checks
- Rollback capability

### Infrastructure Security

- Regular OS patching
- Firewall configuration
- Network segmentation
- Intrusion detection/prevention (if available)

## User Education

### Security Awareness Training

- Phishing awareness
- Password security
- Data handling procedures
- Incident reporting

### User Documentation

- Security best practices guide
- Password management guide
- Data handling procedures
- Incident reporting procedures

## Review and Updates

### Regular Security Reviews

- Quarterly security reviews
- Annual penetration testing
- Regular compliance audits
- Policy updates as needed

### Document Maintenance

- This document updated quarterly
- Security policies reviewed annually
- Incident response procedures tested annually

## Approval

**Approved By:** _________________
**Date:** _________________
**Next Review Date:** _________________
