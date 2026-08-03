from eval.benchmark import compute_metrics, load_gold_standard, normalize


def test_normalize_collapses_whitespace_and_lowercases():
    assert normalize("  HbA1c  8.4% ") == "hba1c 8.4%"


def test_compute_metrics_perfect_match():
    predicted = [{"text": "diabetes", "label": "CONDITION"}]
    expected = [{"text": "diabetes", "label": "CONDITION"}]
    metrics = compute_metrics(predicted, expected)
    assert metrics["precision"] == 1.0
    assert metrics["recall"] == 1.0
    assert metrics["f1"] == 1.0
    assert metrics["tp"] == 1
    assert metrics["fp"] == 0
    assert metrics["fn"] == 0


def test_compute_metrics_partial_match():
    predicted = [
        {"text": "diabetes", "label": "CONDITION"},
        {"text": "aspirin", "label": "MEDICATION"},
    ]
    expected = [
        {"text": "diabetes", "label": "CONDITION"},
        {"text": "metformin", "label": "MEDICATION"},
    ]
    metrics = compute_metrics(predicted, expected)
    assert metrics["tp"] == 1
    assert metrics["fp"] == 1
    assert metrics["fn"] == 1
    assert metrics["precision"] == 0.5
    assert metrics["recall"] == 0.5


def test_compute_metrics_empty_predictions():
    predicted = []
    expected = [{"text": "diabetes", "label": "CONDITION"}]
    metrics = compute_metrics(predicted, expected)
    assert metrics["precision"] == 0.0
    assert metrics["recall"] == 0.0
    assert metrics["f1"] == 0.0


def test_load_gold_standard_returns_list():
    dataset = load_gold_standard()
    assert isinstance(dataset, list)
    assert len(dataset) >= 1
    assert "text" in dataset[0]
    assert "expected_entities" in dataset[0]
