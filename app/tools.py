from app.llm import generate_answer

TOOLS = [
    {'name': 'summarise_document',
     'description': 'Use when user asks for summary, overview, key points, or general understanding.'},
    {'name': 'graph_query',
     'description': 'Use when question asks about relationships, connections, interactions between entities.'},
    {'name': 'direct_qa',
     'description': 'Use for specific factual questions about values, dates, names, measurements, lab results.'}
]

def run_tool(tool_name: str, question: str) -> dict:
    if tool_name == 'summarise_document':
        return _run_summarise(question)
    elif tool_name == 'graph_query':
        from app.graph_rag import answer_via_graph_rag
        return answer_via_graph_rag(question)
    else:
        return _run_direct_qa(question)

def _run_summarise(question: str) -> dict:
    from app.embeddings import chunk_store
    if not chunk_store:
        return {'answer': 'No documents uploaded yet.', 'sources': [], 'method': 'summarise'}
    all_chunks = chunk_store[:10]
    answer = generate_answer(all_chunks, question)
    return {
        'answer': answer,
        'sources': list(set(c['source'] for c in all_chunks)),
        'method': 'summarise'
    }

def _run_direct_qa(question: str) -> dict:
    from app.rag import answer_question
    result = answer_question(question, top_k=3)
    result['method'] = 'direct_qa'
    return result
