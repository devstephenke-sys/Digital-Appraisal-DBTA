import openpyxl
from pathlib import Path

# Examine one workbook in detail
filepath = Path('Assistant E-Learning.xlsx')
wb = openpyxl.load_workbook(filepath, data_only=False)

print(f"Examining: {filepath.name}\n")

for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    print(f"\n{'='*80}")
    print(f"SHEET: {sheet_name}")
    print(f"{'='*80}")
    
    # Print first 30 rows with cell coordinates
    for row_idx in range(1, min(31, ws.max_row + 1)):
        row_data = []
        for col_idx in range(1, min(8, ws.max_column + 1)):
            cell = ws.cell(row=row_idx, column=col_idx)
            value = cell.value
            if value is not None:
                if cell.data_type == 'f':
                    row_data.append(f"{cell.coordinate}:={value}")
                else:
                    row_data.append(f"{cell.coordinate}:{str(value)[:40]}")
            else:
                row_data.append(f"{cell.coordinate}:")
        print(f"Row {row_idx}: {row_data}")
