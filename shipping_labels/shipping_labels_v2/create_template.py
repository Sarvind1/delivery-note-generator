"""
Create empty Shipping Mark template
"""

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

# Create a new workbook
wb = Workbook()
ws = wb.active
ws.title = 'data'

# Set column widths
ws.column_dimensions['A'].width = 9.0
ws.column_dimensions['B'].width = 72.1640625

# Set row heights
ws.row_dimensions[1].height = 20.0
ws.row_dimensions[2].height = 42.0   # PO number
ws.row_dimensions[3].height = 144.0  # Barcode space
ws.row_dimensions[4].height = 73.0   # Product description
ws.row_dimensions[5].height = 20.0   # Separator
ws.row_dimensions[6].height = 130.0  # Legal entity
ws.row_dimensions[7].height = 134.0  # Shipping specs

# Cell B2: PO Number
ws['B2'].font = Font(name='Times New Roman', size=24, bold=True)
ws['B2'].alignment = Alignment(horizontal='center', vertical='center')

# Cell B4: Product Description
ws['B4'].font = Font(name='Times New Roman', size=22, bold=True)
ws['B4'].alignment = Alignment(horizontal='center', vertical='top', wrap_text=True)

# Cell B6: Legal Entity & Address
ws['B6'].font = Font(name='Times New Roman', size=20, bold=True)
ws['B6'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

# Cell B7: Shipping Specifications
ws['B7'].font = Font(name='Times New Roman', size=18, bold=False)
ws['B7'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

# Save the empty template
wb.save('shipping_mark_template.xlsx')
print("Empty template created: shipping_mark_template.xlsx")
