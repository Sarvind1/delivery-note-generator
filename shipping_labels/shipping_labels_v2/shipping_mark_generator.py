"""
Shipping Mark Generator - Excel-based carton labels
Uses template with specific row structure for labels
"""

import io
import csv
import barcode
from barcode.writer import ImageWriter
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as OpenpyxlImage
from PIL import Image
import os


class ShippingMarkGenerator:
    """
    Generates shipping mark labels in Excel format using template
    Template structure:
    - B2: PO Number
    - Row 3: Barcode space (empty)
    - B4: Product Description
    - B6: Legal Entity & Address
    - B7: Shipping Specifications
    """

    def __init__(self, label_data, template_path='shipping_mark_template.xlsx', output_excel='output_mark.xlsx'):
        """
        Initialize the shipping mark generator

        Args:
            label_data (dict): Dictionary containing all label information
            template_path (str): Path to Excel template file
            output_excel (str): Output Excel filename
        """
        self.label_data = label_data
        self.template_path = template_path
        self.output_excel = output_excel

    def generate_barcode_image(self, barcode_value, barcode_type='code128', output_path='temp_barcode.png'):
        """
        Generate a barcode and save it as PNG file

        Args:
            barcode_value (str): Value to encode in barcode
            barcode_type (str): Type of barcode (default: code128)
            output_path (str): Path to save barcode image

        Returns:
            str: Path to saved barcode image
        """
        try:
            # Generate barcode
            code = barcode.get_barcode_class(barcode_type)
            barcode_instance = code(str(barcode_value), writer=ImageWriter())

            # Save to file without text
            barcode_instance.save(output_path.replace('.png', ''), options={
                'module_width': 0.4,
                'module_height': 15,
                'quiet_zone': 2,
                'font_size': 0,
                'text_distance': 1,
                'write_text': False
            })

            return output_path

        except Exception as e:
            print(f"Error generating barcode for {barcode_value}: {str(e)}")
            return None

    def generate_shipping_mark(self, sheet_name='data'):
        """
        Generate shipping mark by filling template with data and inserting barcode

        Args:
            sheet_name (str): Name of the sheet to fill (default: 'data')

        Returns:
            str: Path to generated Excel file
        """
        try:
            # Load template
            wb = load_workbook(self.template_path)

            if sheet_name not in wb.sheetnames:
                raise ValueError(f"Sheet '{sheet_name}' not found in template")

            ws = wb[sheet_name]

            # Remove any existing images from template
            if hasattr(ws, '_images'):
                ws._images = []

            # Extract data with defaults
            company_name = self.label_data.get('company_name', 'Infinite Commerce Inc')
            address = self.label_data.get('address', '')
            city_state_zip = self.label_data.get('city_state_zip', '')
            country = self.label_data.get('country', 'United States')
            ein = self.label_data.get('ein', '')

            nw = self.label_data.get('nw', '')
            gw = self.label_data.get('gw', '')
            length = self.label_data.get('length', '')
            width = self.label_data.get('width', '')
            height = self.label_data.get('height', '')
            carton_num = self.label_data.get('carton_num', '')
            total_cartons = self.label_data.get('total_cartons', '')

            po_number = self.label_data.get('po_number', '')
            part_number = self.label_data.get('part_number', '')
            product_description = self.label_data.get('product_description', '')

            # Fill Cell B2 - PO Number
            ws['B2'] = po_number

            # Fill Cell B4 - Product Description
            ws['B4'] = product_description

            # Fill Cell B6 - Legal Entity & Address
            b6_text = f"Legal Entity & Address\n{company_name}\n{address}\n{city_state_zip}, {country}\nEIN: {ein}"
            ws['B6'] = b6_text

            # Fill Cell B7 - Shipping Specifications
            b7_text = (
                f"N.W:     {nw} KG\n"
                f"G.W:    {gw}  KG\n"
                f"MEASUREMENT:{length}*{width}*{height}(cm)\n"
                f"CARTON#   {carton_num}  of   {total_cartons}   \n"
                f"Made in China"
            )
            ws['B7'] = b7_text

            # Generate and insert barcode in Row 3 (between B2 and B4)
            barcode_path = self.generate_barcode_image(part_number, output_path=f'temp_barcode_{part_number}.png')

            if barcode_path and os.path.exists(barcode_path):
                from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
                from openpyxl.utils.units import pixels_to_EMU
                from openpyxl.drawing.xdr import XDRPositiveSize2D
                from openpyxl.utils.units import EMU_to_pixels

                img = OpenpyxlImage(barcode_path)

                # Set barcode size to fit row 3 space
                # Column B width ~72 chars = ~540 pixels
                # Row 3 height = 144pt ~= 192 pixels
                img.width = 450
                img.height = 100

                # Create anchor with offset for centering
                # Column B = index 1, Row 3 = index 2 (0-indexed)
                # Horizontal offset: 60px right to center
                # Vertical offset: 20px down for spacing
                _from = AnchorMarker(col=1, colOff=pixels_to_EMU(60), row=2, rowOff=pixels_to_EMU(20))

                # Create size object
                size = XDRPositiveSize2D(pixels_to_EMU(img.width), pixels_to_EMU(img.height))

                # Create OneCellAnchor
                img.anchor = OneCellAnchor(_from=_from, ext=size)

                ws.add_image(img)

            # Save the workbook (must save before deleting barcode file)
            wb.save(self.output_excel)

            # Clean up temporary barcode file after saving
            if barcode_path and os.path.exists(barcode_path):
                os.remove(barcode_path)

            print(f"Shipping mark generated successfully: {self.output_excel}")
            return self.output_excel

        except Exception as e:
            print(f"Error generating shipping mark: {str(e)}")
            raise

    @staticmethod
    def from_csv_row(row_dict, template_path='shipping_mark_template.xlsx', output_excel='output_mark.xlsx'):
        """
        Create a ShippingMarkGenerator instance from a CSV row dictionary

        Args:
            row_dict (dict): Dictionary from CSV row
            template_path (str): Path to Excel template
            output_excel (str): Output Excel filename

        Returns:
            ShippingMarkGenerator: Instance ready to generate Excel
        """
        return ShippingMarkGenerator(row_dict, template_path, output_excel)

    @staticmethod
    def batch_generate_from_csv(csv_file, template_path='shipping_mark_template.xlsx', output_directory='output', sheet_name='data'):
        """
        Generate multiple shipping marks from a CSV file

        Args:
            csv_file (str): Path to CSV file
            template_path (str): Path to Excel template
            output_directory (str): Directory to save generated Excel files
            sheet_name (str): Sheet name to fill (default: 'data')

        Returns:
            list: List of generated Excel file paths
        """
        # Create output directory if it doesn't exist
        os.makedirs(output_directory, exist_ok=True)

        generated_files = []

        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for index, row in enumerate(reader, start=1):
                    part_number = row.get('part_number', f'label_{index}')
                    output_excel = os.path.join(output_directory, f"{part_number}_shipping_mark.xlsx")

                    # Generate shipping mark
                    generator = ShippingMarkGenerator.from_csv_row(row, template_path, output_excel)
                    excel_path = generator.generate_shipping_mark(sheet_name=sheet_name)
                    generated_files.append(excel_path)

            print(f"\nBatch generation complete! Generated {len(generated_files)} shipping marks.")
            return generated_files

        except Exception as e:
            print(f"Error in batch generation: {str(e)}")
            raise


if __name__ == '__main__':
    # Example usage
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

    generator = ShippingMarkGenerator(sample_data, output_excel='test_shipping_mark.xlsx')
    generator.generate_shipping_mark()
