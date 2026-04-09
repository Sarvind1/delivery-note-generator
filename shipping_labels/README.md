# Shipping Label Generator

A Python-based system for generating Infinite Commerce Inc shipping labels with barcodes. Generates 4 different label types from CSV input, all in 4"×6" PDF format.

## Features

- **CSV-based batch processing** - Generate all 4 label types from a single CSV file
- **4 Label Types**:
  - **Combined**: All 4 sections in one label (legal entity, shipping specs, PO barcode, Part barcode)
  - **Label 1**: Legal entity only
  - **Label 2**: Shipping specifications only
  - **Label 3**: Part/SKU barcode with product description
- **Code128 barcodes** - High-quality scannable barcodes
- **PDF output** - Print-ready 4"×6" labels
- **Single PDF per label** - No page breaks, each label is a complete single-page PDF

## Label Layouts

### Combined Label (All 4 sections)
```
┌─────────────────────────────────┐
│  Legal entity and address       │
│  Infinite Commerce Inc          │
│  600 1st Ave. Ste. 330, ...     │
├─────────────────────────────────┤
│  N.W: ___ KG                    │
│  G.W: ___ KG                    │
│  MEASUREMENT: __*__*__ CM       │
│  QTY/CASE: ___                  │
│  Carton#___ of ___              │
│  Made in China                  │
├─────────────────────────────────┤
│  PO314310                       │
│  |||||||||||||||||||||||||||    │
├─────────────────────────────────┤
│  ALPI-00042                     │
│  |||||||||||||||||||||||||||    │
│  Product Description Here       │
└─────────────────────────────────┘
```

### Label 1 (Legal entity only)
```
┌─────────────────────────────────┐
│  Legal entity and address       │
│  Infinite Commerce Inc          │
│  600 1st Ave. Ste. 330, ...     │
│  Seattle WA 98104-2246          │
│  United States                  │
│  46-2184581                     │
│  EIN - 87-2723514               │
└─────────────────────────────────┘
```

### Label 2 (Shipping specs only)
```
┌─────────────────────────────────┐
│  N.W: ___ KG                    │
│  G.W: ___ KG                    │
│  MEASUREMENT: __*__*__ CM       │
│  QTY/CASE: ___                  │
│  Carton#___ of ___              │
│  Made in China                  │
└─────────────────────────────────┘
```

### Label 3 (Part Barcode)
```
┌─────────────────────────────────┐
│                                 │
│       ALPI-00042                │
│    |||||||||||||||||||||||      │
│   Product Description Here      │
│                                 │
└─────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.7+
- pip package manager

### Install Dependencies

```bash
pip install weasyprint python-barcode pillow
```

## Usage

### Quick Start

1. Navigate to the `shipping_labels` directory:
```bash
cd shipping_labels
```

2. Run the test script:
```bash
python3 test_shipping_labels.py
```

This will:
- Generate a single test label (`single_test_label.pdf`)
- Process the example CSV and generate all labels in `output_labels/` directory

### CSV File Format

Create a CSV file with the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `company_name` | Company legal name | Infinite Commerce Inc |
| `address` | Street address | 600 1st Ave. Ste. 330, PMB 135051 |
| `city_state_zip` | City, state, and ZIP | Seattle WA 98104-2246 |
| `country` | Country name | United States |
| `phone` | Contact phone | 46-2184581 |
| `ein` | Employer Identification Number | 87-2723514 |
| `nw` | Net weight (KG) | 10.5 |
| `gw` | Gross weight (KG) | 11.2 |
| `length` | Carton length (CM) | 45 |
| `width` | Carton width (CM) | 30 |
| `height` | Carton height (CM) | 25 |
| `qty_per_case` | Quantity per case | 24 |
| `carton_num` | Current carton number | 1 |
| `total_cartons` | Total cartons in shipment | 10 |
| `po_number` | Purchase order number | PO314310 |
| `part_number` | Part/SKU number | ALPI-00042 |
| `product_description` | Product description | Toddler & Little Kids Replacement... |

**Example CSV** (`labels_data.csv`):
```csv
company_name,address,city_state_zip,country,phone,ein,nw,gw,length,width,height,qty_per_case,carton_num,total_cartons,po_number,part_number,product_description
Infinite Commerce Inc,"600 1st Ave. Ste. 330, PMB 135051","Seattle WA 98104-2246",United States,46-2184581,87-2723514,10.5,11.2,45,30,25,24,1,10,PO314310,ALPI-00042,Toddler & Little Kids Replacement T Ball Baseball Balls - Oversized Tballs
```

### Batch Processing from CSV

```python
from shipping_label_generator import ShippingLabelGenerator

# Generate all 4 label types for each CSV row
ShippingLabelGenerator.batch_generate_from_csv(
    csv_file='labels_data.csv',
    output_directory='output_labels'
)
```

**Output:** For each CSV row, generates 4 PDFs:
- `{part_number}_combined.pdf` - All 4 sections (legal + shipping + PO barcode + Part barcode)
- `{part_number}_label1.pdf` - Legal entity only
- `{part_number}_label2.pdf` - Shipping specs only
- `{part_number}_label3.pdf` - Part barcode only

### Single Label Generation

```python
from shipping_label_generator import ShippingLabelGenerator

label_data = {
    'company_name': 'Infinite Commerce Inc',
    'address': '600 1st Ave. Ste. 330, PMB 135051',
    'city_state_zip': 'Seattle WA 98104-2246',
    'country': 'United States',
    'phone': '46-2184581',
    'ein': '87-2723514',
    'nw': '10.5',
    'gw': '11.2',
    'length': '45',
    'width': '30',
    'height': '25',
    'qty_per_case': '24',
    'carton_num': '1',
    'total_cartons': '10',
    'po_number': 'PO314310',
    'part_number': 'ALPI-00042',
    'product_description': 'Toddler & Little Kids Replacement T Ball Baseball Balls - Oversized Tballs'
}

# Generate combined label (default) - all 4 sections
generator = ShippingLabelGenerator(label_data, 'combined_label.pdf')
generator.generate_pdf()  # or generator.generate_pdf(label_type='combined')

# Generate Label 1 (legal entity only)
generator = ShippingLabelGenerator(label_data, 'label1.pdf')
generator.generate_pdf(label_type='label1')

# Generate Label 2 (shipping specs only)
generator = ShippingLabelGenerator(label_data, 'label2.pdf')
generator.generate_pdf(label_type='label2')

# Generate Label 3 (part barcode only)
generator = ShippingLabelGenerator(label_data, 'label3.pdf')
generator.generate_pdf(label_type='label3')
```

## File Structure

```
shipping_labels/
├── shipping_label_generator.py    # Main generator class
├── labels_data.csv                # Example CSV with sample data
├── test_shipping_labels.py        # Test script
├── README.md                      # This file
├── test_combined.pdf              # Test outputs
├── test_label1.pdf
├── test_label2.pdf
├── test_label3.pdf
└── output_labels/                 # Batch generated PDFs
    ├── ALPI-00042_combined.pdf
    ├── ALPI-00042_label1.pdf
    ├── ALPI-00042_label2.pdf
    ├── ALPI-00042_label3.pdf
    └── ...
```

## Technical Details

### Label Specifications
- **Size**: 4 inches × 6 inches
- **Format**: PDF
- **Barcode Type**: Code128
- **Fonts**: Arial

### HTML/CSS Generation
Labels are generated using:
- **WeasyPrint**: HTML to PDF rendering
- **python-barcode**: Barcode generation
- **Pillow**: Image processing

### Barcode Configuration
- Module width: 0.3
- Module height: 12
- Quiet zone: 2
- Text: Hidden (numbers displayed separately in larger font)

## Troubleshooting

### WeasyPrint Installation Issues

**macOS:**
```bash
brew install cairo pango gdk-pixbuf libffi
pip install weasyprint
```

**Ubuntu/Debian:**
```bash
sudo apt-get install python3-dev python3-pip python3-setuptools python3-wheel \
    python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 \
    libffi-dev shared-mime-info
pip install weasyprint
```

**Windows:**
Follow GTK installation guide: https://weasyprint.readthedocs.io/en/stable/install.html#windows

### Common Issues

**"No module named 'barcode'"**
```bash
pip install python-barcode[images]
```

**"Failed to load Cairo library"**
- Install Cairo library (see WeasyPrint installation above)

**CSV encoding errors**
- Ensure CSV is saved with UTF-8 encoding
- Check for special characters in product descriptions

## License

Internal use only - Infinite Commerce Inc

## Support

For issues or questions, contact the development team.
