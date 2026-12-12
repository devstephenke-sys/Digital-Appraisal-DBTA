# Source Workbook Inventory

## Overview

This document provides an inventory of the 12 Excel appraisal workbooks supplied by Don Bosco Tech Africa (DBTA). These workbooks serve as the source of truth for the digital appraisal system.

## Workbook Files

| # | Filename | File Size | Sheets | Status |
|---|----------|-----------|--------|--------|
| 1 | Assistant E-Learning.xlsx | 34,810 bytes | 6 | Blank template |
| 2 | Assistant E-Learning 2.xlsx | 354,313 bytes | 6 | Contains sample data (Stephen Njuguna Mwangi) |
| 3 | Communication Officer.xlsx | 34,811 bytes | 6 | Blank template |
| 4 | Driver and Logistics.xlsx | 34,690 bytes | 6 | Blank template |
| 5 | Elearning Officer.xlsx | 34,813 bytes | 6 | Blank template |
| 6 | Elearning Officer 2.xlsx | 36,210 bytes | 6 | Contains sample data (Faith Munyalo) |
| 7 | Finance Officer.xlsx | 35,282 bytes | 6 | Blank template |
| 8 | IT SUPPORT OFFICER.xlsx | 35,535 bytes | 6 | Blank template |
| 9 | MONITORING OFFICER.xlsx | 34,705 bytes | 6 | Blank template |
| 10 | OFFICE ASSISTANT.xlsx | 35,015 bytes | 6 | Blank template |
| 11 | PROJECT OFFICER.xlsx | 34,843 bytes | 6 | Blank template |
| 12 | RESEARCH OFFICER.xlsx | 34,854 bytes | 6 | Contains sample data (Ngure Githinji) |

**Note:** Files marked as "Contains sample data" include pre-filled employee information, ratings, and comments. These should not be used as production employee data without explicit authorization from DBTA.

## Sheet Structure

All workbooks contain the following 6 sheets (sheet names may vary slightly):

| Sheet Name | Purpose | Content |
|------------|---------|---------|
| ASST E-LEARNING SUMMARY SHEET | Employee information and overall summary | Employee name, department, evaluation period, year, supervisor, rating scale, overall score calculation |
| ANNUAL KPI | Suggested annual KPIs | Reference KPIs for the role (non-scored) |
| SECTION A | Key Performance Areas (80%) | Role-specific performance indicators with weights (0-5 rating scale) |
| SECTION B & C | Professional Competencies (15%) and DBTA Values (5%) | Combined sheet with Section B (0-4 rating scale) and Section C (0.0-1.0 rating scale) |
| SECTION D - SUPERVISOR | Supervisor Performance Appraisal | Employee feedback on supervisor (separate evaluation instrument) |
| SUPERV EVALUATION | Supervisor Assessment Areas | Detailed supervisor evaluation criteria (1-5 rating scale) |

**Important:** The sheet name "ASST E-LEARNING SUMMARY SHEET" is inconsistent across role-specific workbooks (it was likely copied from the Assistant E-Learning template without renaming).

## Section Structure Summary

### Section A: Key Performance Areas (80%)
- **Rating Scale:** 0-5 (0=lowest, 5=highest)
- **Structure:** Divided into subsections by performance area (e.g., "E-Learning Content Development Support (20%)")
- **Columns:** Performance Indicator, Weight, Self Rating, Supervisor Rating, Weighted Score, Comments
- **Formula Pattern:** Weighted Score = (Supervisor Rating / 5) * Weight_Max (e.g., =(E6/5)*4)

### Section B: Professional Competencies (15%)
- **Rating Scale:** 0-4 (0=lowest, 4=highest)
- **Structure:** Single subsection with 7 competencies
- **Columns:** Competency, Weight, Staff Rating, Supervisor Score, Weighted Score, Comments
- **Formula Pattern:** Weighted Score = (Supervisor Score / 4) * Weight_Max (e.g., =E6/4*4)

### Section C: DBTA Values & Work Ethics (5%)
- **Rating Scale:** 0.0-1.0 (0.0=lowest, 1=highest)
- **Structure:** Single subsection with 5 behavioural indicators
- **Columns:** Behavioural Indicator, Weight, Staff Rating, Supervisor Score, Weighted Score, Comments
- **Formula Pattern:** Weighted Score = (Supervisor Score / 1) * Weight_Max (e.g., =E19/1*1)

### Section D: Supervisor Performance Appraisal (Employee Feedback)
- **Rating Scale:** 1-5 (1=Unsatisfactory, 5=Excellent)
- **Structure:** 6 assessment areas with weights summing to 100%
- **Purpose:** Separate evaluation instrument for employees to provide feedback on their supervisors
- **Note:** This is NOT part of the employee's performance score

## Role-Specific Summary

| Role | Section A Indicators | Section B Indicators | Section C Indicators | Total Indicators |
|------|---------------------|----------------------|----------------------|------------------|
| Assistant E-Learning | 32 | 7 | 5 | 44 |
| Communication Officer | 32 | 7 | 5 | 44 |
| Driver and Logistics | 30 | 7 | 5 | 42 |
| Elearning Officer | 31 | 7 | 5 | 43 |
| Finance Officer | 39 | 7 | 5 | 51 |
| IT SUPPORT OFFICER | 41 | 7 | 5 | 53 |
| MONITORING OFFICER | 33 | 7 | 5 | 45 |
| OFFICE ASSISTANT | 35 | 7 | 5 | 47 |
| PROJECT OFFICER | 32 | 7 | 5 | 44 |
| RESEARCH OFFICER | 31 | 7 | 5 | 43 |

## Weight Validation

All workbooks have consistent section weights:
- **Section A:** 0.80 (80%) ✓
- **Section B:** 0.15 (15%) ✓
- **Section C:** 0.05 (5%) ✓
- **Total:** 1.00 (100%) ✓

## Formula Audit Summary

The source workbooks use the following formula patterns:

1. **Weighted Score Calculation:** `(Rating / Max_Rating) * Weight_Max`
   - Section A: `(Supervisor Rating / 5) * Weight_Max`
   - Section B: `(Supervisor Score / 4) * Weight_Max`
   - Section C: `(Supervisor Score / 1) * Weight_Max`

2. **Section Score:** `SUM(Weighted Score Range)`

3. **Overall Score:** References individual section scores from the respective sheets

## Inconsistencies and Issues

### Identified Issues

1. **Sheet Name Inconsistency:** The summary sheet is named "ASST E-LEARNING SUMMARY SHEET" in all workbooks, regardless of the actual role.

2. **Sample Data in Templates:** Three workbooks contain pre-filled employee data:
   - Assistant E-Learning 2.xlsx (Stephen Njuguna Mwangi)
   - Elearning Officer 2.xlsx (Faith Munyalo)
   - RESEARCH OFFICER.xlsx (Ngure Githinji)

3. **Typographical Inconsistency:** Section B rating range description states "Scores from 0 - 4 (O=lowest; 4=highest)" - the "O" appears to be a typo for "0".

### No Critical Issues Found

- All section weights are consistent across workbooks
- Formula patterns are consistent
- Rating ranges are clearly defined
- No conflicting scoring rules detected

## Recommendations

1. **Use Blank Templates:** Use the blank template versions (without "2" suffix) as the basis for template configuration.

2. **Preserve Original Wording:** Maintain the exact wording of performance indicators, competencies, and behavioural indicators from the source.

3. **Separate Section D:** Implement Section D as a separate, confidential supervisor feedback mechanism with its own workflow and access controls.

4. **Version Control:** Track template versions to ensure historical appraisals can be interpreted using the rules that applied when they were assessed.

## Next Steps

1. Review and approve the extracted criteria in `full_criteria_extraction.json`
2. Create role-specific template configurations based on the extracted data
3. Implement the scoring engine with the approved formula patterns
4. Configure the rating bands as specified in the summary sheet
