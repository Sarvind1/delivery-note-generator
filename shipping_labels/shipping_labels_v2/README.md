# Shipping Mark Generator V2

Template-based Excel shipping mark generator for carton labels.

## Overview

Generates shipping marks in Excel format using a clean template structure with barcodes. All data is filled into column B with specific row positions for each section.

## Template Structure

The template (`shipping_mark_template.xlsx`) has the following layout:

| Row | Cell | Content | Height | Font |
|-----|------|---------|--------|------|
| 1 | - | (Empty header) | 20pt | - |
| 2 | B2 | PO Number | 42pt | Times New Roman 24pt Bold |
| 3 | B3 | Barcode (image) | 144pt | - |
| 4 | B4 | Product Description | 73pt | Times New Roman 22pt Bold |
| 5 | - | (Empty separator) | 20pt | - |
| 6 | B6 | Legal Entity & Address | 130pt | Times New Roman 20pt Bold |
| 7 | B7 | Shipping Specifications | 134pt | Times New Roman 18pt |

## CSV Data Format

Uses the same CSV structure as the PDF generator:

```csv
company_name,address,city_state_zip,country,phone,ein,nw,gw,length,width,height,qty_per_case,carton_num,total_cartons,po_number,part_number,product_description
```

## Usage

### 1. Create Empty Template

```bash
cd shipping_labels_v2
source ../../venv/bin/activate
python3 create_template.py
```

This creates `shipping_mark_template.xlsx` with proper formatting.

### 2. Generate Single Shipping Mark

```python
from shipping_mark_generator import ShippingMarkGenerator

label_data = {
    'company_name': 'Infinite Commerce Inc',
    'address': '600 1st Ave. Ste. 330, PMB 135051',
    'city_state_zip': 'Seattle WA 98104-2246',
    'country': 'United States',
    'ein': '87-2723514',
    'nw': '10.5',
    'gw': '11.2',
    'length': '45',
    'width': '30',
    'height': '25',
    'carton_num': '1',
    'total_cartons': '10',
    'po_number': 'PO314310',
    'part_number': 'ALPI-00042',
    'product_description': 'Product description here'
}

generator = ShippingMarkGenerator(
    label_data,
    template_path='shipping_mark_template.xlsx',
    output_excel='output_mark.xlsx'
)
generator.generate_shipping_mark()
```

### 3. Batch Generate from CSV

```bash
python3 -c "
from shipping_mark_generator import ShippingMarkGenerator
ShippingMarkGenerator.batch_generate_from_csv(
    csv_file='labels_data.csv',
    template_path='shipping_mark_template.xlsx',
    output_directory='output_shipping_marks'
)
"
```

Or run the test script:

```bash
python3 test_shipping_mark.py
```

## Output

- Single file: `{part_number}_shipping_mark.xlsx`
- Batch output: One Excel file per CSV row in `output_shipping_marks/` directory
- Barcode: Generated from `part_number` field (Code128 format, 450×100px)

## Key Features

- **Empty template**: No sample data, ready for production use
- **Barcode insertion**: Part number barcode positioned in row 3
- **Clean structure**: All content in column B with proper spacing
- **Batch processing**: Generate multiple labels from CSV in one command
- **Auto-cleanup**: Temporary barcode files deleted after generation

## Dependencies

```bash
pip install openpyxl python-barcode pillow
```

Already installed in `../../venv/` if using the project virtual environment.
