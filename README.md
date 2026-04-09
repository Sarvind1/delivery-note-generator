# Delivery Note & Shipping Label PDF Generator

A Python-based PDF generation system for delivery notes and shipping labels using WeasyPrint. Includes AWS Lambda support for serverless PDF generation and Chinese font support for international shipping documents.

## Features

- **Delivery Notes**: Generate formatted delivery notes with order details and item listings
- **Shipping Labels**: Create shipping labels and carton marks with barcode support
- **Chinese Font Support**: Built-in support for Chinese characters (NotoSansSC font)
- **AWS Lambda Ready**: Pre-configured Lambda handler for serverless deployment
- **JSON Input**: Accept structured data directly via API or Lambda Function URL
- **Base64 Output**: Returns PDF as base64-encoded string for easy API integration

## Tech Stack

- **Python 3.12**
- **WeasyPrint**: HTML/CSS to PDF rendering
- **Pillow**: Image processing and barcode generation
- **AWS Lambda**: Serverless deployment

## Setup

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install weasyprint pillow
   ```

3. For Lambda deployment, use the pre-packaged Lambda layers in `lambda_port/` or rebuild with:
   ```bash
   cd layer-rebuild
   ./build.sh
   ```

## Usage

### Local PDF Generation
```python
from pdf_generator_weasyprint import DeliveryNotePDFGeneratorWeasy

data = {
    "non_body_data": {
        "QI type": "DN-2024-001",
        "po_no": "PO123456",
        "buyer": "John Doe"
    },
    "body_data": [
        {"item_no": 1, "sku": "SKU-001", "qty": 100}
    ]
}

generator = DeliveryNotePDFGeneratorWeasy(data)
pdf_bytes = generator.generate_pdf()
```

### AWS Lambda Invocation
```json
POST /function-url or Lambda event:
{
  "non_body_data": {
    "QI type": "DN-2024-001",
    "po_no": "PO123456",
    "buyer": "John Doe"
  },
  "body_data": [
    {"item_no": 1, "sku": "SKU-001", "qty": 100}
  ]
}

Response:
{
  "statusCode": 200,
  "body": {
    "message": "PDF generated successfully",
    "pdf_base64": "JVBERi0xLjQK...",
    "size_bytes": 45678
  }
}
```

## Project Structure

- `lambda_handler.py` - AWS Lambda entry point
- `pdf_generator_weasyprint.py` - Core PDF generation logic
- `label_generator/` - Shipping label generation module
- `lambda_port/` - Lambda-compatible Python environment with prebuilt dependencies
- `shipping_labels/` - Shipping label and carton mark generation