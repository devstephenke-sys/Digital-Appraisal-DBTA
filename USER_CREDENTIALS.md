# DBTA Comprehensive System - User Credentials

## Overview
This document contains all 22 user accounts for the DBTA Digital Appraisal System with their credentials and role assignments.

## Users Summary
- **1 Director** - Full system access
- **3 Supervisors** - Department-specific supervision
- **18 Employees** - 2 per department minimum

---

## Director

| Username | Password | Full Name | Role | Department |
|-----------|----------|-----------|------|------------|
| director | Director@123 | Director Director | Director | All Departments |

**Access:** Can view all appraisals, manage users, view analytics, finalize appraisals

---

## Supervisors

### Supervisor 1 - E-Learning, IT, Communications
| Username | Password | Full Name | Role | Department |
|-----------|----------|-----------|------|------------|
| supervisor1 | Supervisor1@123 | Jane Smith | Supervisor | E-Learning |

**Team Members (6):**
- elearning_assistant1 (E-Learning)
- elearning_officer1 (E-Learning)
- it_support1 (IT)
- it_support2 (IT)
- comm1 (Communications)
- comm2 (Communications)

### Supervisor 2 - Finance, Monitoring & Evaluation
| Username | Password | Full Name | Role | Department |
|-----------|----------|-----------|------|------------|
| supervisor2 | Supervisor2@123 | John Doe | Supervisor | Finance |

**Team Members (4):**
- finance1 (Finance)
- finance2 (Finance)
- monitoring1 (Monitoring & Evaluation)
- monitoring2 (Monitoring & Evaluation)

### Supervisor 3 - Operations, Research
| Username | Password | Full Name | Role | Department |
|-----------|----------|-----------|------|------------|
| supervisor3 | Supervisor3@123 | Mary Johnson | Supervisor | Operations |

**Team Members (8):**
- project1 (Operations - Project)
- project2 (Operations - Project)
- office1 (Operations - Office)
- office2 (Operations - Office)
- driver1 (Operations - Driver)
- driver2 (Operations - Driver)
- research1 (Research)
- research2 (Research)

---

## Employees

### E-Learning Department (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| elearning_assistant1 | elearning_assistant1@123 | James Kamau | Assistant E-Learning | supervisor1 |
| elearning_officer1 | elearning_officer1@123 | Grace Wanjiku | E-Learning Officer | supervisor1 |

### IT Department (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| it_support1 | it_support1@123 | Peter Ochieng | IT Support Officer | supervisor1 |
| it_support2 | it_support2@123 | Sarah Mwangi | IT Support Officer | supervisor1 |

### Finance Department (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| finance1 | finance1@123 | David Njoroge | Finance Officer | supervisor2 |
| finance2 | finance2@123 | Lucy Kamau | Finance Officer | supervisor2 |

### Monitoring & Evaluation Department (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| monitoring1 | monitoring1@123 | Michael Omondi | Monitoring Officer | supervisor2 |
| monitoring2 | monitoring2@123 | Hannah Wairimu | Monitoring Officer | supervisor2 |

### Operations Department (6)

#### Project Officers (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| project1 | project1@123 | Brian Kipkorir | Project Officer | supervisor3 |
| project2 | project2@123 | Esther Chebet | Project Officer | supervisor3 |

#### Office Assistants (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| office1 | office1@123 | Francis Mutua | Office Assistant | supervisor3 |
| office2 | office2@123 | Mercy Akinyi | Office Assistant | supervisor3 |

#### Drivers (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| driver1 | driver1@123 | Joseph Kiplagat | Driver and Logistics | supervisor3 |
| driver2 | driver2@123 | Naomi Jepchirchir | Driver and Logistics | supervisor3 |

### Communications Department (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| comm1 | comm1@123 | Anthony Ndungu | Communication Officer | supervisor1 |
| comm2 | comm2@123 | Patricia Wanjiru | Communication Officer | supervisor1 |

### Research Department (2)
| Username | Password | Full Name | Role | Supervisor |
|-----------|----------|-----------|------|------------|
| research1 | research1@123 | Samuel Koech | Research Officer | supervisor3 |
| research2 | research2@123 | Ruth Mumo | Research Officer | supervisor3 |

---

## Department Templates

The following appraisal templates are available for each department:

1. **E-Learning** - Consolidated template for both Assistant E-Learning and E-Learning Officer
2. **IT Support** - IT SUPPORT OFFICER.xlsx template
3. **Finance** - Finance Officer.xlsx template
4. **Monitoring & Evaluation** - MONITORING OFFICER.xlsx template
5. **Operations** - Multiple templates:
   - PROJECT OFFICER.xlsx
   - OFFICE ASSISTANT.xlsx
   - Driver and Logistics.xlsx
6. **Communications** - Communication Officer.xlsx template
7. **Research** - RESEARCH OFFICER.xlsx template

---

## Department Structure Summary

| Department | Employees | Supervisor | Template |
|------------|-----------|------------|----------|
| E-Learning | 2 | supervisor1 | Consolidated E-Learning |
| IT | 2 | supervisor1 | IT Support Officer |
| Finance | 2 | supervisor2 | Finance Officer |
| Monitoring & Evaluation | 2 | supervisor2 | Monitoring Officer |
| Operations (Project) | 2 | supervisor3 | Project Officer |
| Operations (Office) | 2 | supervisor3 | Office Assistant |
| Operations (Driver) | 2 | supervisor3 | Driver and Logistics |
| Communications | 2 | supervisor1 | Communication Officer |
| Research | 2 | supervisor3 | Research Officer |

---

## Instructions for Manual User Creation

Since the existing database has conflicts, users should be created manually through Django Admin:

1. Log in as `director` / `Director@123`
2. Go to http://localhost:8000/admin/
3. Navigate to Users section
4. Create each user with the credentials above
5. Assign appropriate Department and Job Role
6. Assign Supervisor relationship for employees

---

## Template Data

All template data has been extracted and saved in `backend/all_templates_v2.json` with:
- KPIs for each department
- Section A indicators (Key Performance Areas - 80%)
- Section B competencies (Professional Competencies - 15%)
- Section D evaluation areas (Supervisor Performance - 100%)

---

## Next Steps

1. Create all 22 users through Django Admin
2. Assign appropriate departments and job roles
3. Assign supervisor relationships
4. Create appraisals for each employee in the active cycle
5. Test login for each user
6. Test appraisal submission workflow
7. Test development plan generation

---

## Testing Checklist

- [ ] Director can log in and view all appraisals
- [ ] Each supervisor can log in and view their team
- [ ] Each employee can log in and view their appraisal
- [ ] Employee can submit self-assessment
- [ ] Supervisor can review and score
- [ ] Development plan auto-generates after finalization
- [ ] All department templates work correctly
