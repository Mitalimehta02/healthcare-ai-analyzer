from __future__ import annotations

import logging
from collections import defaultdict, deque

import networkx as nx

from app.services.ner_service import extract_query_terms, get_nlp

log = logging.getLogger(__name__)


def build_graph_from_text(text: str, source: str) -> dict:
    nlp = get_nlp()
    document = nlp(text[:500000])
    graph = nx.Graph()

    for sentence in document.sents:
        entities = [entity for entity in sentence.ents if len(entity.text.strip()) > 2]
        for entity in entities:
            node_id = entity.text.strip().lower()
            if not graph.has_node(node_id):
                graph.add_node(node_id, label=entity.text.strip(), type=entity.label_, source=source)
        for index, entity_a in enumerate(entities):
            for entity_b in entities[index + 1 :]:
                node_a = entity_a.text.strip().lower()
                node_b = entity_b.text.strip().lower()
                if node_a == node_b:
                    continue
                graph.add_edge(
                    node_a,
                    node_b,
                    relation="co_occurs_with",
                    sentence=sentence.text[:240],
                    source=source,
                )

    graph_data = {
        "nodes": [{"id": node_id, **attributes} for node_id, attributes in graph.nodes(data=True)],
        "edges": [{"source": src, "target": dst, **attributes} for src, dst, attributes in graph.edges(data=True)],
    }
    return {"graph": graph_data, "nodes_added": graph.number_of_nodes(), "edges_added": graph.number_of_edges()}


def restore_graph(documents: list[dict]) -> nx.Graph:
    graph = nx.Graph()
    for document in documents:
        graph_payload = document.get("graph", {})
        for node in graph_payload.get("nodes", []):
            node_id = node["id"]
            attributes = {key: value for key, value in node.items() if key != "id"}
            graph.add_node(node_id, **attributes)
        for edge in graph_payload.get("edges", []):
            graph.add_edge(
                edge["source"],
                edge["target"],
                **{key: value for key, value in edge.items() if key not in {"source", "target"}},
            )
    return graph


def get_graph_context(question: str, documents: list[dict], max_hops: int = 2) -> dict:
    graph = restore_graph(documents)
    if graph.number_of_nodes() == 0:
        return {"context": "", "entities_found": [], "sources": []}

    matched_nodes: list[str] = []
    for term in extract_query_terms(question):
        if graph.has_node(term):
            matched_nodes.append(term)
            continue
        for node_id in graph.nodes:
            if term in node_id or node_id in term:
                matched_nodes.append(node_id)
                break

    if not matched_nodes:
        return {"context": "", "entities_found": [], "sources": []}

    reachable = set(matched_nodes)
    for seed in matched_nodes:
        frontier = deque([(seed, 0)])
        seen: set[str] = set()
        while frontier:
            current, depth = frontier.popleft()
            if current in seen or depth > max_hops:
                continue
            seen.add(current)
            reachable.add(current)
            for neighbor in graph.neighbors(current):
                frontier.append((neighbor, depth + 1))

    lines: list[str] = []
    sources: list[str] = []
    for source_node, target_node, attributes in graph.edges(data=True):
        if source_node not in reachable or target_node not in reachable:
            continue
        sentence = attributes.get("sentence", "")
        lines.append(f"{source_node} {attributes.get('relation', 'related_to')} {target_node}. Evidence: {sentence}")
        sources.append(f"{source_node} -> {target_node}")

    return {"context": "\n".join(lines[:20]), "entities_found": list(reachable)[:20], "sources": sources[:10]}


def aggregate_graph_stats(documents: list[dict]) -> dict:
    counts = defaultdict(int)
    for document in documents:
        graph_payload = document.get("graph", {})
        counts["nodes"] += len(graph_payload.get("nodes", []))
        counts["edges"] += len(graph_payload.get("edges", []))
    return {"nodes": counts["nodes"], "edges": counts["edges"]}
