import networkx as nx
import os
import pickle

GRAPH_PATH = 'data/vectorstore/knowledge_graph.pkl'
os.makedirs('data/vectorstore', exist_ok=True)

if os.path.exists(GRAPH_PATH):
    with open(GRAPH_PATH, 'rb') as f:
        knowledge_graph = pickle.load(f)
    print(f'Loaded graph: {knowledge_graph.number_of_nodes()} nodes')
else:
    knowledge_graph = nx.DiGraph()
    print('Created new knowledge graph')

def _save_graph():
    with open(GRAPH_PATH, 'wb') as f:
        pickle.dump(knowledge_graph, f)

def build_graph_from_text(text: str, source: str) -> dict:
    from app.ner import nlp
    if nlp is None:
        return {'nodes_added': 0, 'edges_added': 0}
    doc = nlp(text[:500000])
    nodes_added = 0
    edges_added = 0
    for sent in doc.sents:
        sent_ents = [e for e in sent.ents if len(e.text.strip()) > 2]
        for ent in sent_ents:
            node_id = ent.text.strip().lower()
            if not knowledge_graph.has_node(node_id):
                knowledge_graph.add_node(
                    node_id,
                    label=ent.text.strip(),
                    type=ent.label_,
                    source=source
                )
                nodes_added += 1
        for i, ent_a in enumerate(sent_ents):
            for ent_b in sent_ents[i+1:]:
                id_a = ent_a.text.strip().lower()
                id_b = ent_b.text.strip().lower()
                if id_a != id_b and not knowledge_graph.has_edge(id_a, id_b):
                    knowledge_graph.add_edge(
                        id_a, id_b,
                        relation='co_occurs_with',
                        sentence=sent.text[:200],
                        source=source
                    )
                    edges_added += 1
    _save_graph()
    return {'nodes_added': nodes_added, 'edges_added': edges_added}

def get_graph_stats() -> dict:
    return {
        'nodes': knowledge_graph.number_of_nodes(),
        'edges': knowledge_graph.number_of_edges(),
        'node_list': list(knowledge_graph.nodes())[:20]
    }
