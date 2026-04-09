# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based label generator for Razor Group shipping labels. It generates PDF labels using WeasyPrint with embedded Code128 barcodes. The system produces three types of labels:
- **Label 2**: Razor Group company information with shipping details (NW, GW, measurements, carton info)
- **Label 3**: PO and PART number barcodes
- **Combined**: Both labels side-by-side on a single 8"x6" page

## Architecture

### Core Components

**`label_generator.py`** - Main module containing the `LabelGenerator` class:
- Generates HTML content with embedded CSS for precise label formatting
- Uses Code128 barcodes converted to base64 PNG images
- Three HTML generation methods: `generate_label2_html()`, `generate_label3_html()`, `generate_combined_html()`
- Single `generate_pdf()` method that accepts `label_type` parameter ('label2', 'label3', or 'combined')

**`test_labels.py`** - Test/demo script showing usage examples with full and partial data

### Label Data Structure

The `LabelGenerator` expects a dictionary with the following fields:

**Label 2 fields** (all optional, will show underscores if missing):
- `nw`: Net weight in KG
- `gw`: Gross weight in KG
- `length`, `width`, `height`: Box dimensions in CM
- `qty_case`: Quantity per case
- `carton_num`: Current carton number
- `total_cartons`: Total number of cartons

**Label 3 fields** (barcode data):
- `purchase_order`: PO number for barcode generation
- `part`: Part number for barcode generation

## Running the Code

**Generate labels directly:**
```bash
python3 label_generator.py
```
This runs the example code at the bottom of the file with sample data.

**Run tests:**
```bash
python3 test_labels.py
```
Generates all label variations (label2, label3, combined) with both full and empty data.

**Use as a module:**
```python
from label_generator import LabelGenerator

label_data = {
    "nw": "5.5",
    "gw": "6.0",
    "purchase_order": "PO371836",
    "part": "ALPI-00042"
}

generator = LabelGenerator(label_data, output_pdf='output.pdf')
generator.generate_pdf(label_type='combined')
```

## Dependencies

- **weasyprint**: HTML to PDF rendering engine
- **python-barcode**: Code128 barcode generation with ImageWriter
- **Pillow**: Image processing (required by barcode ImageWriter)

Install with:
```bash
pip install weasyprint python-barcode pillow
```

## Label Specifications

- **Label 2**: 4"x6" individual label
- **Label 3**: 4"x6" individual label
- **Combined**: 8"x6" (two 4"x6" labels side-by-side with dashed divider)
- **Barcode format**: Code128 with no text overlay, embedded as base64 PNG
- **Chinese text**: Used for labeling instructions ("正标：两面" and "侧标：两面")
