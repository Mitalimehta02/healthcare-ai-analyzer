from __future__ import annotations

import logging
import os
import tempfile

import pdfplumber

logger = logging.getLogger(__name__)


def _map_header(header: str, index: int) -> str:
    h = header.lower().strip()
    if any(k in h for k in ("test", "analyte", "parameter", "investigation", "component", "exam", "assay")):
        return "test_name"
    if any(k in h for k in ("result", "value", "observed", "finding", "reading", "outcome")):
        return "value"
    if any(k in h for k in ("unit", "uom")):
        return "unit"
    if any(k in h for k in ("reference", "ref", "normal", "range", "interval")):
        return "reference_range"
    return f"col_{index}"


def parse_table_rows(headers: list[str], rows: list[list[str]]) -> list[dict]:
    col_keys = [_map_header(h, i) for i, h in enumerate(headers)]
    records: list[dict] = []
    for row in rows:
        clean_row = [str(cell).strip() if cell is not None else "" for cell in row]
        if not any(clean_row):
            continue
        record: dict[str, str] = {}
        for idx, cell in enumerate(clean_row):
            key = col_keys[idx] if idx < len(col_keys) else f"col_{idx}"
            record[key] = cell
        records.append(record)
    return records


def extract_tables(pdf_path: str) -> list[dict]:
    logger.info("Extracting tables from PDF: %s", pdf_path)
    all_records: list[dict] = []

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables() or []
                for table in tables:
                    cleaned_table: list[list[str]] = []
                    for row in table:
                        if not row:
                            continue
                        clean_row = [str(cell).strip() if cell is not None else "" for cell in row]
                        if any(clean_row):
                            cleaned_table.append(clean_row)

                    if not cleaned_table:
                        continue

                    has_header = any(_map_header(cell, i) != f"col_{i}" for i, cell in enumerate(cleaned_table[0]))
                    if has_header:
                        headers = cleaned_table[0]
                        data_rows = cleaned_table[1:]
                    else:
                        headers = []
                        data_rows = cleaned_table

                    records = parse_table_rows(headers, data_rows)
                    all_records.extend(records)
    except Exception as exc:
        logger.error("Failed to extract tables from %s: %s", pdf_path, exc)
        return []

    logger.info("Extracted %d records from %s", len(all_records), pdf_path)
    return all_records


def extract_tables_from_bytes(pdf_bytes: bytes) -> list[dict]:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(pdf_bytes)
        tmp_path = tmp.name

    try:
        return extract_tables(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
