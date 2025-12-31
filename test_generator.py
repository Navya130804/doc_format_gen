"""
Test suite for Document Formatter Tool
Run: python test_generator.py
"""

from main import generate_formatted_document
from datetime import datetime


def test_excel_table():
    """Test 1: Simple table → Excel"""
    print("\n" + "="*60)
    print("TEST 1: Foundation Schedule → Excel")
    print("="*60)
    
    data = {
        "headers": ["Footing ID", "Grid", "Size L×B (m)", "Depth (m)", "Concrete (m³)", "Steel (kg)", "Status"],
        "rows": [
            ["F1", "A1", "2.0 × 2.0", 0.4, 1.6, 120, "Approved"],
            ["F2", "A2", "2.5 × 2.5", 0.4, 2.5, 180, "Approved"],
            ["F3", "B1", "2.0 × 2.0", 0.4, 1.6, 120, "Approved"],
            ["F4", "B2", "3.0 × 3.0", 0.5, 4.5, 350, "Under Review"],
            ["F5", "C1", "2.2 × 2.2", 0.4, 1.94, 145, "Approved"]
        ]
    }
    
    metadata = {
        "document_title": "Foundation Schedule",
        "document_number": "CIV-FDN-SCH-001",
        "project_name": "XYZ Industrial Plant Expansion",
        "stage": "3B - Foundation Engineering",
        "revision": "0",
        "author": "Civil Engineer AI"
    }
    
    result = generate_formatted_document(data, metadata, output_format="excel")
    print(f"✓ Generated: {result['file_path']}")
    return result


def test_pdf_calculation():
    """Test 2: Calculation report → PDF"""
    print("\n" + "="*60)
    print("TEST 2: Foundation Design Calculation → PDF")
    print("="*60)
    
    data = {
        "design_summary": {
            "footing_id": "F1",
            "location": "Grid A1",
            "foundation_type": "Isolated Footing"
        },
        "loads": {
            "axial_load_kn": 500,
            "moment_x_knm": 120,
            "moment_z_knm": 80,
            "load_combination": "1.2DL + 1.6LL"
        },
        "soil_parameters": {
            "sbc_kpa": 200,
            "soil_type": "Medium Dense Sand",
            "depth_of_foundation_m": 1.5
        },
        "design_results": {
            "footing_length_m": 2.0,
            "footing_breadth_m": 2.0,
            "footing_depth_m": 0.4,
            "bearing_pressure_max_kpa": 185,
            "bearing_pressure_check": "SAFE (185 < 200 kPa)"
        },
        "reinforcement": {
            "main_bars_bottom": "12Φ12mm @ 150mm c/c",
            "distribution_bars": "10Φ10mm @ 200mm c/c",
            "total_steel_kg": 120
        },
        "checks": {
            "bearing_capacity": "PASS",
            "one_way_shear": "PASS",
            "two_way_shear": "PASS",
            "development_length": "PASS"
        }
    }
    
    metadata = {
        "document_title": "Foundation Design Calculation - F1",
        "document_number": "CIV-FDN-CALC-F1-001",
        "project_name": "XYZ Industrial Plant",
        "stage": "3B",
        "revision": "0"
    }
    
    result = generate_formatted_document(data, metadata, output_format="pdf")
    print(f"✓ Generated: {result['file_path']}")
    return result


def test_word_report():
    """Test 3: Design summary → Word"""
    print("\n" + "="*60)
    print("TEST 3: Design Basis Summary → Word")
    print("="*60)
    
    data = {
        "introduction": "This document presents the design basis for the civil and structural works of XYZ Plant.",
        "codes_and_standards": {
            "headers": ["Code", "Title", "Year"],
            "rows": [
                ["IS 456", "Code of Practice for Plain and Reinforced Concrete", "2000"],
                ["IS 800", "General Construction in Steel - Code of Practice", "2007"],
                ["IS 1893", "Criteria for Earthquake Resistant Design", "2016"],
                ["IS 875", "Code of Practice for Design Loads", "1987"]
            ]
        },
        "design_parameters": {
            "headers": ["Parameter", "Value", "Unit", "Reference"],
            "rows": [
                ["Concrete Grade (Footing)", "M25", "MPa", "IS 456"],
                ["Concrete Grade (Columns)", "M30", "MPa", "IS 456"],
                ["Steel Grade", "Fe 500", "MPa", "IS 456"],
                ["Safe Bearing Capacity", "200", "kPa", "Geotechnical Report"],
                ["Seismic Zone", "III", "-", "IS 1893"],
                ["Wind Speed", "44", "m/s", "IS 875 Part 3"]
            ]
        },
        "load_combinations": [
            "1.5(DL + LL)",
            "1.2(DL + LL + EL)",
            "1.5(DL + EL)",
            "0.9DL ± 1.5EL"
        ]
    }
    
    metadata = {
        "document_title": "Design Basis Report - Civil & Structural",
        "document_number": "CIV-DBR-001",
        "project_name": "XYZ Industrial Plant",
        "stage": "2 - Design Basis",
        "revision": "0"
    }
    
    result = generate_formatted_document(data, metadata, output_format="word")
    print(f"✓ Generated: {result['file_path']}")
    return result


def test_auto_detection():
    """Test 4: Auto format detection"""
    print("\n" + "="*60)
    print("TEST 4: Auto Format Detection")
    print("="*60)
    
    # BOQ data (should detect → Excel)
    boq_data = {
        "headers": ["Item", "Description", "Unit", "Quantity", "Rate (₹)", "Amount (₹)"],
        "rows": [
            ["1.1", "Excavation in ordinary soil", "cum", 250, 150, 37500],
            ["1.2", "PCC M15 (1:3:6)", "cum", 15, 4500, 67500],
            ["2.1", "RCC M25 in Foundation", "cum", 45.5, 6500, 295750],
            ["2.2", "Steel reinforcement Fe500", "kg", 3850, 65, 250250],
            ["3.1", "Formwork", "sqm", 180, 350, 63000]
        ]
    }
    
    metadata = {
        "document_title": "Bill of Quantities - Foundation",
        "document_number": "CIV-BOQ-FDN-001",
        "project_name": "XYZ Plant",
        "stage": "4"
    }
    
    result = generate_formatted_document(boq_data, metadata, output_format="auto")
    print(f"✓ Auto-detected format: {result['format']}")
    print(f"✓ Document type: {result['document_type']}")
    print(f"✓ Generated: {result['file_path']}")
    return result


def test_multi_table_excel():
    """Test 5: Multiple tables in Excel (multiple sheets)"""
    print("\n" + "="*60)
    print("TEST 5: Multiple Tables → Multi-Sheet Excel")
    print("="*60)
    
    data = {
        "foundation_schedule": {
            "headers": ["ID", "Grid", "Type", "Size", "Concrete (m³)"],
            "rows": [
                ["F1", "A1", "Isolated", "2.0×2.0", 1.6],
                ["F2", "B1", "Combined", "4.0×2.5", 4.0]
            ]
        },
        "column_schedule": {
            "headers": ["ID", "Grid", "Size", "Height (m)", "Reinforcement"],
            "rows": [
                ["C1", "A1", "400×400", 4.5, "8Φ20mm"],
                ["C2", "B1", "500×500", 4.5, "12Φ20mm"]
            ]
        },
        "material_summary": {
            "headers": ["Material", "Total Quantity", "Unit"],
            "rows": [
                ["Concrete M25", 125.5, "m³"],
                ["Steel Fe500", 8500, "kg"],
                ["Formwork", 450, "m²"]
            ]
        }
    }
    
    metadata = {
        "document_title": "Structural Schedules - Complete",
        "document_number": "CIV-SCH-ALL-001",
        "project_name": "XYZ Plant",
        "stage": "3"
    }
    
    result = generate_formatted_document(data, metadata, output_format="excel")
    print(f"✓ Generated {result.get('sheets', 0)} sheets")
    print(f"✓ File: {result['file_path']}")
    return result


def test_validation_report():
    """Test 6: Validation report with status → PDF"""
    print("\n" + "="*60)
    print("TEST 6: Drawing Validation Report → PDF")
    print("="*60)
    
    data = {
        "validation_summary": {
            "total_checks": 15,
            "passed": 13,
            "failed": 2,
            "pass_rate": "86.7%"
        },
        "check_results": {
            "headers": ["Check ID", "Check Description", "Expected", "Found", "Status"],
            "rows": [
                ["CHK-01", "All footings shown on drawing", "5", "5", "PASS"],
                ["CHK-02", "All footings in schedule", "5", "5", "PASS"],
                ["CHK-03", "Dimension accuracy (±50mm)", "Within tolerance", "Within tolerance", "PASS"],
                ["CHK-04", "Grid references match", "All match", "F3 mismatch", "FAIL"],
                ["CHK-05", "Reinforcement details", "Complete", "F4 missing", "FAIL"]
            ]
        },
        "issues": [
            "Footing F3: Grid reference shows 'B1' on drawing but 'B2' in schedule",
            "Footing F4: Reinforcement details missing from schedule"
        ],
        "recommendations": [
            "Update schedule to correct F3 grid reference to B1",
            "Add reinforcement details for F4 in schedule revision"
        ]
    }
    
    metadata = {
        "document_title": "Drawing vs Schedule Validation Report",
        "document_number": "CIV-VAL-001",
        "project_name": "XYZ Plant",
        "stage": "4 - BOQ Validation"
    }
    
    result = generate_formatted_document(data, metadata, output_format="pdf")
    print(f"✓ Generated: {result['file_path']}")
    return result


def run_all_tests():
    """Run all test cases"""
    print("\n" + "="*60)
    print("DOCUMENT FORMATTER TOOL - TEST SUITE")
    print("="*60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        test_excel_table,
        test_pdf_calculation,
        test_word_report,
        test_auto_detection,
        test_multi_table_excel,
        test_validation_report
    ]
    
    results = []
    for test_func in tests:
        try:
            result = test_func()
            results.append(("PASS", test_func.__name__, result))
        except Exception as e:
            print(f"✗ FAILED: {e}")
            results.append(("FAIL", test_func.__name__, str(e)))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    passed = sum(1 for r in results if r[0] == "PASS")
    total = len(results)
    
    for status, name, _ in results:
        icon = "✓" if status == "PASS" else "✗"
        print(f"{icon} {name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("="*60)


if __name__ == "__main__":
    run_all_tests()