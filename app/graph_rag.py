from app.llm import generate_answer
from typing import List

def extract_query_entities(question: str) -> List[str]:
    from app.ner import nlp
    if nlp is None:
        return []
    doc = nlp(question)
    entities = [ent.text.strip().lower() for ent in doc.ents]
    if not entities:
        entities = [chunk.text.strip().lower()
                   for chunk in doc.noun_chunks
                   if len(chunk.text.strip()) > 2]
    return entities

def get_graph_context(question: str, max_hops: int = 2) -> dict:
    from app.graph_builder import knowledge_graph
    if knowledge_graph.number_of_nodes() == 0:
        return {'context': '', 'entities_found': [], 'graph_path': []}
    query_entities = extract_query_entities(question)
    matched_nodes = []
    for qe in query_entities:
        if knowledge_graph.has_node(qe):
            matched_nodes.append(qe)
        else:
            for node in knowledge_graph.nodes():
                if qe in node or node in qe:
                    matched_nodes.append(node)
                    break
    if not matched_nodes:
        return {'context': '', 'entities_found': [], 'graph_path': []}
    subgraph_nodes = set(matched_nodes)
    for start_node in matched_nodes:
        visited = set()
        queue = [(start_node, 0)]
        while queue:
            node, depth = queue.pop(0)
            if depth > max_hops or node in visited:
                continue
            visited.add(node)
            subgraph_nodes.add(node)
            for neighbor in knowledge_graph.neighbors(node):
                queue.append((neighbor, depth + 1))
    subgraph_edges = []
    for u, v, data in knowledge_graph.edges(data=True):
        if u in subgraph_nodes and v in subgraph_nodes:
            u_label = knowledge_graph.nodes[u].get('label', u)
            v_label = knowledge_graph.nodes[v].get('label', v)
            subgraph_edges.append({
                'from': u_label,
                'relation': data.get('relation', 'related_to'),
                'to': v_label,
                'context': data.get('sentence', '')
            })
    context_lines = []
    for edge in subgraph_edges[:20]:
        context_lines.append(
            f"{edge['from']} {edge['relation']} {edge['to']}. "
            f"Evidence: {edge['context'][:100]}"
        )
    return {
        'context': '\n'.join(context_lines),
        'entities_found': list(subgraph_nodes),
        'graph_path': subgraph_edges[:10]
    }

def answer_via_graph_rag(question: str) -> dict:
    graph_result = get_graph_context(question, max_hops=2)
    if not graph_result['context']:
        return {
            'answer': 'No graph context found. Upload a document first.',
            'sources': [],
            'graph_entities': [],
            'method': 'graph_rag'
        }
    fake_chunks = [{'text': graph_result['context'], 'source': 'knowledge_graph'}]
    answer = generate_answer(fake_chunks, question)
    return {
        'answer': answer,
        'sources': [f"{e['from']} -> {e['to']}" for e in graph_result['graph_path'][:5]],
        'graph_entities': graph_result['entities_found'][:10],
        'method': 'graph_rag'
    }
