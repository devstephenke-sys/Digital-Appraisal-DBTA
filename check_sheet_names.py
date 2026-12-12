import openpyxl
from pathlib import Path

filepath = Path('Assistant E-Learning.xlsx')
wb = openpyxl.load_workbook(filepath)

print(f"Sheet names in {filepath.name}:")
for sheet_name in wb.sheetnames:
    print(f"  '{sheet_name}' - B present: {'SECTION B' in sheet_name.upper()}, C present: {'C' in sheet_name.upper()}")
