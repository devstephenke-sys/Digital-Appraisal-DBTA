import openpyxl
import json
from pathlib import Path

def extract_performance_section(ws, ws_data, section_id, section_name, rating_range, start_row=1, end_row=None):
    """Extract detailed performance indicators from a section."""
    result = {
        'section_id': section_id,
        'section_name': section_name,
        'rating_range': rating_range,
        'subsections': [],
        'total_weight': 0,
        'issues': []
    }
    
    # Determine the max row to search
    max_search_row = end_row if end_row else ws.max_row
    
    # Special handling for Section C which has no subsections with %
    if section_id == 'C':
        # Find the section header row
        section_header_row = None
        for row_idx in range(start_row, max_search_row + 1):
            cell = ws.cell(row=row_idx, column=2)
            if cell.value and 'SECTION C' in str(cell.value).upper():
                section_header_row = row_idx
                break
        
        if section_header_row:
            # Create a single subsection for Section C
            subsections = [{
                'row': section_header_row,
                'title': ws.cell(row=section_header_row, column=2).value,
                'indicators': []
            }]
        else:
            subsections = []
    else:
        # Find all subsection headers (rows with % in column B)
        subsections = []
        for row_idx in range(start_row, max_search_row + 1):
            cell = ws.cell(row=row_idx, column=2)  # Column B
            if cell.value and isinstance(cell.value, str) and '%' in cell.value:
                subsections.append({
                    'row': row_idx,
                    'title': cell.value,
                    'indicators': []
                })
    
    # Extract indicators for each subsection
    for i, subsection in enumerate(subsections):
        # Find the header row (Performance Indicator, Weight, etc.)
        header_row = None
        for row_idx in range(subsection['row'], min(subsection['row'] + 10, ws.max_row + 1)):
            row_values = [str(ws.cell(row=row_idx, column=col).value or '') for col in range(1, 8)]
            if 'Performance Indicator' in row_values or 'Competency' in row_values or 'Assessment Area' in row_values or 'Behavioural Indicator' in row_values:
                header_row = row_idx
                break
        
        if not header_row:
            result['issues'].append(f"Could not find header row for subsection: {subsection['title']}")
            continue
        
        # Use fixed column positions based on observed structure
        # Column B=2: Indicator/Competency, C=3: Weight, D=4: Self Rating, E=5: Supervisor Rating, F=6: Weighted Score, G=7: Comments
        col_map = {
            'indicator': 2,
            'weight': 3,
            'self_rating': 4,
            'supervisor_rating': 5,
            'weighted_score': 6,
            'comments': 7
        }
        
        # Extract data rows until next subsection or section score
        actual_end_row = subsections[i + 1]['row'] if i + 1 < len(subsections) else (end_row if end_row else ws.max_row)
        
        for row_idx in range(header_row + 1, actual_end_row + 1):
            indicator_cell = ws.cell(row=row_idx, column=col_map['indicator'])
            
            if not indicator_cell.value or str(indicator_cell.value).strip() == '':
                continue
            
            # Skip section score rows
            if isinstance(indicator_cell.value, str) and 'score' in indicator_cell.value.lower():
                continue
            
            # Get weight
            weight = None
            weight_cell = ws.cell(row=row_idx, column=col_map['weight'])
            if weight_cell.value:
                try:
                    weight = float(weight_cell.value)
                    result['total_weight'] += weight
                except (ValueError, TypeError):
                    pass
            
            # Get formulas
            formulas = []
            for col_idx in range(1, 8):
                cell = ws.cell(row=row_idx, column=col_idx)
                if cell.data_type == 'f':
                    formulas.append({
                        'cell': cell.coordinate,
                        'formula': cell.value,
                        'value': ws_data[cell.coordinate].value
                    })
            
            subsection['indicators'].append({
                'row': row_idx,
                'indicator': str(indicator_cell.value),
                'weight': weight,
                'self_rating': ws.cell(row=row_idx, column=col_map['self_rating']).value,
                'supervisor_rating': ws.cell(row=row_idx, column=col_map['supervisor_rating']).value,
                'formulas': formulas
            })
        
        result['subsections'].append(subsection)
    
    return result

def extract_summary_section(ws, ws_data):
    """Extract summary information including rating bands."""
    result = {
        'rating_bands': [],
        'overall_weights': {},
        'employee_info': {}
    }
    
    # Extract rating bands
    for row_idx in range(1, ws.max_row + 1):
        row = ws[row_idx]
        row_values = [str(cell.value) if cell.value else '' for cell in row]
        
        # Look for rating scale table
        if any('score' in v.lower() and 'rating' in v.lower() for v in row_values):
            # Found header, extract rows below
            for next_row in range(row_idx + 1, min(row_idx + 10, ws.max_row + 1)):
                next_row_data = ws[next_row]
                score_val = next_row_data[1].value  # Column B
                rating_val = next_row_data[2].value  # Column C
                desc_val = next_row_data[3].value  # Column D
                
                if score_val and isinstance(score_val, (int, float)):
                    result['rating_bands'].append({
                        'score': score_val,
                        'rating': str(rating_val) if rating_val else '',
                        'description': str(desc_val) if desc_val else ''
                    })
    
    # Extract overall section weights from summary
    for row_idx in range(1, ws.max_row + 1):
        row = ws[row_idx]
        for cell in row:
            if cell.value and isinstance(cell.value, str) and 'SECTION A' in cell.value:
                # Look for weight in nearby cells
                for offset in range(1, 5):
                    if row_idx + offset <= ws.max_row:
                        weight_cell = ws.cell(row=row_idx + offset, column=3)  # Column C
                        if weight_cell.value and isinstance(weight_cell.value, (int, float)):
                            result['overall_weights']['A'] = float(weight_cell.value)
                            break
    
    return result

def inspect_workbook(filepath):
    """Comprehensive inspection of a single workbook."""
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
                result['sections']['A'] = extract_performance_section(
                    ws, ws_data, 'A', 'SECTION A: Key Performance Areas (80%)', '0-5'
                )
            elif 'SECTION B & C' in sheet_name.upper():
                # Section B and C are combined in one sheet
                # Find where Section C starts
                section_c_start = 1
                for row_idx in range(1, ws.max_row + 1):
                    cell = ws.cell(row=row_idx, column=2)
                    if cell.value:
                        cell_val = str(cell.value).upper()
                        if 'SECTION C' in cell_val:
                            section_c_start = row_idx
                            break
                
                # Extract both sections from the same sheet
                # For Section B, we need to extract with a custom end_row to stop before Section C
                result['sections']['B'] = extract_performance_section(
                    ws, ws_data, 'B', 'SECTION B: Professional Competencies (15%)', '0-4', start_row=1, end_row=section_c_start
                )
                result['sections']['C'] = extract_performance_section(
                    ws, ws_data, 'C', 'SECTION C: DBTA Values & Work Ethics (5%)', '0.0-1.0', start_row=section_c_start
                )
            elif 'SUMMARY' in sheet_name.upper():
                result['summary'] = extract_summary_section(ws, ws_data)
            elif 'SUPERV EVALUATION' in sheet_name.upper():
                result['section_d'] = extract_performance_section(
                    ws, ws_data, 'D', 'SECTION D: Supervisor Performance Appraisal', '1-5'
                )
        
        # Validate weights
        expected_weights = {'A': 0.80, 'B': 0.15, 'C': 0.05}
        for section, expected in expected_weights.items():
            if section in result['sections']:
                actual = result['sections'][section]['total_weight']
                if abs(actual - expected) > 0.01:
                    result['issues'].append(
                        f"Section {section} weight discrepancy: expected {expected}, calculated {actual}"
                    )
        
        return result
    except Exception as e:
        import traceback
        return {
            'filename': Path(filepath).name,
            'error': str(e),
            'traceback': traceback.format_exc()
        }

def main():
    excel_files = list(Path('.').glob('*.xlsx'))
    
    print(f"Extracting full criteria from {len(excel_files)} workbooks\n")
    
    all_results = []
    
    for filepath in sorted(excel_files):
        print(f"Processing: {filepath.name}")
        result = inspect_workbook(filepath)
        all_results.append(result)
        
        if 'error' in result:
            print(f"  ERROR: {result['error']}")
            continue
        
        for section_key, section_data in result['sections'].items():
            total_indicators = sum(len(sub['indicators']) for sub in section_data['subsections'])
            print(f"  Section {section_key}: {total_indicators} indicators, "
                  f"{len(section_data['subsections'])} subsections, "
                  f"total weight: {section_data['total_weight']:.2f}")
        
        if result['issues']:
            print(f"  Issues: {len(result['issues'])}")
            for issue in result['issues']:
                print(f"    - {issue}")
        print()
    
    # Save to JSON
    with open('full_criteria_extraction.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\nFull criteria extraction saved to full_criteria_extraction.json")

if __name__ == '__main__':
    main()
