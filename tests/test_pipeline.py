from app.services.graph_service import aggregate_graph_stats, get_graph_context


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
