#!/usr/bin/env python3
"""
Script to call Lambda function with POST request
"""

import requests
import json
import base64

# Lambda URL
LAMBDA_URL = "https://dszi3cj2y6eigwv4ydigpyw4u40wkdrq.lambda-url.eu-central-1.on.aws/"

# Request payload
payload = {
    "non_body_data": {
        "QI type": "Not Required",
        "po_no": "PO378780",
        "ic_po_no": "",
        "buyer": "Karen Zhou",
        "delivery_date": "2025-11-19",
        "inbship_no": "INBSHIP16705",
        "batch_no": "BATCH0012191",
        "supplier": "75037  Ningbo Huayin Packing Technology Co., Ltd",
        "ship_from": "浙江省余姚市黄家埠镇中河路159号宁波华寅包装科技有限公司",
        "contact_person": "赵佳俊、汪斌、方春喜",
        "contact_phone": "15382494328",
        "delivery_address": "浙江省义乌市四海大道龙海路 825 号普洛斯物流园 A1U2 仓库（申通快递对面",
        "page_current": 1,
        "page_total": 1
    },
    "body_data": [
        {
            "item_no": "1",
            "sku": "PXWE-000143 ",
            "qty": "325",
            "qty_per_carton": "25",
            "cartons": "13",
            "qc_result": "N/A",
            "length": "61.5",
            "width": "45.6",
            "height": "31",
            "ctn_weight": "14.27",
            "total_cbm": "1.1301732",
            "total_weight": "185.51"
        },
        {
            "item_no": "2",
            "sku": "PXWE-000091 ",
            "qty": "240",
            "qty_per_carton": "15",
            "cartons": "16",
            "qc_result": "N/A",
            "length": "54",
            "width": "47.1",
            "height": "26.1",
            "ctn_weight": "12.48",
            "total_cbm": "1.06212384",
            "total_weight": "199.68"
        },
        {
            "item_no": "3",
            "sku": "PXWE-000019 ",
            "qty": "336",
            "qty_per_carton": "12",
            "cartons": "28",
            "qc_result": "N/A",
            "length": "61.8",
            "width": "46.8",
            "height": "30.5",
            "ctn_weight": "14.88",
            "total_cbm": "2.46997296",
            "total_weight": "416.696"
        },
        {
            "item_no": "4",
            "sku": "PXWE-000143 ",
            "qty": "325",
            "qty_per_carton": "25",
            "cartons": "13",
            "qc_result": "N/A",
            "length": "61.5",
            "width": "45.6",
            "height": "31",
            "ctn_weight": "14.27",
            "total_cbm": "1.1301732",
            "total_weight": "185.51"
        },
        {
            "item_no": "5",
            "sku": "PXWE-000091 ",
            "qty": "240",
            "qty_per_carton": "15",
            "cartons": "16",
            "qc_result": "N/A",
            "length": "54",
            "width": "47.1",
            "height": "26.1",
            "ctn_weight": "12.48",
            "total_cbm": "1.06212384",
            "total_weight": "199.68"
        },
        {
            "item_no": "6",
            "sku": "PXWE-000019 ",
            "qty": "336",
            "qty_per_carton": "12",
            "cartons": "28",
            "qc_result": "N/A",
            "length": "61.8",
            "width": "46.8",
            "height": "30.5",
            "ctn_weight": "14.88",
            "total_cbm": "2.46997296",
            "total_weight": "416.696"
        }
    ]
}

def call_lambda():
    """Call Lambda function and save the PDF"""
    print(f"Calling Lambda URL: {LAMBDA_URL}")
    print(f"Sending request with {len(payload['body_data'])} items...")

    try:
        # Send POST request
        response = requests.post(
            LAMBDA_URL,
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=30
        )

        # Check response status
        response.raise_for_status()

        print(f"✅ Response status: {response.status_code}")

        # Parse response
        response_data = response.json()

        if 'pdf_base64' in response_data:
            # Decode base64 PDF
            pdf_bytes = base64.b64decode(response_data['pdf_base64'])

            # Save to file
            output_file = 'delivery_note_lambda_output.pdf'
            with open(output_file, 'wb') as f:
                f.write(pdf_bytes)

            print(f"✅ PDF saved to: {output_file}")
            print(f"   File size: {len(pdf_bytes)} bytes")

        else:
            print("❌ Response does not contain 'pdf_base64' field")
            print(f"Response: {json.dumps(response_data, indent=2)}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    call_lambda()