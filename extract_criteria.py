import openpyxl
import json
from pathlib import Path

def extract_section_criteria(ws, ws_data, section_name, rating_range):
    """Extract performance indicators, weights, and formulas from a section."""
    criteria = {
        'section_name': section_name,
        'rating_range': rating_range,
        'indicators': [],
        'total_weight': 0,
        'formulas': []
    }
    
    # Find the header row
    header_row = None
    for row_idx, row in enumerate(ws.iter_rows(max_row=50), 1):
        row_values = [str(cell.value) if cell.value else '' for cell in row]
        if 'Performance Indicator' in row_values or 'Competency' in row_values or 'Assessment Area' in row_values:
            header_row = row_idx
            break
    
    if not header_row:
        return criteria
    
    # Get column indices
    header_cells = list(ws[header_row])
    indicator_col = None
    weight_col = None
    self_rating_col = None
    supervisor_rating_col = None
    weighted_score_col = None
    
    for idx, cell in enumerate(header_cells):
        if cell.value:
            val = str(cell.value).lower()
            if 'performance indicator' in val or 'competency' in val or 'assessment area' in val:
                indicator_col = idx
            elif 'weight' in val:
                weight_col = idx
            elif 'self rating' in val or 'staff rating' in val or 'rating' in val:
                if self_rating_col is None:
                    self_rating_col = idx
                elif 'supervisor' not in val:
                    self_rating_col = idx
            elif 'supervisor' in val and 'rating' in val:
                supervisor_rating_col = idx
            elif 'weighted score' in val:
                weighted_score_col = idx
    
    # Extract data rows
    for row_idx in range(header_row + 1, ws.max_row + 1):
        row = ws[row_idx]
        indicator = row[indicator_col].value if indicator_col is not None else None
        
        if not indicator or str(indicator).strip() == '':
            # Check if this is a subsection header
            for cell in row:
                if cell.value and '%' in str(cell.value):
                    break
            continue
        
        # Skip rows that look like section headers
        if isinstance(indicator, str) and ('%' in indicator or indicator.isupper()):
            continue
        
        weight = None
        if weight_col is not None and row[weight_col].value:
            try:
                weight = float(row[weight_col].value)
                criteria['total_weight'] += weight
            except (ValueError, TypeError):
                pass
        
        self_rating = row[self_rating_col].value if self_rating_col is not None else None
        supervisor_rating = row[supervisor_rating_col].value if supervisor_rating_col is not None else None
        
        # Check for formulas in this row
        row_formulas = []
        for cell in row:
            if cell.data_type == 'f':
                row_formulas.append({
                    'cell': cell.coordinate,
                    'formula': cell.value,
                    'value': ws_data[cell.coordinate].value
                })
        
        criteria['indicators'].append({
            'row': row_idx,
            'indicator': str(indicator),
            'weight': weight,
            'self_rating': self_rating,
            'supervisor_rating': supervisor_rating,
            'formulas': row_formulas
        })
        
        criteria['formulas'].extend(row_formulas)
    
    return criteria

def extract_summary_sheet(ws, ws_data):
    """Extract summary information from the summary sheet."""
    summary = {
        'employee_info': {},
        'final_scores': {},
        'rating_bands': {}
    }
    
    # Look for employee information
    for row_idx, row in enumerate(ws.iter_rows(max_row=30), 1):
        for cell in row:
            if cell.value:
                val = str(cell.value).lower()
                if 'employee name' in val:
                    if cell.col_idx < len(row) and row[cell.col_idx].value:
                        summary['employee_info']['name'] = str(row[cell.col_idx].value)
                elif 'department' in val:
                    if cell.col_idx < len(row) and row[cell.col_idx].value:
                        summary['employee_info']['department'] = str(row[cell.col_idx].value)
    
    # Look for rating bands
    for row_idx, row in enumerate(ws.iter_rows(max_row=ws.max_row), 1):
        row_values = [str(cell.value) if cell.value else '' for cell in row]
        if any('outstanding' in v.lower() for v in row_values):
            # Found rating band row
            for cell in row:
                if cell.value and isinstance(cell.value, (int, float)):
                    summary['rating_bands'][str(cell.value)] = 'Outstanding'
    
    return summary

def inspect_workbook_detailed(filepath):
    """Detailed inspection of a workbook."""
    try:
        wb = openpyxl.load_workbook(filepath, data_only=False)
        wb_data_only = openpyxl.load_workbook(filepath, data_only=True)
        
        result = {
            'filename': Path(filepath).name,
            'sections': {},
            'summary': {},
            'section_d': {},
            'issues': []
        }
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            ws_data = wb_data_only[sheet_name]
            
            if 'SECTION A' in sheet_name.upper():
                result['sections']['A'] = extract_section_criteria(
                    ws, ws_data, 'SECTION A: Key Performance Areas (80%)', '0-5'
                )
            elif 'SECTION B' in sheet_name.upper():
                result['sections']['B'] = extract_section_criteria(
                    ws, ws_data, 'SECTION B: Professional Competencies (15%)', '0-4'
                )
            elif 'SECTION C' in sheet_name.upper():
                result['sections']['C'] = extract_section_criteria(
                    ws, ws_data, 'SECTION C: DBTA Values & Work Ethics (5%)', '0.0-1.0'
                )
            elif 'SUMMARY' in sheet_name.upper():
                result['summary'] = extract_summary_sheet(ws, ws_data)
            elif 'SUPERV EVALUATION' in sheet_name.upper():
                result['section_d'] = extract_section_criteria(
                    ws, ws_data, 'SECTION D: Supervisor Performance Appraisal', '1-5'
                )
        
        # Check for weight discrepancies
        expected_weights = {'A': 0.80, 'B': 0.15, 'C': 0.05}
        for section, expected in expected_weights.items():
            if section in result['sections']:
                actual = result['sections'][section]['total_weight']
                if abs(actual - expected) > 0.01:
                    result['issues'].append(
                        f"Section {section} weight: expected {expected}, calculated {actual}"
                    )
        
        return result
    except Exception as e:
        return {'filename': Path(filepath).name, 'error': str(e)}

def main():
    excel_files = list(Path('.').glob('*.xlsx'))
    
    print(f"Extracting detailed criteria from {len(excel_files)} workbooks\n")
    
    all_results = []
    
    for filepath in sorted(excel_files):
        print(f"Processing: {filepath.name}")
        result = inspect_workbook_detailed(filepath)
        all_results.append(result)
        
        if 'error' in result:
            print(f"  ERROR: {result['error']}")
            continue
        
        for section_key, section_data in result['sections'].items():
            print(f"  Section {section_key}: {len(section_data['indicators'])} indicators, "
                  f"total weight: {section_data['total_weight']:.2f}")
        
        if result['issues']:
            print(f"  Issues: {len(result['issues'])}")
            for issue in result['issues']:
                print(f"    - {issue}")
        print()
    
    # Save to JSON
    with open('detailed_criteria.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\nDetailed criteria saved to detailed_criteria.json")

if __name__ == '__main__':
    main()
