"""
Test script for Shipping Mark Generator
"""

from shipping_mark_generator import ShippingMarkGenerator

# Test data
test_data = {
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

if __name__ == '__main__':
    print("Testing Shipping Mark Generator...")
    print("-" * 60)

    # Test 1: Create empty template first
    print("\n1. Creating empty template:")
    import subprocess
    import sys
    result = subprocess.run([sys.executable, 'create_template.py'], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr)

    # Test 2: Single label generation
    print("\n2. Testing single shipping mark generation:")
    generator = ShippingMarkGenerator(
        test_data,
        template_path='shipping_mark_template.xlsx',
        output_excel='test_single_mark.xlsx'
    )
    generator.generate_shipping_mark(sheet_name='data')

    # Test 3: Batch generation from CSV
    print("\n3. Testing batch generation from CSV:")
    ShippingMarkGenerator.batch_generate_from_csv(
        csv_file='labels_data.csv',
        template_path='shipping_mark_template.xlsx',
        output_directory='output_shipping_marks',
        sheet_name='data'
    )

    print("\n" + "-" * 60)
    print("Testing complete! Check the output files.")
