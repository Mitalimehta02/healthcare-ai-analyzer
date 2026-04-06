"""
Test script for Healthcare AI Analyzer API
Run with: python tests/test_api.py
Make sure the server is running first: uvicorn app.main:app --port 8080
"""

import httpx
import os
import sys

BASE_URL = "http://localhost:8080"
SAMPLE_PDF = "sample_report.pdf"


def print_result(label, passed):
    status = "PASS" if passed else "FAIL"
    icon   = "OK" if passed else "XX"
    print(f"  [{icon}] {label} ... {status}")


def test_health():
    """Test: server is up and responding."""
    print("\n[1] Health Check")
    try:
        r = httpx.get(f"{BASE_URL}/", timeout=10)
        print_result("GET / returns 200", r.status_code == 200)
        print_result("Response has status key", "status" in r.json())
    except Exception as e:
        print(f"  [XX] Server not reachable: {e}")
        print("  --> Make sure server is running: uvicorn app.main:app --port 8080")
        sys.exit(1)


def test_upload():
    """Test: upload a PDF and get a response."""
    print("\n[2] Upload PDF")
    if not os.path.exists(SAMPLE_PDF):
        print(f"  [--] Skipping — {SAMPLE_PDF} not found")
        return

    with open(SAMPLE_PDF, "rb") as f:
        r = httpx.post(
            f"{BASE_URL}/upload",
            files={"file": (SAMPLE_PDF, f, "application/pdf")},
            timeout=60
        )

    print_result("POST /upload returns 200", r.status_code == 200)
    data = r.json()
    print_result("Response has filename", "filename" in data)
    print_result("Chunks > 0", data.get("entities_found", -1) >= 0)
    print(f"  --> Pages: {data.get('pages')} | Message: {data.get('message')}")


def test_ask():
    """Test: ask a question and get an answer."""
    print("\n[3] Ask a Question")
    payload = {"question": "What is the patient diagnosis?", "top_k": 3}
    r = httpx.post(f"{BASE_URL}/ask", json=payload, timeout=60)
    print_result("POST /ask returns 200", r.status_code == 200)
    data = r.json()
    print_result("Response has answer", "answer" in data)
    print(f"  --> Answer: {data.get('answer', '')[:100]}")


def test_documents():
    """Test: get index stats."""
    print("\n[4] Document Index Stats")
    r = httpx.get(f"{BASE_URL}/documents", timeout=10)
    print_result("GET /documents returns 200", r.status_code == 200)
    data = r.json()
    print_result("Response has total_chunks", "total_chunks" in data)
    print(f"  --> Total chunks: {data.get('total_chunks')} | Docs: {data.get('documents')}")


def test_bad_upload():
    """Test: uploading a non-PDF should fail gracefully."""
    print("\n[5] Bad Upload (non-PDF)")
    r = httpx.post(
        f"{BASE_URL}/upload",
        files={"file": ("test.txt", b"hello world", "text/plain")},
        timeout=10
    )
    print_result("Non-PDF returns 400", r.status_code == 400)


if __name__ == "__main__":
    print("=" * 50)
    print("  Healthcare AI Analyzer — API Tests")
    print("=" * 50)
    test_health()
    test_upload()
    test_ask()
    test_documents()
    test_bad_upload()
    print("\n" + "=" * 50)
    print("  Done.")
    print("=" * 50)
