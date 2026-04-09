#!/usr/bin/env python3
"""
Test script for label generation
"""

from label_generator import LabelGenerator

# Test with all fields populated
print("Generating labels with full data...")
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

generator = LabelGenerator(label_data, output_pdf='label2_output.pdf')
generator.generate_pdf(label_type='label2')

generator = LabelGenerator(label_data, output_pdf='label3_output.pdf')
generator.generate_pdf(label_type='label3')

generator = LabelGenerator(label_data, output_pdf='label_combined.pdf')
generator.generate_pdf(label_type='combined')

# Test with empty Label 2 fields but PO and PART always present
print("\nGenerating labels with empty Label 2 data (PO/PART always present)...")
empty_data = {
    "purchase_order": "PO371836",
    "part": "ALPI-00042"
}
generator = LabelGenerator(empty_data, output_pdf='label2_empty.pdf')
generator.generate_pdf(label_type='label2')

generator = LabelGenerator(empty_data, output_pdf='label_empty.pdf')
generator.generate_pdf(label_type='combined')

print("\n✅ All test labels generated successfully!")
