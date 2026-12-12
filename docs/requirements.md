# Requirements Specification

## Document Information

- **Project:** Don Bosco Tech Africa (DBTA) Digital Employee Performance Appraisal System
- **Version:** 1.0
- **Date:** December 10, 2026
- **Status:** Draft

## 1. Functional Requirements

### 1.1 User Roles and Authentication

#### FR-1.1 User Role Definition
The system shall support three primary user roles:
- **Employee:** Staff members being appraised
- **Supervisor:** Managers responsible for appraising assigned employees
- **Superadmin/Director:** Administrative access for monitoring and management

#### FR-1.2 Authentication
- The system shall require secure authentication for all users
- Users shall log in using unique credentials
- Session management shall securely handle user sessions
- Authentication failures shall be logged for security monitoring

#### FR-1.3 Role-Based Access Control
- Employees shall only access their own appraisal records
- Supervisors shall only access appraisals of employees assigned to them
- The Director shall have organization-wide visibility subject to privacy rules
- Direct API requests shall not bypass permission checks

### 1.2 Appraisal Templates

#### FR-2.1 Role-Specific Templates
- The system shall support role-specific appraisal templates based on job title
- Templates shall be derived from the source Excel workbooks
- Templates shall preserve the exact wording of performance indicators

#### FR-2.2 Template Structure
Each template shall include:
- Section A: Key Performance Areas (80%, 0-5 rating scale)
- Section B: Professional Competencies (15%, 0-4 rating scale)
- Section C: DBTA Values & Work Ethics (5%, 0.0-1.0 rating scale)
- Section D: Supervisor Performance Appraisal (separate instrument)

#### FR-2.3 Template Versioning
- The system shall support template versioning
- Historical appraisals shall retain the template version used at assessment time
- Template changes shall require approval and audit logging

### 1.3 Employee Self-Assessment Workflow

#### FR-3.1 Appraisal Access
- Employees shall be able to view their assigned appraisal template
- Employees shall see their profile, role, department, evaluation period, and assigned supervisor

#### FR-3.2 Self-Rating Entry
- Employees shall enter self-ratings for Sections A, B, and C
- Ratings shall be validated against the approved rating range for each section
- Employees shall enter comments and evidence against relevant indicators

#### FR-3.3 Draft Management
- Employees shall save their appraisal as a draft
- Drafts shall be editable until submission
- Employees shall resume work on saved drafts

#### FR-3.4 Submission
- Employees shall submit their self-assessment when complete
- The system shall validate required fields before submission
- Submitted appraisals shall become read-only for the employee

#### FR-3.5 Status Visibility
- Employees shall see their appraisal status (Not Started, Draft, Submitted, etc.)
- Employees shall see relevant deadlines

### 1.4 Supervisor Assessment Workflow

#### FR-4.1 Assigned Employees View
- Supervisors shall view only employees assigned to them
- Supervisors shall see the appraisal status of each assigned employee

#### FR-4.2 Assessment Review
- Supervisors shall open submitted self-assessments
- Supervisors shall review employee ratings, comments, and evidence

#### FR-4.3 Supervisor Rating Entry
- Supervisors shall independently rate each indicator
- Supervisor ratings shall be validated against the approved rating range
- Supervisors shall enter supervisor comments and observations

#### FR-4.4 Draft Management
- Supervisors shall save their assessment as a draft
- Drafts shall be editable until submission

#### FR-4.5 Return for Revision
- Supervisors may return an appraisal to the employee for clarification
- Returns shall require a reason and be logged in the audit trail
- Returned appraisals shall become editable for the employee

#### FR-4.6 Submission
- Supervisors shall submit their assessment when complete
- The system shall calculate the final score using approved formulas

#### FR-4.7 Rating Preservation
- Employee self-ratings shall remain unchanged when supervisors enter ratings
- The system shall distinguish clearly between employee and supervisor ratings

### 1.5 Scoring Engine

#### FR-5.1 Formula Application
- The system shall apply the exact approved formulas from the source workbooks
- Weighted scores shall be calculated as: (Rating / Max_Rating) * Weight_Max
- Section scores shall be sums of weighted scores
- Overall scores shall be sums of section scores

#### FR-5.2 Rating Band Classification
- The system shall classify overall scores according to approved bands:
  - 90-100: Outstanding
  - 80-89: Very Good
  - 70-79: Good
  - 60-69: Needs Improvement
  - Below 60: Unsatisfactory

#### FR-5.3 Validation
- Missing ratings shall not be treated as zero
- Incomplete appraisals shall not produce valid final scores
- Ratings outside valid ranges shall be rejected

#### FR-5.4 Deterministic Calculation
- Scoring shall be deterministic and reproducible
- The system shall store calculation results with the template version used

### 1.6 Approval and Finalization

#### FR-6.1 Configurable Approval
- The system shall support configurable approval requirements
- Options: automatic finalization after supervisor submission, or Director approval required

#### FR-6.2 Director Review
- If configured, the Director shall review pending appraisals
- The Director shall approve or return appraisals with a reason

#### FR-6.3 Finalization
- Finalized appraisals shall become read-only
- Finalization shall be logged with timestamp and user

#### FR-6.4 Reopening
- Authorized users may reopen finalized appraisals
- Reopening shall require a reason and audit logging
- Original scores shall be preserved in the audit trail

### 1.7 Results and Feedback

#### FR-7.1 Result Release
- Employees shall view finalized results when release policy permits
- Employees shall see supervisor comments and final scores
- The system shall clearly distinguish employee vs supervisor ratings

#### FR-7.2 Development Planning
- The system shall support development planning if included in the approved workflow
- Development actions shall be linked to appraisal results

### 1.8 Section D (Supervisor Feedback)

#### FR-8.1 Separate Workflow
- Section D shall follow its own approved workflow
- Section D shall be separate from the employee's performance score

#### FR-8.2 Confidentiality
- Section D responses shall have additional confidentiality safeguards
- Access to individual responses shall be restricted to authorized users

#### FR-8.3 Timing
- Section D completion shall follow the approved timing policy
- Section D may be anonymous, confidential but attributable, or identified per DBTA policy

### 1.9 Director Dashboard

#### FR-9.1 Summary Cards
The Director dashboard shall display:
- Total employees assigned to the current appraisal cycle
- Self-assessments submitted
- Assessments awaiting supervisor scoring
- Supervisor assessments in progress
- Assessments awaiting Director approval (if applicable)
- Finalized assessments
- Overdue or incomplete assessments

#### FR-9.2 Progress Monitoring
- Appraisal progress by department
- Appraisal progress by employee role
- Appraisal progress by supervisor
- Appraisal progress by evaluation period
- Appraisal progress by status

#### FR-9.3 Performance Overview
- Final score distribution
- Overall performance classifications
- Department-level summaries
- Employee vs supervisor rating comparisons
- Indicators requiring development support

#### FR-9.4 Supervisor Workload
- Number of assigned employees per supervisor
- Assessments completed, pending, overdue, or returned per supervisor

#### FR-9.5 Actionable Work Queue
- Overdue self-assessments
- Pending supervisor scoring
- Approval requests
- Reopened assessments

#### FR-9.6 Drill-Down
- The Director shall drill down from aggregate figures to authorized records

### 1.10 User and Cycle Management

#### FR-10.1 User Management
- The Director shall create and manage user accounts
- The Director shall assign roles, departments, job titles, and supervisors
- The Director shall manage reporting relationships

#### FR-10.2 Appraisal Cycles
- The Director shall create and manage appraisal cycles
- The Director shall define evaluation periods and deadlines
- The Director shall assign templates to job roles

#### FR-10.3 Template Management
- The Director shall manage template versions
- The Director shall approve changes to scoring rules
- The Director shall view the configuration review screen

### 1.11 Reports and Exports

#### FR-11.1 Report Formats
- The system shall generate reports in PDF and Excel formats
- Reports shall include appraisal metadata (cycle, template version, status)

#### FR-11.2 Report Types
- Individual appraisal report
- Employee and supervisor rating comparison
- Section scores and final score
- Performance classification
- Department-level summaries
- Appraisal completion report
- Supervisor workload report
- Supervisor feedback summary (with confidentiality safeguards)

#### FR-11.3 Export Permissions
- Exports shall only include records the user is authorized to access
- Private evidence files shall not be publicly accessible

### 1.12 Audit Trail

#### FR-12.1 Event Logging
The system shall log significant events:
- Login and authentication events
- User creation and role changes
- Supervisor assignment changes
- Appraisal creation and submission
- Rating changes
- Comments changed after reopening
- Template, weight, and formula changes
- Assessment returns and reopenings
- Approval and finalization
- Report generation and exports

#### FR-12.2 Event Details
Each event shall capture:
- Actor
- Action
- Record affected
- Timestamp
- Previous value and new value (for relevant changes)
- Reason (where required)
- Request/correlation identifier

#### FR-12.3 Audit Log Protection
- Audit logs shall be protected against ordinary users editing or deleting them

## 2. Non-Functional Requirements

### 2.1 Security

#### NFR-1.1 Authentication
- Secure password handling
- Secure session and token management
- Rate limiting for sensitive endpoints

#### NFR-1.2 Authorization
- Server-side permission checks on every protected endpoint
- Least-privilege access
- Record-level authorization

#### NFR-1.3 Data Protection
- Input validation and output encoding
- Protection against common web vulnerabilities (OWASP Top 10)
- CSRF protection
- Safe file upload and download controls
- Private storage for supporting evidence

#### NFR-1.4 Confidentiality
- Employee performance records treated as confidential
- No cross-user access through URL/API manipulation
- Section D confidentiality safeguards
- Controlled report exports

#### NFR-1.5 Secrets Management
- No passwords, API keys, or credentials in source code
- Environment-based configuration
- Secret management for production

### 2.2 Performance

#### NFR-2.1 Response Time
- Page load time under 2 seconds for typical operations
- Form submission response under 1 second

#### NFR-2.2 Scalability
- Support for concurrent users (target: 100+ simultaneous users)
- Efficient database queries with proper indexing

#### NFR-2.3 Data Volume
- Support for historical appraisal data over multiple cycles
- Efficient data retention and archival

### 2.3 Reliability

#### NFR-3.1 Availability
- System availability target: 99.5% uptime during business hours

#### NFR-3.2 Data Integrity
- Database transactions for critical workflow transitions
- Data validation at all layers
- Regular database backups

#### NFR-3.3 Error Handling
- Meaningful error messages
- Graceful degradation
- Comprehensive logging

### 2.4 Usability

#### NFR-4.1 Accessibility
- WCAG 2.1 AA compliance
- Keyboard navigation
- Screen reader compatibility
- Accessible contrast and typography

#### NFR-4.2 Responsiveness
- Desktop and mobile support
- Responsive design for different screen sizes

#### NFR-4.3 User Experience
- Simple language for non-technical users
- Clear status labels and deadlines
- Helpful empty states and error messages
- Confirmation before irreversible actions
- Visible loading and save states

### 2.5 Maintainability

#### NFR-5.1 Code Quality
- Clear, maintainable, modular code
- Type checking and linting
- Consistent formatting
- Business logic separated from UI components

#### NFR-5.2 Testing
- Automated unit tests for scoring calculations
- Integration tests for workflow
- End-to-end tests for critical paths

#### NFR-5.3 Documentation
- Installation and deployment documentation
- User guide for employees and supervisors
- Administrator guide for the Director
- API documentation

### 2.6 Compliance

#### NFR-6.1 Data Protection
- Design for Kenya's Data Protection Act, 2019 compliance
- Data minimization
- Purpose limitation
- Access controls
- Retention rules
- Data subject rights

#### NFR-6.2 Auditability
- Comprehensive audit trail
- Tamper-evident logging
- Regulatory reporting support

## 3. Technical Constraints

### 3.1 Technology Stack

**Preferred Stack:**
- **Frontend:** React with Next.js, TypeScript
- **Backend:** Python with Django and Django REST Framework
- **Database:** PostgreSQL

**Justification:** This stack provides:
- Mature, well-documented frameworks
- Strong community support
- Built-in security features
- Scalability for institutional applications

### 3.2 Hosting Environment

**To be determined by DBTA.** Considerations:
- On-premises vs cloud hosting
- Sign-in method (SSO, local authentication, etc.)
- Notification service approval

### 3.3 Browser Support

- Modern browsers (Chrome, Firefox, Edge, Safari)
- Latest two versions of each browser

## 4. Integration Requirements

### 4.1 Email Notifications (Optional)

If approved by DBTA:
- In-app notifications for appraisal status changes
- Email notifications for:
  - Appraisal assignment
  - Submission received
  - Assessment returned for revision
  - Results released

### 4.2 File Storage

- Private file storage for evidence attachments
- Secure file upload and download
- File type and size validation

## 5. Data Retention

### 5.1 Retention Policy

**To be approved by DBTA.** Considerations:
- Appraisal record retention period
- Evidence file retention period
- Audit log retention period
- Data deletion procedures

### 5.2 Archival

- Support for data archival
- Read-only access to historical records
- Efficient storage of historical data

## 6. Decisions Requiring DBTA Approval

### 6.1 Workflow Decisions

1. Must every supervisor-submitted appraisal receive Director approval before finalization?
2. When should employees be allowed to see supervisor ratings and final results?
3. Should Section D responses be anonymous, confidential but attributable, or identified to the Director?
4. Who may reopen a submitted or finalized appraisal?

### 6.2 Data Policy Decisions

5. What are the approved retention and deletion periods for appraisal records and evidence?
6. Which users may export individual appraisal reports?

### 6.3 Scoring Decisions

7. Are the current Excel formulas and weights approved as written, or should corrections be applied?

### 6.4 Infrastructure Decisions

8. What hosting environment, sign-in method, and notification service are approved by DBTA?

## 7. Acceptance Criteria

The project is complete when all of the following are demonstrated:

1. An employee can log in and complete their assigned appraisal
2. The employee can save a draft and resume later
3. The employee can submit a self-assessment
4. The assigned supervisor can review the submitted assessment and independently cross-score it
5. Employee and supervisor ratings are stored separately
6. Approved weights and formulas calculate correct scores
7. Unresolved source formula discrepancies are documented and not silently corrected
8. The workflow prevents unauthorized editing and invalid status transitions
9. The Director can see live appraisal progress and drill down into authorized records
10. Dashboard statistics reflect actual database data
11. Section D is handled separately and confidentially
12. Reports and exports respect user permissions
13. Historical appraisals preserve the applicable template and scoring-rule versions
14. Automated tests cover key scoring, workflow, and authorization requirements
15. The project can be installed and run using documented instructions
16. No production credentials or real appraisal data are exposed in the repository
17. All unresolved policy decisions are clearly documented for DBTA approval
