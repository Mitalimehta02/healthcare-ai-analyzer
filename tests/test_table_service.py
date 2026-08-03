from app.services.table_service import parse_table_rows, extract_tables_from_bytes


def test_parse_table_rows_with_known_headers():
    headers = ["Test Name", "Result", "Units", "Reference Range"]
    rows = [
        ["Hemoglobin", "14.2", "g/dL", "12.0 - 16.0"],
        ["WBC", "6.5", "10^3/uL", "4.0 - 11.0"],
    ]
    records = parse_table_rows(headers, rows)
    assert len(records) == 2
    assert records[0] == {
        "test_name": "Hemoglobin",
        "value": "14.2",
        "unit": "g/dL",
        "reference_range": "12.0 - 16.0",
    }
    assert records[1]["test_name"] == "WBC"


def test_parse_table_rows_with_no_headers():
    headers = []
    rows = [
        ["Glucose", "95", "mg/dL", "70 - 99"],
    ]
    records = parse_table_rows(headers, rows)
    assert len(records) == 1
    assert records[0] == {
        "col_0": "Glucose",
        "col_1": "95",
        "col_2": "mg/dL",
        "col_3": "70 - 99",
    }


def test_parse_table_rows_handles_empty_cells_and_skips_empty_rows():
    headers = ["Test", "Value", "Unit"]
    rows = [
        [None, None, ""],
        ["Platelets", "250", None],
    ]
    records = parse_table_rows(headers, rows)
    assert len(records) == 1
    assert records[0] == {
        "test_name": "Platelets",
        "value": "250",
        "unit": "",
    }


def test_extract_tables_from_bytes_invalid_pdf():
    # Passing non-pdf bytes should safely return empty list without crashing
    records = extract_tables_from_bytes(b"not a valid pdf content")
    assert records == []
