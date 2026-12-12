import openpyxl
from pathlib import Path

filepath = Path('Assistant E-Learning.xlsx')
wb = openpyxl.load_workbook(filepath)

ws = wb['SECTION B & C']

print(f"Column B values in 'SECTION B & C' sheet:")
for row_idx in range(1, 30):
    cell = ws.cell(row=row_idx, column=2)
    if cell.value:
        print(f"  Row {row_idx}: '{cell.value}'")
