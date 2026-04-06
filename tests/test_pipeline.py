import requests

BASE_URL = "http://localhost:8080"

# Test 1: health check
r = requests.get(f"{BASE_URL}/")
print("Health:", r.json())

# Test 2: upload PDF
with open("sample_report.pdf", "rb") as f:
    r = requests.post(f"{BASE_URL}/upload", files={"file": f})
    print("Upload:", r.json())

# Test 3: ask question
r = requests.post(f"{BASE_URL}/ask",
    json={"question": "What medications is the patient taking?"})
print("Answer:", r.json()["answer"])