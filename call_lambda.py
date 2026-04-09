#!/usr/bin/env python3
"""
Call AWS Lambda function to generate delivery note PDFs
No AWS credentials needed - uses public Lambda function URL
"""

import requests
import json
import base64

# Lambda function URL (no IAM auth required)
LAMBDA_URL = "https://dszi3cj2y6eigwv4ydigpyw4u40wkdrq.lambda-url.eu-central-1.on.aws/"

def generate_delivery_note_pdf(non_body_data, body_data, output_file="delivery_note.pdf"):
    """
    Generate a delivery note PDF by calling the Lambda function.

    Args:
        non_body_data (dict): Header information (supplier, delivery date, etc.)
        body_data (list): List of line items
        output_file (str): Path where to save the generated PDF

    Returns:
        dict: Response from Lambda including success status and file size
    """
    # Prepare the payload
    payload = {
        "non_body_data": non_body_data,
        "body_data": body_data
    }

    print(f"🚀 Calling Lambda function...")

    # Call Lambda function
    response = requests.post(
        LAMBDA_URL,
        json=payload,
        headers={"Content-Type": "application/json"}
    )

    # Check if request was successful
    if response.status_code != 200:
        raise Exception(f"Lambda invocation failed: {response.status_code} - {response.text}")

    # Parse response
    result = response.json()

    # Check if we got a direct response or Lambda format
    if "statusCode" in result:
        # Lambda format response
        if result.get("statusCode") == 200:
            body = json.loads(result["body"])
        else:
            error_body = json.loads(result["body"])
            raise Exception(f"PDF generation failed: {error_body.get('error')}")
    else:
        # Direct response
        body = result

    # Decode and save PDF
    if "pdf_base64" in body:
        pdf_base64 = body["pdf_base64"]
        pdf_bytes = base64.b64decode(pdf_base64)

        # Save to file
        with open(output_file, "wb") as f:
            f.write(pdf_bytes)

        print(f"✅ PDF generated successfully!")
        print(f"📄 File: {output_file}")
        print(f"📊 Size: {body['size_bytes']:,} bytes")

        return {
            "success": True,
            "file_path": output_file,
            "size_bytes": body["size_bytes"]
        }
    else:
        error_body = json.loads(result["body"])
        raise Exception(f"PDF generation failed: {error_body.get('error')}")


def generate_multiple_pdfs(orders):
    """
    Generate PDFs for multiple orders

    Args:
        orders (list): List of orders, each with 'header', 'items', and 'po_no'

    Returns:
        list: Results for each order
    """
    results = []
    for i, order in enumerate(orders, 1):
        print(f"\n📦 Processing order {i}/{len(orders)}: {order['po_no']}")
        try:
            result = generate_delivery_note_pdf(
                order["header"],
                order["items"],
                f"delivery_note_{order['po_no']}.pdf"
            )
            results.append({"po_no": order["po_no"], "success": True, **result})
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append({"po_no": order["po_no"], "success": False, "error": str(e)})
    return results


# Example usage
if __name__ == "__main__":
    # Sample data for a single delivery note
    non_body_data = {
        "QI type": "DN-2024-001",
        "po_no": "PO123456",
        "buyer": "John Doe",
        "delivery_date": "2024-10-28",
        "inbship_no": "SHIP001",
        "batch_no": "BATCH001",
        "supplier": "Test Supplier Co.",
        "ship_from": "123 Factory Street, City",
        "contact_person": "Jane Smith",
        "contact_phone": "+1234567890",
        "delivery_address": "456 Warehouse Ave, City",
        "page_current": 1,
        "page_total": 1
    }

    body_data = [
        {
            "item_no": 1,
            "sku": "SKU-001",
            "qty": 100,
            "qty_per_carton": "",
            "cartons": 2,
            "qc_result": "PASS",
            "length": 40,
            "width": 30,
            "height": 20,
            "ctn_weight": 5.5,
            "total_cbm": 0.024,
            "total_weight": 11
        },
        {
            "item_no": 2,
            "sku": "SKU-002",
            "qty": 200,
            "qty_per_carton": 25,
            "cartons": 8,
            "qc_result": "PASS",
            "length": 35,
            "width": 25,
            "height": 15,
            "ctn_weight": 3.2,
            "total_cbm": 0.065,
            "total_weight": 25.6
        }
    ]

    # Generate single PDF
    try:
        print("=" * 60)
        print("DELIVERY NOTE PDF GENERATOR")
        print("=" * 60)

        result = generate_delivery_note_pdf(non_body_data, body_data, "my_delivery_note.pdf")
        print(f"\n✨ Success! PDF saved to: {result['file_path']}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
