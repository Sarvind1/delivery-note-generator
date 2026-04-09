"""
Test script for Shipping Label Generator
Generates labels from CSV file
"""

from shipping_label_generator import ShippingLabelGenerator
import os


def test_single_label():
    """
    Test generating all 4 label types with sample data
    """
    print("=" * 60)
    print("Testing Single Label Generation (All 4 Types)")
    print("=" * 60)

    sample_data = {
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

    label_types = ['combined', 'label1', 'label2', 'label3']
    success = True

    try:
        for label_type in label_types:
            output_file = f'test_{label_type}.pdf'
            generator = ShippingLabelGenerator(sample_data, output_file)
            pdf_path = generator.generate_pdf(label_type=label_type)
            print(f"  ✓ {label_type}: {pdf_path}")

        print(f"\n✓ All 4 label types generated successfully")
        return True
    except Exception as e:
        print(f"✗ Error generating labels: {str(e)}")
        return False


def test_batch_from_csv():
    """
    Test generating multiple labels from CSV file (all 4 types per row)
    """
    print("\n" + "=" * 60)
    print("Testing Batch Label Generation from CSV")
    print("All 4 label types per CSV row")
    print("=" * 60)

    csv_file = 'labels_data.csv'
    output_dir = 'output_labels'

    if not os.path.exists(csv_file):
        print(f"✗ CSV file not found: {csv_file}")
        print("  Please ensure labels_data.csv exists in the current directory")
        return False

    try:
        generated_files = ShippingLabelGenerator.batch_generate_from_csv(
            csv_file,
            output_directory=output_dir
        )

        print(f"\n✓ Batch generation successful!")
        print(f"  Generated {len(generated_files)} total labels in '{output_dir}/' directory")

        # Group files by part number for better display
        from collections import defaultdict
        files_by_part = defaultdict(list)
        for file_path in generated_files:
            filename = os.path.basename(file_path)
            # Extract part number (everything before the last underscore and label type)
            part_num = filename.rsplit('_', 1)[0]
            files_by_part[part_num].append(filename)

        print(f"\n  Files created (grouped by part number):")
        for part_num in sorted(files_by_part.keys()):
            print(f"    {part_num}:")
            for filename in sorted(files_by_part[part_num]):
                print(f"      - {filename}")

        return True
    except Exception as e:
        print(f"✗ Error in batch generation: {str(e)}")
        return False


def main():
    """
    Run all tests
    """
    print("\n" + "=" * 60)
    print("SHIPPING LABEL GENERATOR - TEST SUITE")
    print("=" * 60)

    results = []

    # Test 1: Single label
    results.append(("Single Label Test", test_single_label()))

    # Test 2: Batch from CSV
    results.append(("Batch CSV Test", test_batch_from_csv()))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name}: {status}")

    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)


if __name__ == '__main__':
    main()
