from app.embeddings import add_document_to_index, search_similar_chunks
from app.llm import generate_answer
from app.ner import extract_medical_entities, group_entities_by_type
from app.ocr import extract_text_from_pdf, clean_medical_text
from app.graph_builder import build_graph_from_text

def process_document(pdf_path: str, filename: str) -> dict:
    ocr_result = extract_text_from_pdf(pdf_path)
    text = clean_medical_text(ocr_result['text'])
    if not text:
        return {'error': 'Could not extract text from PDF'}
    entities = extract_medical_entities(text)
    grouped = group_entities_by_type(entities)
    chunks_stored = add_document_to_index(text, filename)
    graph_stats = build_graph_from_text(text, filename)
    return {
        'pages': ocr_result['pages'],
        'extraction_method': ocr_result['method'],
        'entities': entities,
        'entities_grouped': grouped,
        'chunks_stored': chunks_stored,
        'graph_nodes': graph_stats['nodes_added'],
        'graph_edges': graph_stats['edges_added'],
        'text_preview': text[:300]
    }

def answer_question(question: str, top_k: int = 3) -> dict:
    relevant_chunks = search_similar_chunks(question, top_k=top_k)
    if not relevant_chunks:
        return {'answer': 'No documents found. Please upload a PDF first.', 'sources': []}
    answer = generate_answer(relevant_chunks, question)
    sources = [chunk['text'][:150] + '...' for chunk in relevant_chunks]
    return {'answer': answer, 'sources': sources}
