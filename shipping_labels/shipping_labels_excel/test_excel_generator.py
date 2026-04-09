"""
Test script for Excel Label Generator
"""

from excel_label_generator import ExcelLabelGenerator

# Test data matching the template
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
    print("Testing Excel Label Generator...")
    print("-" * 50)

    # Test single label generation
    print("\n1. Testing single label generation:")
    generator = ExcelLabelGenerator(
        test_data,
        template_path='carton_labels_template.xlsx',
        output_excel='test_single_label.xlsx'
    )
    generator.generate_excel_label(sheet_name='正唛')

    # Test batch generation from CSV
    print("\n2. Testing batch generation from CSV:")
    ExcelLabelGenerator.batch_generate_from_csv(
        csv_file='labels_data.csv',
        template_path='carton_labels_template.xlsx',
        output_directory='output_excel_labels',
        sheet_name='正唛'
    )

    print("\n" + "-" * 50)
    print("Testing complete! Check the output files.")
