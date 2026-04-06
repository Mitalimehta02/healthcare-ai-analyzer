from app.tools import run_tool

def keyword_classify(question: str) -> str:
    q = question.lower()
    summary_keywords = ['summarise', 'summarize', 'summary', 'overview',
        'what is this about', 'key points', 'brief',
        'explain the document', 'main points', 'give me a summary']
    graph_keywords = ['related to', 'connection', 'interact', 'compare',
        'difference between', 'how does', 'relate',
        'link between', 'associated', 'relationship between']
    if any(kw in q for kw in summary_keywords):
        return 'summarise_document'
    if any(kw in q for kw in graph_keywords):
        return 'graph_query'
    return 'direct_qa'

def llm_classify(question: str) -> str:
    from app.llm import llm_pipeline
    prompt = (
        f'Choose one tool: summarise_document, graph_query, or direct_qa.\n'
        f'Question: {question}\nTool:'
    )
    try:
        result = llm_pipeline(prompt, max_new_tokens=10)
        raw = result[0]['generated_text'].strip().lower()
        if 'summar' in raw:
            return 'summarise_document'
        elif 'graph' in raw or 'relat' in raw:
            return 'graph_query'
        else:
            return 'direct_qa'
    except Exception as e:
        print(f'LLM classify error: {e}')
        return 'direct_qa'

def route_question(question: str, use_llm_routing: bool = False) -> dict:
    tool_name = llm_classify(question) if use_llm_routing else keyword_classify(question)
    print(f'MCP routed to: {tool_name}')
    result = run_tool(tool_name, question)
    result['tool_used'] = tool_name
    return result
