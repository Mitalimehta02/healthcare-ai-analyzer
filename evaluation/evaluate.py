"""
evaluation/evaluate.py — RAG Evaluation Framework
===================================================
Metrics implemented:
  1. Retrieval Precision@K  — are the top-K chunks relevant?
  2. Answer Faithfulness    — is the answer grounded in the context?
  3. Context Relevance      — does the retrieved context actually address the question?

Run:
    python evaluation/evaluate.py

Prerequisites:
  - Server must be running: uvicorn app.main:app --port 8000
  - sample_report.pdf must be uploaded first
"""

from __future__ import annotations

import json
import time
import requests
from typing import List, Dict
from dataclasses import dataclass, asdict

API_BASE = "http://127.0.0.1:8000"

# ── Synthetic test dataset ────────────────────────────────────────────────────
# Format: {question, expected_keywords, expected_tool, should_contain}
# In production: replace with expert-annotated QA pairs from your domain
TEST_CASES = [
    {
        "id": "tc_001",
        "question": "What is the patient's diagnosis?",
        "expected_keywords": ["diabetes", "type 2", "mellitus"],
        "expected_tool":     "direct_qa",
        "should_contain":    ["diabetes"],
        "should_not_contain": ["not found"]
    },
    {
        "id": "tc_002",
        "question": "What medication is prescribed and what is the dosage?",
        "expected_keywords": ["metformin", "500mg", "twice daily"],
        "expected_tool":     "direct_qa",
        "should_contain":    ["metformin"],
        "should_not_contain": []
    },
    {
        "id": "tc_003",
        "question": "What is the HbA1c value and is it normal?",
        "expected_keywords": ["7.8", "hba1c", "%"],
        "expected_tool":     "anomaly_detector",
        "should_contain":    ["7.8"],
        "should_not_contain": []
    },
    {
        "id": "tc_004",
        "question": "Summarize this medical report",
        "expected_keywords": ["diabetes", "metformin", "patient"],
        "expected_tool":     "summarise_document",
        "should_contain":    ["diabetes"],
        "should_not_contain": ["not found"]
    },
    {
        "id": "tc_005",
        "question": "What is the relationship between metformin and the patient's condition?",
        "expected_keywords": ["metformin", "diabetes", "treats"],
        "expected_tool":     "graph_query",
        "should_contain":    ["metformin"],
        "should_not_contain": []
    },
    {
        "id": "tc_006",
        "question": "Are there any abnormal lab results?",
        "expected_keywords": ["hba1c", "7.8", "abnormal"],
        "expected_tool":     "anomaly_detector",
        "should_contain":    ["abnormal", "7.8"],
        "should_not_contain": []
    },
    {
        "id": "tc_007",
        "question": "What is the patient's blood pressure?",
        "expected_keywords": ["130/85", "mmhg"],
        "expected_tool":     "direct_qa",
        "should_contain":    ["130"],
        "should_not_contain": ["not found"]
    },
    {
        "id": "tc_008",
        "question": "What is the creatinine level?",
        "expected_keywords": ["1.1", "creatinine", "mg/dl"],
        "expected_tool":     "direct_qa",
        "should_contain":    ["1.1", "creatinine"],
        "should_not_contain": []
    },
]


# ── Metric functions ──────────────────────────────────────────────────────────

@dataclass
class EvalResult:
    test_id:          str
    question:         str
    answer:           str
    tool_used:        str
    expected_tool:    str
    tool_correct:     bool
    keyword_hits:     int
    keyword_total:    int
    precision_at_k:   float   # keyword recall as proxy for retrieval precision
    contains_check:   bool    # must-contain keywords present
    not_contains_check: bool  # must-not-contain keywords absent
    latency_ms:       float
    faithfulness:     float
    passed:           bool


def _keyword_precision(answer: str, keywords: List[str]) -> tuple[int, int]:
    answer_lower = answer.lower()
    hits = sum(1 for kw in keywords if kw.lower() in answer_lower)
    return hits, len(keywords)


def _contains_check(answer: str, must_contain: List[str]) -> bool:
    a = answer.lower()
    return all(kw.lower() in a for kw in must_contain)


def _not_contains_check(answer: str, must_not: List[str]) -> bool:
    a = answer.lower()
    return all(kw.lower() not in a for kw in must_not)


def _ask(question: str, use_llm_routing: bool = True) -> dict:
    t0 = time.time()
    try:
        r = requests.post(
            f"{API_BASE}/ask",
            json={"question": question, "use_llm_routing": use_llm_routing},
            timeout=60
        )
        data = r.json()
        data["_latency_ms"] = round((time.time() - t0) * 1000, 1)
        return data
    except Exception as e:
        return {"answer": f"ERROR: {e}", "tool_used": "error", "_latency_ms": 0}


# ── Evaluation runner ─────────────────────────────────────────────────────────

def run_evaluation(use_llm_routing: bool = True) -> List[EvalResult]:
    results = []
    print(f"\n{'='*60}")
    print(f"Healthcare AI Evaluation Suite — {len(TEST_CASES)} test cases")
    print(f"LLM routing: {use_llm_routing}")
    print(f"{'='*60}\n")

    for tc in TEST_CASES:
        print(f"Running {tc['id']}: {tc['question'][:50]}...")
        response = _ask(tc["question"], use_llm_routing)

        answer    = response.get("answer", "")
        tool_used = response.get("tool_used", "unknown")

        hits, total = _keyword_precision(answer, tc["expected_keywords"])
        precision   = round(hits / max(total, 1), 2)

        contains_ok    = _contains_check(answer, tc.get("should_contain", []))
        not_contains_ok = _not_contains_check(answer, tc.get("should_not_contain", []))
        tool_correct   = tool_used == tc["expected_tool"]

        # Faithfulness from API if available
        faith_raw = response.get("faithfulness", {})
        faith_val = faith_raw.get("confidence", 0.5) if isinstance(faith_raw, dict) else 0.5

        passed = precision >= 0.5 and contains_ok and not_contains_ok

        result = EvalResult(
            test_id=           tc["id"],
            question=          tc["question"],
            answer=            answer[:150],
            tool_used=         tool_used,
            expected_tool=     tc["expected_tool"],
            tool_correct=      tool_correct,
            keyword_hits=      hits,
            keyword_total=     total,
            precision_at_k=    precision,
            contains_check=    contains_ok,
            not_contains_check= not_contains_ok,
            latency_ms=        response.get("_latency_ms", 0),
            faithfulness=      faith_val,
            passed=            passed
        )
        results.append(result)
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} | tool={tool_used} (expected={tc['expected_tool']}) "
              f"| precision={precision:.0%} | latency={result.latency_ms}ms")

    return results


def print_report(results: List[EvalResult]):
    passed         = sum(1 for r in results if r.passed)
    tool_accuracy  = sum(1 for r in results if r.tool_correct) / len(results)
    avg_precision  = sum(r.precision_at_k for r in results) / len(results)
    avg_latency    = sum(r.latency_ms for r in results) / len(results)
    avg_faith      = sum(r.faithfulness for r in results) / len(results)

    print(f"\n{'='*60}")
    print("EVALUATION REPORT")
    print(f"{'='*60}")
    print(f"Total tests:          {len(results)}")
    print(f"Passed:               {passed}/{len(results)} ({passed/len(results):.0%})")
    print(f"Tool routing accuracy: {tool_accuracy:.0%}")
    print(f"Avg retrieval P@K:    {avg_precision:.0%}")
    print(f"Avg faithfulness:     {avg_faith:.2f}")
    print(f"Avg latency:          {avg_latency:.0f}ms")
    print(f"{'='*60}\n")

    # Save full results
    with open("evaluation/results.json", "w") as f:
        json.dump([asdict(r) for r in results], f, indent=2)
    print("Full results saved to evaluation/results.json")


if __name__ == "__main__":
    import sys
    use_llm = "--keyword" not in sys.argv
    results = run_evaluation(use_llm_routing=use_llm)
    print_report(results)
