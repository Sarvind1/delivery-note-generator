#!/usr/bin/env python3
"""
Label Generator using WeasyPrint
Generates Label 2 (Razor Group) and Label 3 (PO/PART barcodes)
"""

from weasyprint import HTML, CSS
import base64
from io import BytesIO
from barcode import Code128
from barcode.writer import ImageWriter


class LabelGenerator:
    def __init__(self, label_data, output_pdf='label.pdf'):
        """
        Initialize the label generator

        Args:
            label_data (dict): Label data containing fields
            output_pdf (str): Output PDF path
        """
        self.label_data = label_data
        self.output_pdf = output_pdf

    def generate_barcode_base64(self, code_text):
        """Generate barcode and return as base64 string"""
        try:
            rv = BytesIO()
            code = Code128(str(code_text), writer=ImageWriter())
            code.write(rv, options={
                'write_text': False,
                'module_height': 15,
                'module_width': 0.4,
                'quiet_zone': 1,
            })
            rv.seek(0)
            barcode_base64 = base64.b64encode(rv.read()).decode('utf-8')
            return f"data:image/png;base64,{barcode_base64}"
        except Exception as e:
            print(f"Error generating barcode: {e}")
            return None

    def generate_label2_html(self):
        """Generate Label 2 (Razor Group) HTML"""
        # Extract data with defaults
        nw = self.label_data.get('nw', '____')
        gw = self.label_data.get('gw', '____')
        length = self.label_data.get('length', '____')
        width = self.label_data.get('width', '____')
        height = self.label_data.get('height', '____')
        qty_case = self.label_data.get('qty_case', '_________')
        carton_num = self.label_data.get('carton_num', '_________')
        total_cartons = self.label_data.get('total_cartons', '_________')

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 4in 6in;
                    margin: 0.25in;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                }}

                .chinese-top {{
                    font-size: 20.4pt;
                    font-weight: bold;
                    text-align: left;
                    margin-bottom: 15px;
                    margin-left: 15%;
                }}

                .logo {{
                    text-align: left;
                    margin: 20px 0;
                    margin-left: 15%;
                }}

                .logo .razor {{
                    font-size: 40.8pt;
                    font-weight: 900;
                    letter-spacing: -2px;
                    line-height: 1;
                }}

                .logo .group {{
                    font-size: 35.7pt;
                    font-weight: 300;
                    letter-spacing: 2px;
                    line-height: 1;
                }}

                .chinese-side {{
                    font-size: 17pt;
                    font-weight: bold;
                    text-align: left;
                    margin: 20px 0 15px 15%;
                }}

                .info {{
                    font-size: 12.65pt;
                    line-height: 1.6;
                    margin-top: 10px;
                }}

                .info-line {{
                    margin: 3px 0;
                }}
            </style>
        </head>
        <body>
            <div class="chinese-top">正标：两面</div>

            <div class="logo">
                <div class="razor">RAZOR</div>
                <div class="group">GROUP</div>
            </div>

            <div class="chinese-side">侧标：两面</div>

            <div class="info">
                <div class="info-line">Razor Group, Inc.</div>
                <div class="info-line">N.W: {nw} KG</div>
                <div class="info-line">G.W: {gw} KG</div>
                <div class="info-line">MEASUREMENT: {length}*{width}*{height} CM</div>
                <div class="info-line">QTY/CASE: {qty_case}</div>
                <div class="info-line">Carton#{carton_num} of {total_cartons}</div>
                <div class="info-line">Made in China</div>
            </div>
        </body>
        </html>
        """
        return html_content

    def generate_label3_html(self):
        """Generate Label 3 (PO/PART barcodes) HTML"""
        # Extract data - using standard field names
        po = self.label_data.get('purchase_order', '')
        part = self.label_data.get('part', '')

        # Generate barcodes
        po_barcode = self.generate_barcode_base64(po) if po else None
        part_barcode = self.generate_barcode_base64(part) if part else None

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 4in 6in;
                    margin: 0.4in;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                }}

                .section {{
                    text-align: center;
                    margin-bottom: 20px;
                }}

                .label {{
                    font-size: 40pt;
                    font-weight: bold;
                    margin-bottom: 5px;
                }}

                .barcode {{
                    margin: 5px 0;
                }}

                .barcode img {{
                    width: 100%;
                    height: 70px;
                }}

                .text {{
                    font-size: 20pt;
                    font-weight: normal;
                    letter-spacing: 3px;
                    margin-top: 5px;
                }}
            </style>
        </head>
        <body>
            <div class="section">
                <div class="label">PO</div>
                {f'<div class="barcode"><img src="{po_barcode}" /></div>' if po_barcode else ''}
                <div class="text">{po if po else '____________________'}</div>
            </div>

            <div class="section">
                <div class="label">PART</div>
                {f'<div class="barcode"><img src="{part_barcode}" /></div>' if part_barcode else ''}
                <div class="text">{part if part else '____________________'}</div>
            </div>
        </body>
        </html>
        """
        return html_content

    def generate_combined_html(self):
        """Generate combined label with both Label 2 and Label 3 on same page"""
        # Extract data with defaults
        nw = self.label_data.get('nw', '____')
        gw = self.label_data.get('gw', '____')
        length = self.label_data.get('length', '____')
        width = self.label_data.get('width', '____')
        height = self.label_data.get('height', '____')
        qty_case = self.label_data.get('qty_case', '_________')
        carton_num = self.label_data.get('carton_num', '_________')
        total_cartons = self.label_data.get('total_cartons', '_________')
        po = self.label_data.get('purchase_order', '')
        part = self.label_data.get('part', '')

        # Generate barcodes
        po_barcode = self.generate_barcode_base64(po) if po else None
        part_barcode = self.generate_barcode_base64(part) if part else None

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: 8in 6in;
                    margin: 0.25in;
                }}

                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 0;
                    display: flex;
                }}

                .label2 {{
                    width: 48%;
                    padding-right: 0;
                    border-right: 2px dashed #ccc;
                }}

                .label3 {{
                    width: 49%;
                    padding-left: 3%;
                }}

                /* Label 2 styles */
                .chinese-top {{
                    font-size: 17pt;
                    font-weight: bold;
                    text-align: center;
                    margin-bottom: 10px;
                }}

                .logo {{
                    text-align: center;
                    margin: 15px 0;
                }}

                .logo .razor {{
                    font-size: 32.3pt;
                    font-weight: 900;
                    letter-spacing: -2px;
                    line-height: 1;
                }}

                .logo .group {{
                    font-size: 28.9pt;
                    font-weight: 300;
                    letter-spacing: 2px;
                    line-height: 1;
                }}

                .chinese-side {{
                    font-size: 13.6pt;
                    font-weight: bold;
                    text-align: center;
                    margin: 15px 0 10px 0;
                }}

                .info {{
                    font-size: 11.55pt;
                    line-height: 1.6;
                    margin-top: 8px;
                }}

                .info-line {{
                    margin: 2px 0;
                }}

                /* Label 3 styles */
                .section {{
                    text-align: center;
                    margin-bottom: 40px;
                }}

                .label {{
                    font-size: 52pt;
                    font-weight: bold;
                    margin-bottom: 10px;
                }}

                .barcode {{
                    margin: 15px 0;
                }}

                .barcode img {{
                    width: 100%;
                    height: 95px;
                }}

                .text {{
                    font-size: 26pt;
                    font-weight: normal;
                    letter-spacing: 3px;
                    margin-top: 10px;
                }}
            </style>
        </head>
        <body>
            <!-- Label 2 -->
            <div class="label2">
                <div class="chinese-top">正标：两面</div>

                <div class="logo">
                    <div class="razor">RAZOR</div>
                    <div class="group">GROUP</div>
                </div>

                <div class="chinese-side">侧标：两面</div>

                <div class="info">
                    <div class="info-line">Razor Group, Inc.</div>
                    <div class="info-line">N.W: {nw} KG</div>
                    <div class="info-line">G.W: {gw} KG</div>
                    <div class="info-line">MEASUREMENT: {length}*{width}*{height} CM</div>
                    <div class="info-line">QTY/CASE: {qty_case}</div>
                    <div class="info-line">Carton#{carton_num} of {total_cartons}</div>
                    <div class="info-line">Made in China</div>
                </div>
            </div>

            <!-- Label 3 -->
            <div class="label3">
                <div class="section">
                    <div class="label">PO</div>
                    {f'<div class="barcode"><img src="{po_barcode}" /></div>' if po_barcode else ''}
                    <div class="text">{po if po else '____________________'}</div>
                </div>

                <div class="section">
                    <div class="label">PART</div>
                    {f'<div class="barcode"><img src="{part_barcode}" /></div>' if part_barcode else ''}
                    <div class="text">{part if part else '____________________'}</div>
                </div>
            </div>
        </body>
        </html>
        """
        return html_content

    def generate_pdf(self, label_type='combined'):
        """
        Generate PDF based on label type

        Args:
            label_type (str): 'label2', 'label3', or 'combined'
        """
        if label_type == 'label2':
            html_content = self.generate_label2_html()
        elif label_type == 'label3':
            html_content = self.generate_label3_html()
        elif label_type == 'combined':
            html_content = self.generate_combined_html()
        else:
            raise ValueError("label_type must be 'label2', 'label3', or 'combined'")

        HTML(string=html_content).write_pdf(self.output_pdf)
        print(f"✅ PDF generated successfully: {self.output_pdf}")
        return self.output_pdf


# Example usage
if __name__ == "__main__":
    # Example with all fields
    label_data = {
        "nw": "5.5",
        "gw": "6.0",
        "length": "40",
        "width": "30",
        "height": "20",
        "qty_case": "50",
        "carton_num": "1",
        "total_cartons": "10",
        "purchase_order": "PO371836",
        "part": "ALPI-00042"
    }

    # Generate Label 2 only
    generator = LabelGenerator(label_data, output_pdf='label2_output.pdf')
    generator.generate_pdf(label_type='label2')

    # Generate Label 3 only
    generator = LabelGenerator(label_data, output_pdf='label3_output.pdf')
    generator.generate_pdf(label_type='label3')

    # Generate Combined
    generator = LabelGenerator(label_data, output_pdf='label_combined.pdf')
    generator.generate_pdf(label_type='combined')

    # Example with empty Label 2 fields (PO and PART always present)
    empty_data = {
        "purchase_order": "PO371836",
        "part": "ALPI-00042"
    }
    generator = LabelGenerator(empty_data, output_pdf='label_empty.pdf')
    generator.generate_pdf(label_type='combined')
