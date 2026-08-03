from app.services.graph_service import aggregate_graph_stats, get_graph_context
from app.services.ner_service import extract_medical_entities


def test_aggregate_graph_stats_counts_nodes_and_edges():
    documents = [
        {"graph": {"nodes": [{"id": "diabetes"}], "edges": [{"source": "diabetes", "target": "metformin"}]}},
        {"graph": {"nodes": [{"id": "metformin"}, {"id": "hba1c"}], "edges": []}},
    ]
    assert aggregate_graph_stats(documents) == {"nodes": 3, "edges": 1}


def test_get_graph_context_returns_relationship_lines():
    documents = [
        {
            "graph": {
                "nodes": [
                    {"id": "diabetes", "label": "Diabetes", "type": "CONDITION"},
                    {"id": "metformin", "label": "Metformin", "type": "MEDICATION"},
                ],
                "edges": [
                    {
                        "source": "diabetes",
                        "target": "metformin",
                        "relation": "co_occurs_with",
                        "sentence": "Diabetes is treated with Metformin.",
                    }
                ],
            }
        }
    ]
    result = get_graph_context("How does diabetes relate to metformin?", documents)
    assert "diabetes co_occurs_with metformin" in result["context"]


def test_extract_medical_entities_finds_common_terms():
    text = "Patient has diabetes and hypertension. Currently taking metformin. HbA1c: 7.5%."
    entities = extract_medical_entities(text)
    labels = {e["text"].lower() for e in entities}
    assert "diabetes" in labels
    assert "metformin" in labels

