import openpyxl
import os
import sys
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def inspect_workbook(filepath):
    """Inspect a single Excel workbook and return detailed information."""
    try:
        wb = openpyxl.load_workbook(filepath, data_only=False)
        wb_data_only = openpyxl.load_workbook(filepath, data_only=True)
        
        info = {
            'filename': os.path.basename(filepath),
            'sheets': [],
            'file_size': os.path.getsize(filepath)
        }
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            ws_data = wb_data_only[sheet_name]
            
            sheet_info = {
                'name': sheet_name,
                'max_row': ws.max_row,
                'max_col': ws.max_column,
                'has_data': False,
                'sample_data': [],
                'formulas': [],
                'merged_cells': []
            }
            
            # Get sample data (first 20 rows)
            for row_idx, row in enumerate(ws.iter_rows(max_row=20), 1):
                row_data = []
                for cell in row:
                    if cell.value is not None:
                        sheet_info['has_data'] = True
                        # Store both formula and value
                        if cell.data_type == 'f':  # formula
                            sheet_info['formulas'].append({
                                'cell': cell.coordinate,
                                'formula': cell.value,
                                'value': ws_data[cell.coordinate].value
                            })
                        row_data.append(str(cell.value)[:50])
                    else:
                        row_data.append('')
                if any(row_data):
                    sheet_info['sample_data'].append(row_data)
            
            # Get merged cells
            if ws.merged_cells.ranges:
                for merged_range in ws.merged_cells.ranges:
                    sheet_info['merged_cells'].append(str(merged_range))
            
            info['sheets'].append(sheet_info)
        
        return info
    except Exception as e:
        return {'filename': os.path.basename(filepath), 'error': str(e)}

def main():
    # Get all Excel files
    excel_files = list(Path('.').glob('*.xlsx'))
    
    print(f"Found {len(excel_files)} Excel files\n")
    print("=" * 80)
    
    inventory = []
    
    for filepath in sorted(excel_files):
        print(f"\nInspecting: {filepath.name}")
        print("-" * 80)
        
        info = inspect_workbook(filepath)
        inventory.append(info)
        
        if 'error' in info:
            print(f"ERROR: {info['error']}")
            continue
        
        print(f"File size: {info['file_size']:,} bytes")
        print(f"Number of sheets: {len(info['sheets'])}")
        
        for sheet in info['sheets']:
            print(f"\n  Sheet: {sheet['name']}")
            print(f"    Dimensions: {sheet['max_row']} rows x {sheet['max_col']} columns")
            print(f"    Has data: {sheet['has_data']}")
            print(f"    Formulas found: {len(sheet['formulas'])}")
            print(f"    Merged cells: {len(sheet['merged_cells'])}")
            
            if sheet['sample_data']:
                print(f"    Sample data (first 5 rows):")
                for i, row in enumerate(sheet['sample_data'][:5], 1):
                    print(f"      Row {i}: {row[:5]}")  # Show first 5 columns
    
    # Save detailed inventory to JSON
    import json
    with open('workbook_inventory.json', 'w', encoding='utf-8') as f:
        json.dump(inventory, f, indent=2, ensure_ascii=False)
    
    print("\n" + "=" * 80)
    print(f"\nDetailed inventory saved to workbook_inventory.json")

if __name__ == '__main__':
    main()
