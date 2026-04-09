# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains four Python-based document generation systems:

1. **Shipping Label Generator** (`shipping_labels/`) - Infinite Commerce Inc shipping labels with PDF/Excel output and CSV batch processing
2. **Label Generator** (`label_generator/`) - Razor Group shipping labels with barcodes (PDF only)
3. **Delivery Note Generator** (root directory) - Chinese delivery notes (送货单) for supplier shipments with AWS Lambda deployment (PDF only)
4. **Excel Label Generator** (`shipping_labels/shipping_labels_excel/`) - Template-based Excel carton labels with barcode insertion

PDF systems use WeasyPrint with HTML/CSS templates. Excel system uses openpyxl with pre-formatted templates. All systems embed Code128 barcodes.

## Architecture

### 1. Shipping Label Generator (`shipping_labels/`)

**`shipping_label_generator.py`** - Generates Infinite Commerce Inc shipping labels:
- Four label types: Combined (4"×6"), Label 1 (4"×3"), Label 2 (4"×3"), Label 3 (4"×3")
- HTML generation methods: `generate_combined_html()`, `generate_label1_html()`, `generate_label2_html()`, `generate_label3_html()`
- Single `generate_pdf()` method with `label_type` parameter ('combined', 'label1', 'label2', or 'label3')
- CSV batch processing: `batch_generate_from_csv()` generates all 4 label types per CSV row

**Label Data Structure (CSV columns):**
- Company: `company_name`, `address`, `city_state_zip`, `country`, `phone`, `ein`
- Shipping: `nw`, `gw`, `length`, `width`, `height`, `qty_per_case`, `carton_num`, `total_cartons`
- Barcodes: `po_number`, `part_number`, `product_description`

**Label Specifications:**
- **Combined**: 4"×6" with all 4 sections (legal entity, shipping specs, PO number text, Part barcode)
- **Label 1**: 4"×3" legal entity only (centered, large fonts)
- **Label 2**: 4"×3" shipping specs only (centered, large fonts)
- **Label 3**: 4"×3" part barcode with description

**Important Notes:**
- Combined label: PO section has NO barcode (text only), Part section has barcode
- Separate labels use larger fonts and vertical centering to fill 4"×3" space
- Batch processing generates 4 PDFs per CSV row: `{part_number}_combined.pdf`, `{part_number}_label1.pdf`, etc.

### 2. Excel Label Generator (`shipping_labels/shipping_labels_excel/`)

**`excel_label_generator.py`** - Generates Excel-based carton labels using templates:
- Template-driven approach: loads Excel template, fills cells, inserts barcode images
- Uses openpyxl for Excel manipulation
- Single sheet processing: '正唛' (main label) tab
- Barcode inserted as image object between PO number and product description

**Template Structure (`carton_labels_template.xlsx`):**
- **Cell A1**: Legal entity section (height: 134pt, Arial 20pt bold)
  - Company name, address, city/state/zip, country, EIN
- **Cell A2**: Shipping specifications (height: 134pt, Arial 18pt)
  - N.W, G.W, measurements (L×W×H), carton count, "Made in China"
- **Cell A3**: PO number (height: 60pt, Calibri 36pt bold, center-aligned)
  - Barcode image anchored here (300×60px)
- **Cell A4**: Product description (height: 192pt)

**CSV Data Mapping:**
Uses same CSV structure as PDF generator (`labels_data.csv`):
- Company: `company_name`, `address`, `city_state_zip`, `country`, `ein`
- Shipping: `nw`, `gw`, `length`, `width`, `height`, `carton_num`, `total_cartons`
- Product: `po_number`, `part_number`, `product_description`

**Important Notes:**
- Template images are cleared before inserting new barcode to prevent duplicates
- Barcode generated from `part_number` field (not PO number)
- Barcode saved as temporary PNG, inserted into Excel, then deleted
- Output files named: `{part_number}_label.xlsx`

### 3. Label Generator (Razor Group) (`label_generator/`)

**`label_generator.py`** - Generates Razor Group shipping labels:
- Three label types: Label 2 (company info), Label 3 (PO/PART barcodes), Combined (both side-by-side)
- HTML generation methods: `generate_label2_html()`, `generate_label3_html()`, `generate_combined_html()`
- Single `generate_pdf()` method with `label_type` parameter ('label2', 'label3', or 'combined')

**Label Data Structure:**
- Label 2 fields (optional): `nw`, `gw`, `length`, `width`, `height`, `qty_case`, `carton_num`, `total_cartons`
- Label 3 fields: `purchase_order`, `part`

**Label Specifications:**
- Label 2/3: 4"x6" individual
- Combined: 8"x6" (two labels side-by-side with dashed divider)

### 4. Delivery Note Generator (root directory)

**`pdf_generator_weasyprint.py`** - Main generator class `DeliveryNotePDFGeneratorWeasy`:
- Generates Chinese delivery notes (送货单) with bilingual headers
- Dynamic orientation: landscape (≤7 items) or portrait (8+ items)
- Header barcode: INBSHIP number with 'P' prefix
- Optional IC PO barcode in footer (see `pdf_generator_weasyprint_temp.py`)

**`lambda_handler.py`** - AWS Lambda handler:
- Accepts JSON input via Lambda Function URL
- Returns base64-encoded PDF
- Includes font configuration for Chinese text rendering

**`call_lambda.py` / `call_lambda_v2.py`** - Lambda invocation scripts for testing

**`test_local_generation.py`** - Local PDF generation testing

**Delivery Note Data Structure:**

Header fields (`non_body_data`):
- `QI type`: Quality inspection type
- `po_no`: Purchase order number
- `ic_po_no`: IC purchase order (optional, generates barcode in footer)
- `buyer`, `supplier`: Company names
- `delivery_date`: Pickup date
- `inbship_no`: Inbound shipment number (generates main barcode)
- `batch_no`: Batch number
- `ship_from`: Supplier address
- `contact_person`, `contact_phone`: Receiver contact info
- `delivery_address`: Delivery location
- `page_current`, `page_total`: Pagination

Body fields (`body_data` - list of items):
- `item_no`, `sku`: Item identification
- `qty`, `qty_per_carton`, `cartons`: Quantities
- `qc_result`, `test_result`: Quality control status
- `length`, `width`, `height`: Carton dimensions (CM)
- `ctn_weight`: Carton weight (KG)
- `total_cbm`, `total_weight`: Calculated totals
- `remark`: Additional notes
- `tail_carton_qty`: Adds +1 to total cartons if present

## Running the Code

### Shipping Label Generator (PDF)

**Using virtual environment (recommended):**
```bash
cd shipping_labels
../venv/bin/python3 test_shipping_labels.py
```

**Batch generation from CSV:**
```bash
cd shipping_labels
../venv/bin/python3 -c "
from shipping_label_generator import ShippingLabelGenerator
ShippingLabelGenerator.batch_generate_from_csv('labels_data.csv', 'output_labels')
"
```

**As module:**
```python
from shipping_label_generator import ShippingLabelGenerator

# Single label generation
generator = ShippingLabelGenerator(label_data, 'output.pdf')
generator.generate_pdf(label_type='combined')  # or 'label1', 'label2', 'label3'

# Batch from CSV (generates 4 PDFs per row)
ShippingLabelGenerator.batch_generate_from_csv('labels_data.csv', 'output_directory')
```

### Excel Label Generator

**Using virtual environment (recommended):**
```bash
cd shipping_labels/shipping_labels_excel
source ../../venv/bin/activate
python3 test_excel_generator.py
```

**Batch generation from CSV:**
```bash
cd shipping_labels/shipping_labels_excel
source ../../venv/bin/activate
python3 -c "
from excel_label_generator import ExcelLabelGenerator
ExcelLabelGenerator.batch_generate_from_csv(
    csv_file='labels_data.csv',
    template_path='carton_labels_template.xlsx',
    output_directory='output_excel_labels',
    sheet_name='正唛'
)
"
```

**As module:**
```python
from excel_label_generator import ExcelLabelGenerator

# Single label generation
generator = ExcelLabelGenerator(
    label_data,
    template_path='carton_labels_template.xlsx',
    output_excel='output.xlsx'
)
generator.generate_excel_label(sheet_name='正唛')

# Batch from CSV
ExcelLabelGenerator.batch_generate_from_csv('labels_data.csv', 'carton_labels_template.xlsx', 'output_directory')
```

### Label Generator (Razor Group)
```bash
# Direct generation
cd label_generator
python3 label_generator.py

# Run tests
python3 test_labels.py

# As module
from label_generator import LabelGenerator
generator = LabelGenerator(label_data, output_pdf='output.pdf')
generator.generate_pdf(label_type='combined')
```

### Delivery Note Generator

**Local testing:**
```bash
python3 test_local_generation.py
```

**Lambda invocation:**
```bash
python3 call_lambda.py      # Basic invocation
python3 call_lambda_v2.py    # Alternative version
```

**As module:**
```python
from pdf_generator_weasyprint import DeliveryNotePDFGeneratorWeasy

non_body_data = {
    "QI type": "DN-2024-001",
    "po_no": "PO123456",
    "ic_po_no": "ICPO654321",  # Optional
    "buyer": "John Doe",
    "inbship_no": "SHIP001",
    # ... other header fields
}

body_data = [
    {
        "item_no": 1,
        "sku": "SKU-001",
        "qty": 100,
        # ... other item fields
    }
]

generator = DeliveryNotePDFGeneratorWeasy(
    non_body_data=non_body_data,
    body_data=body_data,
    output_pdf='delivery_note.pdf'
)
generator.generate_pdf()
```

## Dependencies

**PDF generators require:**
```bash
pip install weasyprint python-barcode pillow
```

**Excel generator requires (in addition to above):**
```bash
pip install openpyxl
```

**Virtual environment (already set up at root):**
```bash
# Activate if needed
source venv/bin/activate

# Or use directly without activation
venv/bin/python3 script.py
```

## Important Notes

### Font Configuration for Lambda
The delivery note generator requires Chinese font support. In Lambda:
- Fonts stored in `/opt/fonts/NotoSansSC-Regular.ttf`
- Environment variables: `FONTCONFIG_FILE=/tmp/fonts.conf`, `FONTCONFIG_PATH=/opt/fonts`
- Font cache: `/tmp/fontconfig-cache`

### Table Overflow Prevention
When modifying delivery note tables:
- Use smaller font sizes (7-8pt) for items table to prevent horizontal overflow
- Apply `table-layout: fixed` sparingly as it can cause layout issues
- SKU column may need text wrapping: `word-wrap: break-word; overflow-wrap: break-word`

### IC PO Barcode Feature
`pdf_generator_weasyprint_temp.py` includes experimental IC PO barcode in footer:
- Positioned horizontally aligned with contact info
- 300px × 120px barcode size
- Only displays if `ic_po_no` field is provided

### Shipping Label CSS Sizing Considerations
When modifying shipping label layouts:
- Combined label must remain 4"×6" (all 4 sections)
- Separate labels are 4"×3" with content vertically centered using `justify-content: center`
- Label 1 & 2 use larger fonts (14-16pt) and spacing to fill 4"×3" space
- Label 3 uses compact padding for barcode display
- **Do not use `size: auto`** - WeasyPrint requires fixed dimensions for proper page sizing

### Excel Template Modification Guidelines
When modifying Excel label templates:
- Always clear existing images with `ws._images = []` before inserting new barcodes to prevent duplicates
- Barcode must be saved to temporary file before insertion, then deleted after workbook save
- Cell style objects are immutable - use `Alignment(...)` to create new alignment instead of modifying existing
- Row height in points: A1=134, A2=134, A3=60, A4=192 (optimized for 4"×6" label printing)
- Barcode size: 300×60px fits within single column width (63.66 char width ≈ 475px)
- Use `anchor = 'A3'` for simple top-left anchoring (avoid AnchorMarker unless offsets needed)

## Key Development Principles

- **Virtual environment usage**: Always use `venv/bin/python3` for consistency with dependencies
- **File editing over creation**: Prefer editing existing files rather than creating new ones
- **CSV structure**: Shipping labels CSV must include all required columns for batch processing
- **Barcode generation**: All barcodes use Code128 format via `python-barcode` library
- **Testing**: Run test scripts after modifications to verify PDF generation
