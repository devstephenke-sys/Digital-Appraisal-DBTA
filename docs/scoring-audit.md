# Scoring and Formula Audit

## Overview

This document provides a detailed audit of the scoring formulas, weights, and rating ranges extracted from the DBTA appraisal workbooks. All calculations are traceable to the original Excel workbooks.

## Rating Scales

### Section A: Key Performance Areas (80%)
- **Range:** 0-5
- **Meaning:** 0 = lowest, 5 = highest
- **Rating Descriptions:**
  - 5: Outstanding - Consistently exceeds expectations
  - 4: Very Good - Frequently exceeds expectations
  - 3: Good - Meets expected standards
  - 2: Needs Improvement - Partially meets expectations
  - 1: Unsatisfactory - Does not meet expectations
  - 0: Lowest possible rating

### Section B: Professional Competencies (15%)
- **Range:** 0-4
- **Meaning:** 0 = lowest, 4 = highest
- **Note:** Source states "Scores from 0 - 4 (O=lowest; 4=highest)" - the "O" is a typo for "0"

### Section C: DBTA Values & Work Ethics (5%)
- **Range:** 0.0-1.0
- **Meaning:** 0.0 = lowest, 1.0 = highest

### Section D: Supervisor Performance Appraisal (Employee Feedback)
- **Range:** 1-5
- **Rating Descriptions:**
  - 5: Excellent - Consistently demonstrates exemplary supervisory behaviours
  - 4: Very Good - Frequently demonstrates effective supervisory behaviours
  - 3: Good - Meets expected supervisory standards
  - 2: Needs Improvement - Requires improvement in some areas
  - 1: Unsatisfactory - Does not demonstrate expected behaviours

## Section Weights

### Confirmed Weights (All Workbooks)

| Section | Description | Weight | Status |
|---------|-------------|--------|--------|
| A | Key Performance Areas | 0.80 (80%) | ✓ Verified |
| B | Professional Competencies | 0.15 (15%) | ✓ Verified |
| C | DBTA Values & Work Ethics | 0.05 (5%) | ✓ Verified |
| **Total** | | **1.00 (100%)** | ✓ Verified |

## Formula Patterns

### Weighted Score Calculation

**General Formula:**
```
Weighted Score = (Rating / Max_Rating) * Weight_Max
```

**Section A Example:**
- Formula: `=(E6/5)*4`
- Meaning: (Supervisor Rating / 5) * 4
- Where: E6 = Supervisor Rating cell, 5 = max rating, 4 = weight maximum for that indicator

**Section B Example:**
- Formula: `=E6/4*4`
- Meaning: (Supervisor Score / 4) * 4
- Where: E6 = Supervisor Score cell, 4 = max rating, 4 = weight maximum for that competency

**Section C Example:**
- Formula: `=E19/1*1`
- Meaning: (Supervisor Score / 1) * 1
- Where: E19 = Supervisor Score cell, 1 = max rating, 1 = weight maximum for that indicator

### Section Score Calculation

**Formula:** `SUM(Weighted Score Range)`

**Examples:**
- Section A Subsection Score: `=SUM(F6:F11)`
- Section B Competency Score: `=SUM(F6:F12)`
- Section C Values Score: `=SUM(F19:F23)`

### Overall Score Calculation

The overall score is calculated in the summary sheet by summing the section scores:

```
Overall Score = Section A Score + Section B Score + Section C Score
```

The summary sheet uses cell references to pull section scores from their respective sheets:
- Section A Score: `=='SECTION A'!C12` (or similar cell reference)
- Section B Score: `=='SECTION B & C'!C12` (or similar cell reference)
- Section C Score: `=='SECTION B & C'!C24` (or similar cell reference)

## Rating Bands

Based on the summary sheet rating scale:

| Overall Score | Classification | Description |
|---------------|----------------|-------------|
| 90-100 | Outstanding | Consistently exceeds expectations |
| 80-89 | Very Good | Frequently exceeds expectations |
| 70-79 | Good | Meets expected standards |
| 60-69 | Needs Improvement | Partially meets expectations |
| Below 60 | Unsatisfactory | Does not meet expectations |

**Note:** These bands apply to the overall percentage score (0-100 scale).

## Scoring Engine Requirements

### Input Data Required
For each indicator/competency/behavioural indicator:
1. Indicator ID and description
2. Weight value
3. Employee self-rating (Section A: 0-5, Section B: 0-4, Section C: 0.0-1.0)
4. Supervisor rating (Section A: 0-5, Section B: 0-4, Section C: 0.0-1.0)
5. Comments (optional)

### Calculation Steps

1. **Validate Rating Ranges:**
   - Section A: Ensure rating is between 0 and 5
   - Section B: Ensure rating is between 0 and 4
   - Section C: Ensure rating is between 0.0 and 1.0

2. **Calculate Weighted Score per Indicator:**
   ```
   Weighted Score = (Supervisor Rating / Max_Rating) * Weight_Max
   ```

3. **Sum Section Scores:**
   ```
   Section Score = SUM(Weighted Scores for all indicators in section)
   ```

4. **Calculate Overall Score:**
   ```
   Overall Score = Section A Score + Section B Score + Section C Score
   ```

5. **Determine Classification:**
   ```
   Classification = Rating Band corresponding to Overall Score
   ```

### Validation Rules

1. **Missing Ratings:** A missing or null rating should not be treated as zero. An incomplete appraisal should not produce a valid final score.

2. **Rating Range Validation:** Ratings outside the valid range should be rejected with an error message.

3. **Weight Validation:** Section weights must sum to the expected values (A: 0.80, B: 0.15, C: 0.05).

4. **Section Completeness:** All indicators in a section must have ratings before the section score can be calculated.

### Rounding Rules

The source workbooks do not explicitly specify rounding rules. However, based on observed calculations:
- Intermediate weighted scores may produce decimal values (e.g., 2.4000000000000004)
- Section scores are sums of weighted scores
- No explicit rounding is applied in the source formulas

**Recommendation:** Store calculations with full precision and apply rounding only for display purposes. Suggest rounding to 2 decimal places for final scores.

## Template Versioning

### Why Versioning is Required

1. **Template Changes:** DBTA may update indicators, weights, or rating ranges in future appraisal cycles.
2. **Historical Accuracy:** Historical appraisals must be interpreted using the rules that applied when they were assessed.
3. **Audit Trail:** Changes to scoring rules must be tracked with approval history.

### Versioning Strategy

Each template version should include:
- Version number (e.g., 1.0, 1.1, 2.0)
- Effective date
- Approved by
- Change description
- Complete set of indicators, weights, and formulas

### Data Storage

Store the following for each appraisal:
- Template version ID used for the assessment
- Snapshot of the template configuration at the time of assessment
- Calculation results based on that specific version

## Discrepancies Requiring Review

### None Detected

The audit found no critical discrepancies in:
- Section weights (all consistent at 80%/15%/5%)
- Formula patterns (all follow the same pattern)
- Rating ranges (clearly defined)
- Section totals (all sum correctly)

### Minor Typographical Issue

Section B rating range description contains a typo: "Scores from 0 - 4 (O=lowest; 4=highest)"

**Recommendation:** Correct to "Scores from 0 - 4 (0=lowest; 4=highest)" in the digital interface, but preserve the original wording in the source audit record.

## Implementation Notes

### Supervisor Rating Determines Weighted Score

The source formulas use the **supervisor rating** for weighted score calculations, not the employee self-rating. This is consistent across all sections:

- Section A: `=(E6/5)*4` where E6 is Supervisor Rating
- Section B: `=E6/4*4` where E6 is Supervisor Score
- Section C: `=E19/1*1` where E19 is Supervisor Score

**Implication:** The final performance score is based on the supervisor's assessment, not the employee's self-assessment. The employee's self-rating is preserved for comparison and discussion purposes but does not affect the official score.

### Employee vs Supervisor Ratings

The system must maintain separate fields for:
- Employee self-rating
- Supervisor rating
- Calculated weighted score (based on supervisor rating)

Employee ratings must never be overwritten by supervisor ratings. Both values must be preserved for:
- Comparison analysis
- Self-reflection
- Performance discussions
- Trend analysis

## Section D Scoring

Section D is a separate evaluation instrument with its own scoring structure:

- **6 Assessment Areas:** Leadership & Direction (20%), Communication (20%), Coaching & Development (20%), Performance Management (15%), Culture & Teamwork (15%), Strategic Leadership (10%)
- **Total Weight:** 100 points
- **Rating Scale:** 1-5
- **Formula Pattern:** `=(Rating / 5) * Weight_Max`

**Important:** Section D scores should NOT be added to the employee's performance appraisal score. This is a separate instrument for evaluating supervisors.

## Approval Status

This audit document requires approval from DBTA before implementing the scoring engine in the digital system.

**Approved By:** _________________
**Date:** _________________
**Signature:** _________________
