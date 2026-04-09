"""
Shipping Label Generator for Infinite Commerce Inc
Generates 4-section labels with legal entity, shipping specs, and barcodes
"""

import io
import base64
import barcode
from barcode.writer import ImageWriter
from weasyprint import HTML, CSS
from PIL import Image
import csv


class ShippingLabelGenerator:
    """
    Generates shipping labels with:
    - Section 1: Legal entity and address
    - Section 2: Shipping specifications (N.W, G.W, measurements, etc.)
    - Section 3: PO barcode
    - Section 4: Part/SKU barcode with description
    """

    def __init__(self, label_data, output_pdf='shipping_label.pdf'):
        """
        Initialize the label generator

        Args:
            label_data (dict): Dictionary containing all label information
            output_pdf (str): Output PDF filename
        """
        self.label_data = label_data
        self.output_pdf = output_pdf

    def generate_barcode_base64(self, barcode_value, barcode_type='code128'):
        """
        Generate a barcode and return it as base64-encoded string

        Args:
            barcode_value (str): Value to encode in barcode
            barcode_type (str): Type of barcode (default: code128)

        Returns:
            str: Base64-encoded barcode image
        """
        try:
            # Generate barcode
            code = barcode.get_barcode_class(barcode_type)
            barcode_instance = code(str(barcode_value), writer=ImageWriter())

            # Save to BytesIO buffer
            buffer = io.BytesIO()
            barcode_instance.write(buffer, options={
                'module_width': 0.3,
                'module_height': 12,
                'quiet_zone': 2,
                'font_size': 0,
                'text_distance': 1,
                'write_text': False
            })

            # Convert to base64
            buffer.seek(0)
            img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

            return f"data:image/png;base64,{img_base64}"

        except Exception as e:
            print(f"Error generating barcode for {barcode_value}: {str(e)}")
            return ""

    def generate_combined_html(self):
        """
        Generate complete HTML for the 4-section combined label

        Returns:
            str: Complete HTML string
        """
        # Generate barcode for part only (no PO barcode)
        part_barcode = self.generate_barcode_base64(self.label_data.get('part_number', ''))

        # Extract data with defaults
        company_name = self.label_data.get('company_name', 'Infinite Commerce Inc')
        address = self.label_data.get('address', '')
        city_state_zip = self.label_data.get('city_state_zip', '')
        country = self.label_data.get('country', 'United States')
        phone = self.label_data.get('phone', '')
        ein = self.label_data.get('ein', '')

        nw = self.label_data.get('nw', '')
        gw = self.label_data.get('gw', '')
        length = self.label_data.get('length', '')
        width = self.label_data.get('width', '')
        height = self.label_data.get('height', '')
        qty_per_case = self.label_data.get('qty_per_case', '')
        carton_num = self.label_data.get('carton_num', '')
        total_cartons = self.label_data.get('total_cartons', '')

        po_number = self.label_data.get('po_number', '')
        part_number = self.label_data.get('part_number', '')
        product_description = self.label_data.get('product_description', '')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 4in 6in;
                    margin: 0;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                    width: 4in;
                    height: 6in;
                }}

                .label-container {{
                    width: 100%;
                    height: 100%;
                    display: flex;
                    flex-direction: column;
                }}

                /* Section 1: Legal Entity and Address */
                .section-legal {{
                    padding: 10px 15px;
                    border-bottom: 2px solid #000;
                }}

                .section-legal h2 {{
                    font-size: 13pt;
                    font-weight: bold;
                    margin: 0 0 8px 0;
                }}

                .section-legal .company-name {{
                    font-size: 12pt;
                    margin: 3px 0;
                }}

                .section-legal .address-line {{
                    font-size: 12pt;
                    margin: 3px 0;
                }}

                .section-legal .contact-info {{
                    font-size: 12pt;
                    margin: 3px 0;
                }}

                /* Section 2: Shipping Specs */
                .section-shipping {{
                    padding: 10px 15px;
                    border-bottom: 2px solid #000;
                }}

                .section-shipping .spec-line {{
                    font-size: 11pt;
                    margin: 4px 0;
                    display: flex;
                    align-items: baseline;
                }}

                .section-shipping .spec-label {{
                    font-weight: normal;
                }}

                .section-shipping .spec-value {{
                    border-bottom: 1px solid #000;
                    display: inline-block;
                    min-width: 60px;
                    margin-left: 5px;
                    margin-right: 5px;
                }}

                .section-shipping .measurement {{
                    display: flex;
                    align-items: baseline;
                }}

                .section-shipping .measurement .spec-value {{
                    min-width: 40px;
                    text-align: center;
                }}

                .section-shipping .made-in {{
                    font-size: 12pt;
                    font-weight: bold;
                    margin-top: 8px;
                }}

                /* Section 3: PO Number (text only, no barcode) */
                .section-po {{
                    padding: 15px;
                    text-align: center;
                }}

                .section-po .po-number {{
                    font-size: 28pt;
                    font-weight: bold;
                }}

                /* Section 4: Part Barcode */
                .section-part {{
                    padding: 20px 15px 15px 15px;
                    text-align: center;
                    flex: 1;
                }}

                .section-part .part-number {{
                    font-size: 20pt;
                    font-weight: bold;
                    margin-bottom: 3px;
                }}

                .section-part .barcode-img {{
                    width: 90%;
                    height: auto;
                    max-height: 60px;
                    margin-bottom: 10px;
                }}

                .section-part .product-description {{
                    font-size: 9pt;
                    text-align: center;
                    padding: 0 10px;
                    line-height: 1.2;
                }}
            </style>
        </head>
        <body>
            <div class="label-container">

                <!-- Section 1: Legal Entity and Address -->
                <div class="section-legal">
                    <h2>Legal entity and address</h2>
                    <div class="company-name">{company_name}</div>
                    <div class="address-line">{address}</div>
                    <div class="address-line">{city_state_zip} {country}</div>
                    <div class="contact-info">{phone}</div>
                    <div class="contact-info">EIN - {ein}</div>
                </div>

                <!-- Section 2: Shipping Specifications -->
                <div class="section-shipping">
                    <div class="spec-line">
                        <span class="spec-label">N.W:</span>
                        <span class="spec-value">{nw}</span>
                        <span class="spec-label">KG</span>
                    </div>
                    <div class="spec-line">
                        <span class="spec-label">G.W:</span>
                        <span class="spec-value">{gw}</span>
                        <span class="spec-label">KG</span>
                    </div>
                    <div class="spec-line measurement">
                        <span class="spec-label">MEASUREMENT:</span>
                        <span class="spec-value">{length}</span>
                        <span class="spec-label">*</span>
                        <span class="spec-value">{width}</span>
                        <span class="spec-label">*</span>
                        <span class="spec-value">{height}</span>
                        <span class="spec-label">CM</span>
                    </div>
                    <div class="spec-line">
                        <span class="spec-label">QTY/CASE:</span>
                        <span class="spec-value">{qty_per_case}</span>
                    </div>
                    <div class="spec-line">
                        <span class="spec-label">Carton#</span>
                        <span class="spec-value">{carton_num}</span>
                        <span class="spec-label">of</span>
                        <span class="spec-value">{total_cartons}</span>
                    </div>
                    <div class="made-in">Made in China</div>
                </div>

                <!-- Section 3: PO Number (no barcode) -->
                <div class="section-po">
                    <div class="po-number">{po_number}</div>
                </div>

                <!-- Section 4: Part Barcode with Description -->
                <div class="section-part">
                    <div class="part-number">{part_number}</div>
                    <img src="{part_barcode}" class="barcode-img" alt="Part Barcode">
                    <div class="product-description">{product_description}</div>
                </div>

            </div>
        </body>
        </html>
        """

        return html

    def generate_label1_html(self):
        """
        Generate HTML for Label 1: Legal entity only

        Returns:
            str: HTML string for label 1
        """
        # Extract data with defaults
        company_name = self.label_data.get('company_name', 'Infinite Commerce Inc')
        address = self.label_data.get('address', '')
        city_state_zip = self.label_data.get('city_state_zip', '')
        country = self.label_data.get('country', 'United States')
        phone = self.label_data.get('phone', '')
        ein = self.label_data.get('ein', '')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 4in 3in;
                    margin: 0;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                    width: 4in;
                    height: 3in;
                }}

                .label-container {{
                    width: 100%;
                    height: 100%;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                }}

                .section-legal {{
                    padding: 25px 20px;
                }}

                .section-legal h2 {{
                    font-size: 16pt;
                    font-weight: bold;
                    margin: 0 0 12px 0;
                }}

                .section-legal .company-name {{
                    font-size: 14pt;
                    margin: 6px 0;
                }}

                .section-legal .address-line {{
                    font-size: 14pt;
                    margin: 6px 0;
                }}

                .section-legal .contact-info {{
                    font-size: 14pt;
                    margin: 6px 0;
                }}
            </style>
        </head>
        <body>
            <div class="label-container">
                <div class="section-legal">
                    <h2>Legal entity and address</h2>
                    <div class="company-name">{company_name}</div>
                    <div class="address-line">{address}</div>
                    <div class="address-line">{city_state_zip} {country}</div>
                    <div class="contact-info">{phone}</div>
                    <div class="contact-info">EIN - {ein}</div>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def generate_label2_html(self):
        """
        Generate HTML for Label 2: Shipping specs only

        Returns:
            str: HTML string for label 2
        """
        nw = self.label_data.get('nw', '')
        gw = self.label_data.get('gw', '')
        length = self.label_data.get('length', '')
        width = self.label_data.get('width', '')
        height = self.label_data.get('height', '')
        qty_per_case = self.label_data.get('qty_per_case', '')
        carton_num = self.label_data.get('carton_num', '')
        total_cartons = self.label_data.get('total_cartons', '')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 4in 3in;
                    margin: 0;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                    width: 4in;
                    height: 3in;
                }}

                .label-container {{
                    width: 100%;
                    height: 100%;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                }}

                .section-shipping {{
                    padding: 25px 20px;
                }}

                .section-shipping .spec-line {{
                    font-size: 14pt;
                    margin: 8px 0;
                    display: flex;
                    align-items: baseline;
                }}

                .section-shipping .spec-label {{
                    font-weight: normal;
                }}

                .section-shipping .spec-value {{
                    border-bottom: 1.5px solid #000;
                    display: inline-block;
                    min-width: 80px;
                    margin-left: 8px;
                    margin-right: 8px;
                }}

                .section-shipping .measurement {{
                    display: flex;
                    align-items: baseline;
                }}

                .section-shipping .measurement .spec-value {{
                    min-width: 50px;
                    text-align: center;
                }}

                .section-shipping .made-in {{
                    font-size: 16pt;
                    font-weight: bold;
                    margin-top: 15px;
                }}
            </style>
        </head>
        <body>
            <div class="label-container">
                <div class="section-shipping">
                    <div class="spec-line">
                        <span class="spec-label">N.W:</span>
                        <span class="spec-value">{nw}</span>
                        <span class="spec-label">KG</span>
                    </div>
                    <div class="spec-line">
                        <span class="spec-label">G.W:</span>
                        <span class="spec-value">{gw}</span>
                        <span class="spec-label">KG</span>
                    </div>
                    <div class="spec-line measurement">
                        <span class="spec-label">MEASUREMENT:</span>
                        <span class="spec-value">{length}</span>
                        <span class="spec-label">*</span>
                        <span class="spec-value">{width}</span>
                        <span class="spec-label">*</span>
                        <span class="spec-value">{height}</span>
                        <span class="spec-label">CM</span>
                    </div>
                    <div class="spec-line">
                        <span class="spec-label">QTY/CASE:</span>
                        <span class="spec-value">{qty_per_case}</span>
                    </div>
                    <div class="spec-line">
                        <span class="spec-label">Carton#</span>
                        <span class="spec-value">{carton_num}</span>
                        <span class="spec-label">of</span>
                        <span class="spec-value">{total_cartons}</span>
                    </div>
                    <div class="made-in">Made in China</div>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def generate_label3_html(self):
        """
        Generate HTML for Label 3: Part barcode with description (section 4)

        Returns:
            str: HTML string for label 3
        """
        # Generate barcode
        part_barcode = self.generate_barcode_base64(self.label_data.get('part_number', ''))
        part_number = self.label_data.get('part_number', '')
        product_description = self.label_data.get('product_description', '')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 4in 3in;
                    margin: 0;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                    width: 4in;
                    height: 3in;
                }}

                .section-part {{
                    padding: 20px 15px;
                    text-align: center;
                    width: 100%;
                }}

                .section-part .part-number {{
                    font-size: 32pt;
                    font-weight: bold;
                    margin-bottom: 15px;
                }}

                .section-part .barcode-img {{
                    width: 85%;
                    height: auto;
                    margin-bottom: 15px;
                }}

                .section-part .product-description {{
                    font-size: 11pt;
                    text-align: center;
                    padding: 0 20px;
                    line-height: 1.4;
                }}
            </style>
        </head>
        <body>
            <div class="section-part">
                <div class="part-number">{part_number}</div>
                <img src="{part_barcode}" class="barcode-img" alt="Part Barcode">
                <div class="product-description">{product_description}</div>
            </div>
        </body>
        </html>
        """

        return html

    def generate_pdf(self, label_type='combined'):
        """
        Generate the PDF label

        Args:
            label_type (str): Type of label to generate
                - 'combined': All 4 sections (legal + shipping + PO barcode + Part barcode)
                - 'label1': Legal entity only
                - 'label2': Shipping specs only
                - 'label3': Part barcode only

        Returns:
            str: Path to generated PDF file
        """
        try:
            # Select appropriate HTML generation method
            if label_type == 'combined':
                html_content = self.generate_combined_html()
            elif label_type == 'label1':
                html_content = self.generate_label1_html()
            elif label_type == 'label2':
                html_content = self.generate_label2_html()
            elif label_type == 'label3':
                html_content = self.generate_label3_html()
            else:
                raise ValueError(f"Invalid label_type: {label_type}. Must be 'combined', 'label1', 'label2', or 'label3'")

            HTML(string=html_content).write_pdf(self.output_pdf)
            print(f"Label generated successfully: {self.output_pdf}")
            return self.output_pdf

        except Exception as e:
            print(f"Error generating PDF: {str(e)}")
            raise

    @staticmethod
    def from_csv_row(row_dict, output_pdf='shipping_label.pdf'):
        """
        Create a ShippingLabelGenerator instance from a CSV row dictionary

        Args:
            row_dict (dict): Dictionary from CSV row
            output_pdf (str): Output PDF filename

        Returns:
            ShippingLabelGenerator: Instance ready to generate PDF
        """
        return ShippingLabelGenerator(row_dict, output_pdf)

    @staticmethod
    def batch_generate_from_csv(csv_file, output_directory='output'):
        """
        Generate multiple labels from a CSV file
        For each row, generates 4 PDFs: combined, label1, label2, and label3

        Args:
            csv_file (str): Path to CSV file
            output_directory (str): Directory to save generated PDFs

        Returns:
            list: List of generated PDF file paths
        """
        import os

        # Create output directory if it doesn't exist
        os.makedirs(output_directory, exist_ok=True)

        generated_files = []
        label_types = ['combined', 'label1', 'label2', 'label3']

        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for index, row in enumerate(reader, start=1):
                    part_number = row.get('part_number', f'label_{index}')

                    # Generate all 4 label types for each row
                    for label_type in label_types:
                        output_pdf = os.path.join(output_directory, f"{part_number}_{label_type}.pdf")

                        # Generate label
                        generator = ShippingLabelGenerator.from_csv_row(row, output_pdf)
                        pdf_path = generator.generate_pdf(label_type=label_type)
                        generated_files.append(pdf_path)

            print(f"\nBatch generation complete! Generated {len(generated_files)} labels ({len(generated_files)//4} items × 4 label types).")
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

    generator = ShippingLabelGenerator(sample_data, 'test_label.pdf')
    generator.generate_pdf()
