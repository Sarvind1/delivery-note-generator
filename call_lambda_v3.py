#!/usr/bin/env python3
"""
Test Lambda function with different numbers of line items
Tests: 1 item, 2 items, 5 items, 10 items, 15 items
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


def create_test_item(item_no):
    """Create a test item with varying data"""
    return {
        "item_no": item_no,
        "sku": f"ICPJ-000102 / LJ- ZJFRS-111317-11-2",
        "qty": 100 * item_no,
        "qty_per_carton": 50,
        "cartons": 2 * item_no,
        "qc_result": "PASS",
        "length": 40.5,
        "width": 30.5,
        "height": 20.5,
        "ctn_weight": 5.5,
        "total_cbm": 2321.2444443,
        "total_weight": 17133.6
    }


def test_different_item_counts():
    """Test PDF generation with different numbers of items"""

    # Base header data with new translation fields
    non_body_data = {
        "QI type": "DN-2024-TEST",
        "po_no": "PO123456",
        "ic_po_no": "",
        "buyer": "John Doe",
        "delivery_date": "2024-10-28",
        "inbship_no": "SHIP001",
        "batch_no": "BATCH0009999",
        "supplier": "Test Supplier Co. - Aditional text to see what",
        "ship_from": "123 Factory Street, City, additional address text to test wrapping in the PDF generat",
        "contact_person": "Jane Smith",
        "contact_phone": "+1234567890",
        "delivery_address": "456 Warehouse Ave, City - Additional address text to test wrapping and layout ",
        "page_current": 1,
        "page_total": 1,
        # New translation fields
        "china_nonchina": "Non China",
        "handling_unit": "Pallets",
        "measure_unit": "LB"
    }

    # Test cases: different numbers of items
    test_cases = [
        # {"count": 1, "name": "1_item"},
        # {"count": 2, "name": "2_items"},
        # {"count": 5, "name": "5_items"},
        # {"count": 7, "name": "7_items"},
        {"count": 10, "name": "10_items"},
        {"count": 15, "name": "15_items"},
        {"count": 30, "name": "30_items"},
    ]

    results = []

    print("=" * 70)
    print("PDF GENERATION TEST - MULTIPLE ITEM COUNTS")
    print("=" * 70)

    for test_case in test_cases:
        count = test_case["count"]
        name = test_case["name"]

        print(f"\n{'='*70}")
        print(f"TEST CASE: {count} items")
        print(f"{'='*70}")

        # Generate items
        body_data = [create_test_item(i+1) for i in range(count)]

        # Update header
        non_body_data["QI type"] = f"DN-2024-{name.upper()}"

        output_file = f"test_v3_{name}.pdf"

        try:
            result = generate_delivery_note_pdf(non_body_data, body_data, output_file)

            # Check page count
            import subprocess
            page_info = subprocess.run(
                ["pdfinfo", output_file],
                capture_output=True,
                text=True
            )

            pages = "Unknown"
            for line in page_info.stdout.split('\n'):
                if line.startswith('Pages:'):
                    pages = line.split(':')[1].strip()
                    break

            print(f"📑 Pages: {pages}")

            results.append({
                "items": count,
                "file": output_file,
                "size": result["size_bytes"],
                "pages": pages,
                "success": True
            })

        except Exception as e:
            print(f"❌ Error: {e}")
            results.append({
                "items": count,
                "file": output_file,
                "success": False,
                "error": str(e)
            })

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"{'Items':<10} {'File':<25} {'Pages':<10} {'Size':<15} {'Status'}")
    print("-" * 70)

    for r in results:
        if r["success"]:
            print(f"{r['items']:<10} {r['file']:<25} {r['pages']:<10} {r['size']:>10,} bytes   ✅")
        else:
            print(f"{r['items']:<10} {r['file']:<25} {'N/A':<10} {'N/A':<15} ❌")

    print("=" * 70)


if __name__ == "__main__":
    test_different_item_counts()
