#!/usr/bin/env python3
"""
Test PDF generation locally using pdf_generator_weasyprint.py
Tests: 1 item, 2 items, 5 items, 7 items, 10 items, 15 items, 30 items
"""

from pdf_generator_weasyprint import DeliveryNotePDFGeneratorWeasy
import os


def create_test_item(item_no):
    """Create a test item with varying data"""
    return {
        "item_no": item_no,
        "sku": f"SKU-{item_no:03d}",
        "qty": 100 * item_no,
        "qty_per_carton": 50,
        "cartons": 2 * item_no,
        "qc_result": "PASS",
        "length": 40,
        "width": 30,
        "height": 20,
        "ctn_weight": 5.5,
        "total_cbm": 0.024 * item_no,
        "total_weight": 11 * item_no
    }


def test_different_item_counts():
    """Test PDF generation with different numbers of items"""

    # Base header data
    non_body_data = {
        "QI type": "DN-2024-TEST",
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
        "page_total": 1,
        "china_nonchina": "Non China",
        "handling_unit": "Cartons",
        "measure_unit": "KG"
    }

    # Test cases: different numbers of items
    test_cases = [
        {"count": 1, "name": "1_item"},
        {"count": 2, "name": "2_items"},
        {"count": 5, "name": "5_items"},
        {"count": 7, "name": "7_items"},
        {"count": 10, "name": "10_items"},
        {"count": 15, "name": "15_items"},
        {"count": 30, "name": "30_items"},
    ]

    results = []

    print("=" * 70)
    print("LOCAL PDF GENERATION TEST - MULTIPLE ITEM COUNTS")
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

        output_file = f"test_{name}.pdf"

        try:
            # Generate PDF locally
            generator = DeliveryNotePDFGeneratorWeasy(
                non_body_data=non_body_data,
                body_data=body_data,
                output_pdf=output_file
            )
            generator.generate_pdf()

            # Get file size
            file_size = os.path.getsize(output_file)
            print(f"📊 Size: {file_size:,} bytes")

            results.append({
                "items": count,
                "file": output_file,
                "size": file_size,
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
    print(f"{'Items':<10} {'File':<25} {'Size':<15} {'Status'}")
    print("-" * 70)

    for r in results:
        if r["success"]:
            print(f"{r['items']:<10} {r['file']:<25} {r['size']:>10,} bytes   ✅")
        else:
            print(f"{r['items']:<10} {r['file']:<25} {'N/A':<15} ❌")

    print("=" * 70)


if __name__ == "__main__":
    test_different_item_counts()
