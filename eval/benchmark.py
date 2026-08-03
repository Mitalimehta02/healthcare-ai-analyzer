"""Evaluation harness for the Healthcare AI Analyzer NER pipeline.

Loads a gold standard dataset and measures precision, recall, and F1
against the predictions from extract_medical_entities().

Usage:
    python -m eval.benchmark
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def load_gold_standard(path: Path | None = None) -> list[dict]:
    """Load the gold standard dataset from a JSON file."""
    if path is None:
        path = Path(__file__).resolve().parent.parent / "data" / "gold_standard.json"
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def normalize(text: str) -> str:
    """Lowercase and collapse whitespace for fuzzy matching."""
    return " ".join(text.lower().split())


def compute_metrics(predicted: list[dict], expected: list[dict]) -> dict:
    """Compare predicted entities against expected and return P/R/F1.

    Matching is done on normalized (text, label) pairs.
    """
    pred_set = {(normalize(e["text"]), e["label"]) for e in predicted}
    gold_set = {(normalize(e["text"]), e["label"]) for e in expected}

    tp = len(pred_set & gold_set)
    fp = len(pred_set - gold_set)
    fn = len(gold_set - pred_set)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def run_benchmark(gold_path: Path | None = None) -> dict:
    """Run the full NER benchmark and return per-document + overall metrics."""
    # Import here to keep eval module usable without full app install
    from app.services.ner_service import extract_medical_entities

    dataset = load_gold_standard(gold_path)
    doc_results: list[dict] = []
    totals = {"tp": 0, "fp": 0, "fn": 0}

    for doc in dataset:
        predicted = extract_medical_entities(doc["text"])
        metrics = compute_metrics(predicted, doc["expected_entities"])
        doc_results.append({"id": doc["id"], **metrics})
        totals["tp"] += metrics["tp"]
        totals["fp"] += metrics["fp"]
        totals["fn"] += metrics["fn"]

    tp, fp, fn = totals["tp"], totals["fp"], totals["fn"]
    overall_p = tp / (tp + fp) if (tp + fp) else 0.0
    overall_r = tp / (tp + fn) if (tp + fn) else 0.0
    overall_f1 = 2 * overall_p * overall_r / (overall_p + overall_r) if (overall_p + overall_r) else 0.0

    return {
        "documents": doc_results,
        "overall": {
            "precision": round(overall_p, 4),
            "recall": round(overall_r, 4),
            "f1": round(overall_f1, 4),
            "total_tp": tp,
            "total_fp": fp,
            "total_fn": fn,
            "document_count": len(dataset),
        },
    }


def print_report(results: dict) -> None:
    """Print a formatted evaluation report to stdout."""
    print("=" * 60)
    print("  Healthcare AI Analyzer — NER Evaluation Report")
    print("=" * 60)
    print()

    header = f"{'Document':<14} {'Prec':>6} {'Recall':>6} {'F1':>6}  {'TP':>3} {'FP':>3} {'FN':>3}"
    print(header)
    print("-" * len(header))

    for doc in results["documents"]:
        print(
            f"{doc['id']:<14} {doc['precision']:>6.2%} {doc['recall']:>6.2%} "
            f"{doc['f1']:>6.2%}  {doc['tp']:>3} {doc['fp']:>3} {doc['fn']:>3}"
        )

    print("-" * len(header))
    o = results["overall"]
    print(
        f"{'OVERALL':<14} {o['precision']:>6.2%} {o['recall']:>6.2%} "
        f"{o['f1']:>6.2%}  {o['total_tp']:>3} {o['total_fp']:>3} {o['total_fn']:>3}"
    )
    print()
    print(f"Documents evaluated: {o['document_count']}")
    print("=" * 60)


def main() -> None:
    gold_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    results = run_benchmark(gold_path)
    print_report(results)


if __name__ == "__main__":
    main()
