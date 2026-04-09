#!/usr/bin/env python3
"""
PDF Generator using WeasyPrint with HTML/CSS
Better font handling and spacing control than ReportLab
"""

from weasyprint import HTML, CSS
import base64
from io import BytesIO
from barcode import Code128
from barcode.writer import ImageWriter


class DeliveryNotePDFGeneratorWeasy:
    def __init__(self, non_body_data, body_data, output_pdf='delivery_note_weasy.pdf'):
        """Initialize the PDF generator with JSON data (dict or list of dicts)"""
        # Accept direct data structures instead of CSV files
        if isinstance(non_body_data, list):
            self.non_body_data = non_body_data
        else:
            self.non_body_data = [non_body_data] if isinstance(non_body_data, dict) else []

        if isinstance(body_data, list):
            self.body_data = body_data
        else:
            self.body_data = [body_data] if isinstance(body_data, dict) else []

        self.output_pdf = output_pdf

    def generate_barcode_base64(self, code_text):
        """Generate barcode and return as base64 string"""
        try:
            rv = BytesIO()
            code = Code128(str(code_text), writer=ImageWriter())
            code.write(rv, options={
                'write_text': True,
                'module_height': 35,
                'module_width': 1,
                'quiet_zone': 0,
                'text_distance': 10,
                'font_size': 15
            })
            rv.seek(0)
            barcode_base64 = base64.b64encode(rv.read()).decode('utf-8')
            return f"data:image/png;base64,{barcode_base64}"
        except Exception as e:
            print(f"Error generating barcode: {e}")
            return None

    def generate_html(self):
        """Generate HTML content for the PDF"""
        header_info = self.non_body_data[0] if self.non_body_data else {}

        # Extract header data
        delivery_no = str(header_info.get('QI type', ''))
        po_no = str(header_info.get('po_no', ''))
        buyer = str(header_info.get('buyer', ''))
        delivery_date = str(header_info.get('delivery_date', ''))
        inbship_no = str(header_info.get('inbship_no', ''))
        batch_no = str(header_info.get('batch_no', ''))
        supplier = str(header_info.get('supplier', ''))
        ship_from = str(header_info.get('ship_from', ''))
        contact_person = str(header_info.get('contact_person', ''))
        contact_phone = str(header_info.get('contact_phone', ''))
        delivery_address = str(header_info.get('delivery_address', ''))
        ic_po_number = str(header_info.get('ic_po_no', ''))
        page_current = header_info.get('page_current', 1)
        page_total = header_info.get('page_total', 1)

        # Determine orientation based on number of items (A4 paper standard)
        # A4 at 96 DPI: 794px × 1123px (210mm × 297mm)
        num_items = len(self.body_data)
        if num_items <= 7:
            # Landscape A4 for 1-5 items
            page_size = "1123px 794px"
            body_min_height = "774px"
        else:
            # Portrait A4 for 6+ items (more vertical space)
            page_size = "794px 1123px"
            body_min_height = "1103px"

        # Generate barcode using INBSHIP No. with P prefix
        barcode_text = f"P{inbship_no}" if inbship_no else ''
        barcode_img = self.generate_barcode_base64(barcode_text) if barcode_text else None

        # Generate barcode for IC PO Number
        ic_po_barcode_img = self.generate_barcode_base64(ic_po_number) if ic_po_number else None

        # Build items table rows
        items_rows = ""
        for idx, row in enumerate(self.body_data):
            def format_val(val, decimals=0):
                """Format value with specified decimal places, handling strings"""
                if val is None or val == '':
                    return ''
                try:
                    # Convert string to float first
                    num = float(val)
                    if decimals > 0:
                        num = round(num, decimals)
                        # Return as integer if whole number, otherwise with decimals
                        if num.is_integer():
                            return str(int(num))
                        return f"{num:.{decimals}f}"
                    else:
                        # No decimal places requested
                        if num.is_integer():
                            return str(int(num))
                        return str(num)
                except (ValueError, TypeError):
                    return str(val)

            # length = str(int(row.get('length'))) if row.get('length') not in [None, ''] else ''
            # width = str(int(row.get('width'))) if row.get('width') not in [None, ''] else ''
            # height = str(int(row.get('height'))) if row.get('height') not in [None, ''] else ''

            def safe_num_str(val):
                if val in [None, '']:
                    return ''
                try:
                    f = float(val)
                    return str(int(f)) if f.is_integer() else f"{f:.3f}"
                except (ValueError, TypeError):
                    return str(val)
            length = safe_num_str(row.get('length'))
            width = safe_num_str(row.get('width'))
            height = safe_num_str(row.get('height'))

            items_rows += f"""
            <tr>
                <td>{str(row.get('item_no', idx + 1)).zfill(2)}</td>
                <td class="text-left">{row.get('sku', '')}</td>
                <td>{format_val(row.get('qty'))}</td>
                <td>{format_val(row.get('qty_per_carton'))}</td>
                <td>{format_val(row.get('cartons'))}</td>
                <td>{row.get('qc_result', '')}</td>
                <td>{row.get('test_result', '')}</td>
                <td>{length}</td>
                <td>{width}</td>
                <td>{height}</td>
                <td>{format_val(row.get('ctn_weight'), 3)}</td>
                <td>{format_val(row.get('total_cbm'), 4)}</td>
                <td>{format_val(row.get('total_weight'), 3)}</td>
                <td>{row.get('remark', '')}</td>
            </tr>
            """

        # Calculate totals
        # qty_total = sum(row.get('qty', 0) for row in self.body_data if row.get('qty'))
        # cartons_total = sum(row.get('cartons', 0) for row in self.body_data if row.get('cartons'))

        # # Check if any row has tail_carton_qty
        # has_tail = any(row.get('tail_carton_qty') for row in self.body_data)
        # if has_tail:
        #     cartons_total += 1

        # cbm_total = sum(row.get('total_cbm', 0) for row in self.body_data if row.get('total_cbm'))
        # weight_total = sum(row.get('total_weight', 0) for row in self.body_data if row.get('total_weight'))

        # Calculate totals (safely cast to float)
        def safe_float(val):
            try:
                if str(val).strip() in ['', 'None', None]:
                    return 0.0
                return float(val)
            except (ValueError, TypeError):
                return 0.0

        qty_total = sum(safe_float(row.get('qty')) for row in self.body_data)
        cartons_total = sum(safe_float(row.get('cartons')) for row in self.body_data)

        # Check if any row has tail_carton_qty
        has_tail = any(row.get('tail_carton_qty') for row in self.body_data)
        if has_tail:
            cartons_total += 1

        cbm_total = sum(safe_float(row.get('total_cbm')) for row in self.body_data)
        weight_total = sum(safe_float(row.get('total_weight')) for row in self.body_data)

        # Round totals - CBM to 4 decimal places, weight to 3 decimal places
        cbm_total = round(cbm_total, 4) if isinstance(cbm_total, float) else cbm_total
        weight_total = round(weight_total, 3) if isinstance(weight_total, float) else weight_total

        # Convert to int if they're whole numbers
        qty_total = int(qty_total) if isinstance(qty_total, float) and qty_total.is_integer() else qty_total
        cartons_total = int(cartons_total) if isinstance(cartons_total, float) and cartons_total.is_integer() else cartons_total
        cbm_total = int(cbm_total) if isinstance(cbm_total, float) and cbm_total.is_integer() else cbm_total
        weight_total = int(weight_total) if isinstance(weight_total, float) and weight_total.is_integer() else weight_total

        # Barcode image tag and header table HTML (conditional based on orientation)
        barcode_html = f'<img src="{barcode_img}" class="barcode" />' if barcode_img else ''

        # Generate header table based on orientation
        if num_items <= 7:
            # Landscape mode - original layout
            header_table_html = f'''
                <table class="header-table">
                    <tr>
                        <td class="header-label">检验类型 QI Type</td>
                        <td>{delivery_no}</td>
                        <td class="header-label">订单号 PO No.</td>
                        <td>{po_no}</td>
                    </tr>
                    <tr>
                        <td class="header-label">采购 Buyer</td>
                        <td>{buyer}</td>
                        <td class="header-label">取货日期 Pickup Date</td>
                        <td>{delivery_date}</td>
                    </tr>
                    <tr>
                        <td class="header-label">入库单号 INBSHIP No.</td>
                        <td>{inbship_no}</td>
                        <td class="header-label">批次号 Batch No.</td>
                        <td>{batch_no}</td>
                    </tr>
                    <tr>
                        <td class="header-label">供应商 Supplier</td>
                        <td colspan="3">{supplier}</td>
                    </tr>
                    <tr>
                        <td class="header-label">地址 Ship From</td>
                        <td colspan="3">{ship_from}</td>
                    </tr>
                </table>
'''
        else:
            # Portrait mode - reorganized layout to avoid barcode collision
            header_table_html = f'''
                <table class="header-table-portrait">
                    <tr>
                        <td class="header-label">采购 Buyer</td>
                        <td colspan="3">{buyer}</td>
                        <td colspan="2" class="barcode-spacer-first"></td>
                    </tr>
                    <tr>
                        <td class="header-label">供应商 Supplier</td>
                        <td colspan="3">{supplier}</td>
                        <td colspan="2" class="barcode-spacer"></td>
                    </tr>
                    <tr>
                        <td class="header-label">检验类型 QI Type</td>
                        <td colspan="3">{delivery_no}</td>
                        <td colspan="2" class="barcode-spacer"></td>
                    </tr>
                    <tr>
                        <td class="header-label">入库单号 INBSHIP No.</td>
                        <td colspan="3">{inbship_no}</td>
                        <td class="header-label">取货日期 Pickup Date</td>
                        <td>{delivery_date}</td>
                    </tr>
                    <tr>
                        <td class="header-label">订单号 PO No.</td>
                        <td colspan="3">{po_no}</td>
                        <td class="header-label">批次号 Batch No.</td>
                        <td>{batch_no}</td>
                    </tr>
                    <tr>
                        <td class="header-label">地址 Ship From</td>
                        <td colspan="5">{ship_from}</td>
                    </tr>
                </table>
'''

        # Barcode height and position changes based on orientation
        if num_items <= 7:
            # Landscape mode - barcode moved down
            barcode_height = "121px"  # Increased by 10% from 110px
            barcode_width = "280px"
            barcode_top = "15px"  # Moved down by 20px from 15px
        else:
            # Portrait mode - smaller barcode to fit with wider column 2
            barcode_height = "79px"  # Increased by 10% from 72px
            barcode_width = "220px"
            barcode_top = "5px"

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    size: {page_size};
                    margin: 10px;
                }}

                body {{
                    font-family: 'Noto Sans SC', 'SimSun', 'Arial', sans-serif;
                    font-size: 10pt;
                    margin: 0;
                    padding: 15px;
                    border: 2px solid black;
                    box-sizing: border-box;
                    min-height: {body_min_height};
                }}

                .header {{
                    text-align: center;
                    margin-bottom: 7px;
                    page-break-inside: avoid;
                }}

                .header h1 {{
                    font-size: 22pt;
                    margin: 0;
                    display: inline-block;
                    width: 82%;
                    font-weight: bold;
                }}

                .header .page-num {{
                    font-size: 9pt;
                    float: right;
                    margin-right: 30px;
                }}

                .header-section {{
                    position: relative;
                    margin-bottom: 11px;
                    page-break-inside: avoid;
                }}

                .barcode {{
                    position: absolute;
                    right: 15px;
                    top: {barcode_top};
                    width: {barcode_width};
                    height: {barcode_height};
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-bottom: 5px;                }}

                table.header-table {{
                    width: 71%;
                }}

                table.header-table td:nth-child(1),
                table.header-table td:nth-child(3) {{
                    width: 25%;
                }}

                table.header-table-portrait {{
                    width: 100%;
                }}

                table.header-table-portrait .header-label {{
                    width: 22%;
                }}

                table.header-table-portrait td[colspan="3"] {{
                    width: 43%;
                }}

                th, td {{
                    border: 0.5px solid black;
                    padding: 5px 7px;
                    text-align: center;
                    font-size: 10pt;
                }}

                th {{
                    font-weight: bold;
                }}

                .text-left {{
                    text-align: left !important;
                }}

                .header-label {{
                    background-color: #e6e6e6;
                    font-weight: bold;
                }}

                .barcode-spacer-first {{
                    border-bottom: none;
                }}

                .barcode-spacer {{
                    border-bottom: none;
                    border-top: none;
                }}

                .barcode-spacer-below {{
                    border-top: none;
                }}

                .items-table {{
                    margin-bottom: 15px;
                }}

                .items-table th {{
                    background-color: #e6e6e6;
                    font-size: 7pt;
                    padding: 5px;
                    font-weight: bold;
                }}

                .items-table td {{
                    font-size: 8pt;
                }}

                .items-table thead {{
                    page-break-inside: avoid;
                    page-break-after: avoid;
                }}

                .items-table tbody tr {{
                    page-break-inside: avoid;
                }}

                .total-row {{
                    background-color: #f2f2f2;
                    font-weight: bold;
                }}

                .footer {{
                    margin-top: 12px;
                    font-size: 9pt;
                    line-height: 1.5;
                    page-break-inside: avoid;
                    position: relative;
                }}

                .footer > div {{
                    margin-bottom: 4px;
                }}

                .footer-title {{
                    margin-top: 4px;
                    font-weight: bold;
                }}

                .ic-po-barcode {{
                    position: absolute;
                    top: 0;
                    right: 0;
                    page-break-inside: avoid;
                }}

                .ic-po-barcode img {{
                    width: 300px;
                    height: 120px;
                }}

                .signature {{
                    position: absolute;
                    bottom: 15px;
                    right: 15px;
                    font-size: 10pt;
                    font-weight: bold;
                    page-break-inside: avoid;
                }}

                .fix-font {{
                    font-family: 'Noto Sans SC', 'PingFang SC', 'Heiti SC', 'STSong', sans-serif;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>送货单</h1>
                <span class="page-num">页次 page {page_current} / {page_total}</span>
            </div>

            <div class="header-section">
                {header_table_html}
                {barcode_html}
            </div>

            <table class="items-table">
                <thead>
                    <tr>
                        <th rowspan="2">序号<br>Item</th>
                        <th rowspan="2">产品编码<br>SKU</th>
                        <th rowspan="2">进货数量<br>Qty</th>
                        <th rowspan="2">装箱数<br>Qty/Ctn</th>
                        <th rowspan="2">进货箱数<br>Cartons</th>
                        <th rowspan="2">验收结果<br>QC Result</th>
                        <th rowspan="2">测试结果<br>Test Result</th>
                        <th colspan="3">箱规<br>Ctn Dimension (CM)</th>
                        <th rowspan="2">重量<br>Ctn Weight (KG)</th>
                        <th rowspan="2">总体积<br>Total CBM</th>
                        <th rowspan="2">总重量<br>Total Weight</th>
                        <th rowspan="2">备注<br>Remark</th>
                    </tr>
                    <tr>
                        <th>L</th>
                        <th>W</th>
                        <th>H</th>
                    </tr>
                </thead>
                <tbody>
                    {items_rows}
                    <tr class="total-row">
                        <td colspan="2">Total</td>
                        <td>{qty_total}</td>
                        <td></td>
                        <td>{cartons_total}</td>
                        <td colspan="6"></td>
                        <td>{cbm_total if isinstance(cbm_total, int) else f"{cbm_total:.4f}"}</td>
                        <td>{weight_total if isinstance(weight_total, int) else f"{weight_total:.3f}"}</td>
                        <td></td>
                    </tr>
                </tbody>
            </table>

            <div class="footer">
                {f'<div class="ic-po-barcode"><img src="{ic_po_barcode_img}" /></div>' if ic_po_barcode_img else ''}
                <div>收货单位联系人(CONTACT PERSON)：{contact_person}</div>
                <div>收货单位联系人电话(CONTACT PHONE)：{contact_phone}</div>
                <div class="footer-title">供应商送货注意事项</div>
                <div>1.送货到<span class="fix-font">门</span>，负责卸货到地（托板）上，货物按品种分类好，不混装</div>
                <div>2.收货时间: 8:30 – 17:00（周一至周五）</div>
                <div>3.送货地址：{delivery_address}</div>
            </div>

            <div class="signature">
                收货签名 Receipt Signature: _______________________
            </div>
        </body>
        </html>
        """

        return html_content

    def generate_pdf(self):
        """Generate PDF from HTML"""
        import os
        import subprocess
        from weasyprint import HTML, CSS
        from weasyprint.text.fonts import FontConfiguration

        html_content = self.generate_html()

        print("=" * 60)
        print("FONT DEBUGGING - START")
        print("=" * 60)

        # Check if font file exists (updated to NotoSansSC-Regular.ttf)
        font_path = '/opt/fonts/NotoSansSC-Regular.ttf'
        if os.path.exists(font_path):
            print(f"✓ Font file exists: {font_path}")
            print(f"  File size: {os.path.getsize(font_path)} bytes")
            print(f"  Readable: {os.access(font_path, os.R_OK)}")
        else:
            print(f"✗ Font file NOT found: {font_path}")

        # List all files in /opt/fonts/
        print("\n📁 Files in /opt/fonts/:")
        try:
            for item in os.listdir('/opt/fonts'):
                item_path = os.path.join('/opt/fonts', item)
                if os.path.isfile(item_path):
                    print(f"  - {item} ({os.path.getsize(item_path)} bytes)")
                else:
                    print(f"  - {item}/ (directory)")
        except Exception as e:
            print(f"  Error listing /opt/fonts: {e}")

        # Check original fonts.conf
        print("\n📄 Original /opt/fonts/fonts.conf:")
        if os.path.exists('/opt/fonts/fonts.conf'):
            with open('/opt/fonts/fonts.conf', 'r') as f:
                print(f.read())
        else:
            print("  Not found")

        # Create writable cache directory
        os.makedirs('/tmp/fontconfig-cache', exist_ok=True)

        # Create custom fonts.conf
        fonts_conf_content = '''<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <dir>/opt/fonts</dir>
  <cachedir>/tmp/fontconfig-cache</cachedir>
</fontconfig>
'''
        with open('/tmp/fonts.conf', 'w') as f:
            f.write(fonts_conf_content)

        print("\n📄 Created /tmp/fonts.conf:")
        print(fonts_conf_content)

        # CRITICAL: Set environment variables BEFORE importing or creating FontConfiguration
        # This must happen before any fontconfig operations
        print("\n🔧 Setting environment variables BEFORE FontConfiguration...")
        os.environ['FONTCONFIG_FILE'] = '/tmp/fonts.conf'
        os.environ['FONTCONFIG_PATH'] = '/opt/fonts'
        print(f"  FONTCONFIG_FILE = {os.environ.get('FONTCONFIG_FILE')}")
        print(f"  FONTCONFIG_PATH = {os.environ.get('FONTCONFIG_PATH')}")

        # Clear any existing fontconfig cache to force rescan
        print("\n🧹 Clearing fontconfig cache...")
        import shutil
        cache_dir = '/tmp/fontconfig-cache'
        if os.path.exists(cache_dir):
            shutil.rmtree(cache_dir)
        os.makedirs(cache_dir, exist_ok=True)
        print(f"  Cache cleared and recreated: {cache_dir}")

        # Try to run fc-list to see what fonts fontconfig sees
        print("\n🔍 Running fc-list to check available fonts:")
        try:
            result = subprocess.run(
                ['fc-list', ':file=/opt/fonts/ChineseFont.otf'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.stdout:
                print(f"  Output: {result.stdout}")
            else:
                print(f"  No output (font may not be recognized)")
            if result.stderr:
                print(f"  Errors: {result.stderr}")
        except FileNotFoundError:
            print("  fc-list command not found (expected in Lambda)")
        except Exception as e:
            print(f"  Error running fc-list: {e}")

        # NOW create font configuration (after env vars are set)
        print("\n⚙️  Creating FontConfiguration (after env vars set)...")
        font_config = FontConfiguration()
        print("  FontConfiguration created - fontconfig should have scanned /opt/fonts")

        # Create CSS with @font-face using Noto Sans SC
        print("\n📝 Creating CSS with @font-face...")
        font_css = CSS(string='''
            @font-face {
                font-family: 'Noto Sans SC';
                src: url(file:///opt/fonts/NotoSansSC-Regular.ttf);
            }
        ''', font_config=font_config)
        print("  CSS created - checking if warning appeared above")

        print("\n" + "=" * 60)
        print("FONT DEBUGGING - END")
        print("=" * 60)

        print(f"\n🚀 Generating PDF with Noto Sans SC from: {font_path}")

        # Generate PDF with font configuration
        HTML(string=html_content).write_pdf(
            self.output_pdf,
            stylesheets=[font_css],
            font_config=font_config
        )

        print(f"✅ PDF generated successfully: {self.output_pdf}")
        return self.output_pdf


# Example usage
if __name__ == "__main__":
    # Example with JSON data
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
            "qty_per_carton": 50,
            "cartons": 2,
            "qc_result": "PASS",
            "length": 40,
            "width": 30,
            "height": 20,
            "ctn_weight": 5.5,
            "total_cbm": 0.024,
            "total_weight": 11
        }
    ]

    generator = DeliveryNotePDFGeneratorWeasy(
        non_body_data=non_body_data,
        body_data=body_data,
        output_pdf='delivery_note_weasy.pdf'
    )
    generator.generate_pdf()
