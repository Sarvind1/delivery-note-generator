#!/usr/bin/env python3
"""
Translation configuration for delivery note PDF generator
Supports bilingual (China) and English-only (Non China) modes
"""

# Translation dictionaries for China vs Non-China modes
TRANSLATIONS = {
    'China': {
        # Header
        'header_title': '送货单<br>Delivery Note',
        'page_label': '页次 page',

        # Table headers
        'item_no': '序号<br>Item',
        'sku': '产品编码<br>SKU',
        'qty': '进货数量<br>Qty',
        'qty_per_ctn': '装箱数<br>Qty/Ctn',
        'handling_cartons': '进货箱数<br>Cartons',
        'handling_pallets': '进货托盘数<br>Pallets',
        'qc_result': '验收结果<br>QC Result',
        'test_result': '测试结果<br>Test Result',
        'dimension_cartons': '箱规<br>Ctn Dimension (CM)',
        'dimension_pallets': '箱规<br>Plt Dimension (CM)',
        'weight_cartons_kg': '重量<br>Ctn Weight (KG)',
        'weight_cartons_lb': '重量<br>Ctn Weight (LB)',
        'weight_pallets_kg': '重量<br>Plt Weight (KG)',
        'weight_pallets_lb': '重量<br>Plt Weight (LB)',
        'total_cbm': '总体积<br>Total CBM',
        'total_weight_kg': '总重量<br>Total Weight (KG)',
        'total_weight_lb': '总重量<br>Total Weight (LB)',
        'remark': '备注<br>Remark',

        # Footer
        'contact_person_label': '收货单位联系人(CONTACT PERSON)',
        'contact_phone_label': '收货单位联系人电话(CONTACT PHONE)',
        'supplier_notes_title': '供应商送货注意事项',
        'supplier_note_1': '送货到<span class="fix-font">门</span>，负责卸货到地（托板）上，货物按品种分类好，不混装',
        'supplier_note_2': '收货时间: 8:30 – 17:00（周一至周五）',
        'supplier_note_3_prefix': '送货地址：',
        'receipt_signature': '收货签名 Receipt Signature',

        # Header fields (bilingual)
        'qi_type': '检验类型 QI Type',
        'po_no': '订单号 PO No.',
        'buyer': '采购 Buyer',
        'pickup_date': '取货日期 Pickup Date',
        'inbship_no': '入库单号 INBSHIP No.',
        'batch_no': '批次号 Batch No.',
        'supplier': '供应商 Supplier',
        'ship_from': '地址 Ship From',
    },
    'Non China': {
        # Header
        'header_title': 'Delivery Note',
        'page_label': 'page',

        # Table headers
        'item_no': 'Item',
        'sku': 'SKU',
        'qty': 'Qty',
        'qty_per_ctn': 'Qty/Ctn',
        'handling_cartons': 'Cartons',
        'handling_pallets': 'Pallets',
        'qc_result': 'QC Result',
        'test_result': 'Test Result',
        'dimension_cartons': 'Ctn Dimension (CM)',
        'dimension_pallets': 'Plt Dimension (CM)',
        'weight_cartons_kg': 'Ctn Weight (KG)',
        'weight_cartons_lb': 'Ctn Weight (LB)',
        'weight_pallets_kg': 'Plt Weight (KG)',
        'weight_pallets_lb': 'Plt Weight (LB)',
        'total_cbm': 'Total CBM',
        'total_weight_kg': 'Total Weight (KG)',
        'total_weight_lb': 'Total Weight (LB)',
        'remark': 'Remark',

        # Footer
        'contact_person_label': 'CONTACT PERSON',
        'contact_phone_label': 'CONTACT PHONE',
        'supplier_notes_title': 'Supplier Delivery Notes',
        'supplier_note_1': 'Delivery to door, responsible for unloading to ground (pallet), goods sorted by type, no mixed loading',
        'supplier_note_2': 'Receiving time: 8:30 – 17:00 (Monday to Friday)',
        'supplier_note_3_prefix': 'Delivery address: ',
        'receipt_signature': 'Receipt Signature',

        # Header fields (English only)
        'qi_type': 'QI Type',
        'po_no': 'PO No.',
        'buyer': 'Buyer',
        'pickup_date': 'Pickup Date',
        'inbship_no': 'INBSHIP No.',
        'batch_no': 'Batch No.',
        'supplier': 'Supplier',
        'ship_from': 'Ship From',
    }
}


def get_translations(china_nonchina='China', handling_unit='Cartons', measure_unit='KG'):
    """
    Get translation dictionary with dynamic unit labels

    Args:
        china_nonchina: 'China' or 'Non China'
        handling_unit: 'Cartons' or 'Pallets'
        measure_unit: 'KG' or 'LB'

    Returns:
        Dictionary with all translated labels
    """
    # Validate inputs
    if china_nonchina not in TRANSLATIONS:
        china_nonchina = 'China'  # Default to China mode

    # Get base translations
    t = TRANSLATIONS[china_nonchina].copy()

    # Add dynamic labels based on units
    handling_suffix = 'cartons' if handling_unit == 'Cartons' else 'pallets'
    handling_key = f'handling_{handling_suffix}'
    dimension_key = f'dimension_{handling_suffix}'
    weight_key = f'weight_{handling_suffix}_{measure_unit.lower()}'
    total_weight_key = f'total_weight_{measure_unit.lower()}'

    # Set dynamic labels
    t['handling_unit'] = t[handling_key]
    t['dimension_unit'] = t[dimension_key]
    t['weight_unit'] = t[weight_key]
    t['total_weight_unit'] = t[total_weight_key]
    t['measure_unit_display'] = measure_unit

    return t


# Example usage
if __name__ == "__main__":
    # Test China mode with Cartons and KG
    print("=== China Mode - Cartons/KG ===")
    t1 = get_translations('China', 'Cartons', 'KG')
    print(f"Header: {t1['header_title']}")
    print(f"Handling: {t1['handling_unit']}")
    print(f"Weight: {t1['weight_unit']}")
    print()

    # Test Non-China mode with Pallets and LB
    print("=== Non-China Mode - Pallets/LB ===")
    t2 = get_translations('Non China', 'Pallets', 'LB')
    print(f"Header: {t2['header_title']}")
    print(f"Handling: {t2['handling_unit']}")
    print(f"Weight: {t2['weight_unit']}")
    print()

    # Test China mode with Pallets and LB
    print("=== China Mode - Pallets/LB ===")
    t3 = get_translations('China', 'Pallets', 'LB')
    print(f"Header: {t3['header_title']}")
    print(f"Handling: {t3['handling_unit']}")
    print(f"Weight: {t3['weight_unit']}")
