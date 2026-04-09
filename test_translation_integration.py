#!/usr/bin/env python3
"""
Test script to verify translation integration with sample_payload.json
"""

import json
from pdf_generator_weasyprint import DeliveryNotePDFGeneratorWeasy

# Use hardcoded data from sample_payload.json
non_body_data = {
    "QI type": "",
    "po_no": "PO381219 - Global",
    "ic_po_no": "",
    "buyer": "Caspar Li",
    "delivery_date": "2025-12-11",
    "inbship_no": "INBSHIP17014",
    "batch_no": "BATCH0012592",
    "supplier": "75816  Yuan Yuan Crafts & Arts Factory",
    "ship_from": "浙江省金华市义乌市后宅街道杜元小区50栋1单元501:\n任鹏旭:13456246962",
    "contact_person": "赵佳俊、汪斌、方春喜",
    "contact_phone": "15382494328",
    "delivery_address": "浙江省义乌市四海大道龙海路 825 号普洛斯物流园 A1U2 仓库（申通快递对面",
    "page_current": 1,
    "page_total": 1,
    "china_nonchina": "Non China",
    "vendor_country": "United States",
    "handling_unit": "Cartons",
    "measure_unit": "KG"
}

body_data = [
    {
        "item_no": "1",
        "sku": "ICJV-000897 ",
        "qty": "300",
        "qty_per_carton": "20",
        "cartons": "15",
        "qc_result": "N/A",
        "length": "50",
        "width": "38",
        "height": "41",
        "ctn_weight": "18",
        "total_cbm": "1.1685",
        "total_weight": "270"
    }
]

# Test 1: Non-China mode with Cartons and KG (from sample_payload.json)
print("=" * 60)
print("TEST 1: Non-China Mode - Cartons/KG")
print("=" * 60)
generator1 = DeliveryNotePDFGeneratorWeasy(
    non_body_data=non_body_data,
    body_data=body_data,
    output_pdf='delivery_note_nonchina_cartons_kg.pdf'
)
generator1.generate_pdf()
print("\n✅ Generated: delivery_note_nonchina_cartons_kg.pdf")

# Test 2: China mode with Cartons and KG
print("\n" + "=" * 60)
print("TEST 2: China Mode - Cartons/KG")
print("=" * 60)
non_body_data_china = non_body_data.copy()
non_body_data_china['china_nonchina'] = 'China'
generator2 = DeliveryNotePDFGeneratorWeasy(
    non_body_data=non_body_data_china,
    body_data=body_data,
    output_pdf='delivery_note_china_cartons_kg.pdf'
)
generator2.generate_pdf()
print("\n✅ Generated: delivery_note_china_cartons_kg.pdf")

# Test 3: Non-China mode with Pallets and LB
print("\n" + "=" * 60)
print("TEST 3: Non-China Mode - Pallets/LB")
print("=" * 60)
non_body_data_pallets = non_body_data.copy()
non_body_data_pallets['handling_unit'] = 'Pallets'
non_body_data_pallets['measure_unit'] = 'LB'
generator3 = DeliveryNotePDFGeneratorWeasy(
    non_body_data=non_body_data_pallets,
    body_data=body_data,
    output_pdf='delivery_note_nonchina_pallets_lb.pdf'
)
generator3.generate_pdf()
print("\n✅ Generated: delivery_note_nonchina_pallets_lb.pdf")

# Test 4: China mode with Pallets and LB
print("\n" + "=" * 60)
print("TEST 4: China Mode - Pallets/LB")
print("=" * 60)
non_body_data_china_pallets = non_body_data.copy()
non_body_data_china_pallets['china_nonchina'] = 'China'
non_body_data_china_pallets['handling_unit'] = 'Pallets'
non_body_data_china_pallets['measure_unit'] = 'LB'
generator4 = DeliveryNotePDFGeneratorWeasy(
    non_body_data=non_body_data_china_pallets,
    body_data=body_data,
    output_pdf='delivery_note_china_pallets_lb.pdf'
)
generator4.generate_pdf()
print("\n✅ Generated: delivery_note_china_pallets_lb.pdf")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED SUCCESSFULLY")
print("=" * 60)
print("\nGenerated PDFs:")
print("  1. delivery_note_nonchina_cartons_kg.pdf")
print("  2. delivery_note_china_cartons_kg.pdf")
print("  3. delivery_note_nonchina_pallets_lb.pdf")
print("  4. delivery_note_china_pallets_lb.pdf")
