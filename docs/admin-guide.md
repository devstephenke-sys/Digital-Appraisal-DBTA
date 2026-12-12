# Administrator Guide

## Director/Superadmin Guide

### Getting Started

#### Logging In

1. Open the appraisal system URL in your web browser
2. Enter your username and password
3. Click "Login"

**Note:** As Director, you have Superadmin access with organization-wide visibility.

#### Dashboard Overview

After logging in, you will see the Director's dashboard with:
- Summary cards showing appraisal progress
- Progress monitoring by department, role, and supervisor
- Performance overview charts
- Supervisor workload
- Actionable work queue
- Links to administrative functions

### Dashboard Components

#### Summary Cards

The summary cards display real-time statistics:

- **Total Employees:** Number of employees assigned to the current appraisal cycle
- **Self-Assessments Submitted:** Number of employees who have submitted
- **Awaiting Supervisor Scoring:** Number of assessments waiting for supervisor review
- **Supervisor Assessments In Progress:** Number of assessments being reviewed
- **Pending Approval:** Number of assessments awaiting Director approval (if applicable)
- **Finalized Assessments:** Number of completed assessments
- **Overdue/Incomplete:** Number of assessments past deadline or incomplete

All figures are computed from actual database records.

#### Progress Monitoring

View appraisal progress by:
- **Department:** Completion status per department
- **Employee Role:** Completion status per job role
- **Supervisor:** Completion status per supervisor
- **Evaluation Period:** Completion status per appraisal cycle
- **Appraisal Status:** Count of each status type

Use filters to narrow down the view and identify areas requiring attention.

#### Performance Overview

Subject to authorization and DBTA policy, view:
- **Final Score Distribution:** Histogram of overall scores
- **Performance Classifications:** Count of each classification (Outstanding, Very Good, Good, Needs Improvement, Unsatisfactory)
- **Department-Level Summaries:** Average scores per department
- **Employee vs Supervisor Rating Comparison:** Analysis of rating differences
- **Indicators Requiring Support:** Low-performing indicators across the organization

**Note:** Avoid misleading comparisons between different role templates or scoring versions.

#### Supervisor Workload

View:
- Number of assigned employees per supervisor
- Assessments completed per supervisor
- Assessments pending per supervisor
- Assessments overdue per supervisor
- Assessments returned per supervisor

#### Actionable Work Queue

View and take action on:
- Overdue self-assessments
- Pending supervisor scoring
- Approval requests
- Reopened assessments

Click on any item to drill down to the specific record.

### User Management

#### Creating a User

1. Go to "Users" → "Add User"
2. Enter user information:
   - Username
   - Email
   - First name
   - Last name
   - Password (or generate and send to user)
3. Select role (Employee, Supervisor, Director)
4. Click "Save"

#### Editing a User

1. Go to "Users"
2. Click on the user's name
3. Edit the required fields
4. Click "Save"

#### Assigning Roles

1. Go to "Users"
2. Click on the user's name
3. Change the role dropdown
4. Click "Save"

**Note:** Role changes are logged in the audit trail.

#### Assigning Supervisor

1. Go to "Users"
2. Click on the employee's name
3. Scroll to "Supervisor Assignment"
4. Select the supervisor from the dropdown
5. Enter effective date
6. Click "Save"

**Note:** Supervisor assignments are logged in the audit trail.

#### Deactivating a User

1. Go to "Users"
2. Click on the user's name
3. Uncheck "Active"
4. Click "Save"

**Important:** Deactivating a user does not delete their historical appraisal records.

### Department Management

#### Creating a Department

1. Go to "Departments" → "Add Department"
2. Enter department information:
   - Name
   - Code (optional)
   - Description
3. Click "Save"

#### Editing a Department

1. Go to "Departments"
2. Click on the department name
3. Edit the required fields
4. Click "Save"

### Job Role Management

#### Creating a Job Role

1. Go to "Job Roles" → "Add Job Role"
2. Enter role information:
   - Name
   - Code (optional)
   - Description
3. Click "Save"

#### Assigning Template to Job Role

1. Go to "Job Roles"
2. Click on the role name
3. Scroll to "Assigned Template"
4. Select the appropriate template
5. Click "Save"

### Appraisal Cycle Management

#### Creating an Appraisal Cycle

1. Go to "Appraisal Cycles" → "Add Cycle"
2. Enter cycle information:
   - Name (e.g., "2026 Annual Appraisal")
   - Description
   - Start date
   - End date
   - Self-assessment deadline
   - Supervisor assessment deadline
   - Approval deadline (if applicable)
3. Click "Save"

#### Editing an Appraisal Cycle

1. Go to "Appraisal Cycles"
2. Click on the cycle name
3. Edit the required fields
4. Click "Save"

**Important:** Changing deadlines affects all employees in the cycle. Consider the impact before making changes.

#### Activating/Deactivating a Cycle

1. Go to "Appraisal Cycles"
2. Click on the cycle name
3. Check or uncheck "Active"
4. Click "Save"

**Note:** Only one cycle should be active at a time for the current period.

### Template Management

#### Creating a Template

1. Go to "Templates" → "Add Template"
2. Enter template information:
   - Name (typically the job role name)
   - Description
   - Job role
3. Click "Save"

#### Creating a Template Version

1. Go to "Templates"
2. Click on the template name
3. Click "Create New Version"
4. Enter version information:
   - Version number (e.g., 1.0, 1.1, 2.0)
   - Effective date
   - Change description
5. Configure the template:
   - Add sections (A, B, C)
   - Add performance indicators
   - Set weights
   - Define rating ranges
   - Configure scoring rules
6. Click "Save Draft"
7. Review the configuration
8. Click "Approve" to activate the version

**Important:** Once a version is approved and used for appraisals, it cannot be modified. Create a new version for changes.

#### Viewing Template Configuration

1. Go to "Templates"
2. Click on the template name
3. Click on a version to view the configuration
4. Review sections, indicators, weights, and formulas

#### Reviewing Pending Changes

1. Go to "Templates"
2. Click "Pending Approval" to see draft versions
3. Review the proposed changes
4. Approve or reject the version

### Appraisal Management

#### Viewing Appraisals

1. Go to "Appraisals"
2. Use filters to find specific appraisals:
   - By employee
   - By department
   - By status
   - By cycle
3. Click on an appraisal to view details

#### Viewing an Appraisal Detail

The appraisal detail view shows:
- Employee information
- Appraisal cycle and template version
- Section A: Employee and supervisor ratings, comments
- Section B: Employee and supervisor ratings, comments
- Section C: Employee and supervisor ratings, comments
- Calculated scores
- Final score and classification
- Status history
- Audit trail

#### Approving an Appraisal

If Director approval is configured:

1. Go to "Appraisals"
2. Filter by "Pending Approval"
3. Click on an appraisal
4. Review the assessment
5. Click "Approve" or "Return for Revision"
6. If returning, enter a reason
7. Click "Confirm"

#### Reopening an Appraisal

Authorized users can reopen finalized appraisals:

1. Go to "Appraisals"
2. Click on the appraisal
3. Click "Reopen"
4. Enter a reason for reopening
5. Click "Confirm"

**Important:** Reopening requires a reason and is logged in the audit trail. Original scores are preserved.

### Reports

#### Generating Reports

1. Go to "Reports"
2. Select the report type:
   - Individual Appraisal Report
   - Department Summary Report
   - Supervisor Workload Report
   - Appraisal Completion Report
   - Section D Summary Report (confidential)
3. Apply filters as needed
4. Click "Generate"
5. Download the report (PDF or Excel)

#### Individual Appraisal Report

Includes:
- Employee information
- Appraisal cycle and template version
- Section scores and overall score
- Performance classification
- Employee vs supervisor rating comparison
- Comments and evidence references
- Submission and approval status

#### Department Summary Report

Includes:
- Department-level statistics
- Score distribution
- Completion status
- Performance classification breakdown

#### Supervisor Workload Report

Includes:
- Assigned employees per supervisor
- Completion status per employee
- Overdue assessments
- Returned assessments

#### Section D Summary Report

Includes:
- Aggregated supervisor feedback
- Confidential individual responses excluded
- Access restricted to authorized users

**Important:** Individual Section D responses are not exposed in general reports.

### Audit Trail

#### Viewing Audit Logs

1. Go to "Audit"
2. Apply filters:
   - By date range
   - By user
   - By action type
   - By entity type
3. Click "Search"

#### Audit Event Details

Each audit event shows:
- Actor (user who performed the action)
- Action (what was done)
- Entity affected (which record)
- Timestamp
- Previous value and new value (for changes)
- Reason (if provided)
- Request ID
- IP address

#### Exporting Audit Logs

1. Go to "Audit"
2. Apply filters
3. Click "Export"
4. Download the CSV file

### System Configuration

#### Configuring Approval Workflow

1. Go to "Settings" → "Workflow"
2. Configure approval options:
   - Require Director approval: Yes/No
   - Allow reopening by: Director/Supervisor/Both
3. Click "Save"

#### Configuring Notifications

1. Go to "Settings" → "Notifications"
2. Configure notification options:
   - Enable email notifications: Yes/No
   - Notification timing settings
3. Click "Save"

#### Configuring Rating Bands

1. Go to "Settings" → "Rating Bands"
2. View the current rating bands
3. To modify:
   - Create a new template version
   - Update the rating bands in the new version
   - Approve the new version

**Important:** Rating bands are tied to template versions. Historical appraisals use the rating bands from their template version.

### Best Practices

#### Review Before Approval

- Review appraisals thoroughly before approval
- Check for unusual rating patterns
- Verify calculations are correct
- Ensure comments are appropriate

#### Monitor Progress Regularly

- Check the dashboard daily during active cycles
- Follow up on overdue assessments
- Support supervisors with heavy workloads

#### Use Audit Trail Effectively

- Review audit logs periodically
- Investigate unusual activity
- Use audit logs for compliance reporting

#### Maintain Data Quality

- Ensure user profiles are accurate
- Keep supervisor assignments current
- Update templates as roles evolve

#### Security Practices

- Protect your login credentials
- Log out when not using the system
- Report suspicious activity to IT
- Do not share your account with others

### Troubleshooting

#### Dashboard Not Updating

- Refresh the page
- Check that you are viewing the current cycle
- Clear browser cache

#### Cannot Find a User

- Check the user's status (may be inactive)
- Check the department/role filters
- Verify the spelling of the name

#### Appraisal Won't Submit

- Check that all required fields are completed
- Verify ratings are within valid ranges
- Check that the deadline has not passed

#### Reports Won't Generate

- Check that you have permission for the report type
- Verify the filter criteria are valid
- Check your internet connection

### Getting Help

- **Technical Issues:** Contact IT support
- **Process Questions:** Contact HR department
- **System Questions:** Contact the system administrator
- **Security Concerns:** Contact the security team immediately
