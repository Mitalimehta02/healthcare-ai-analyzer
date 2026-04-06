from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

from app.models import QuestionRequest, QuestionResponse, UploadResponse, DocumentInfoResponse
from app.rag import process_document, answer_question
from app.embeddings import get_index_stats
from app.mcp_server import route_question

app = FastAPI(
    title='Healthcare AI Analyzer',
    description='Upload medical PDFs and ask questions using RAG + LLM + Graph RAG',
    version='2.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*']
)

UPLOAD_DIR = 'data/uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs('data/vectorstore', exist_ok=True)


@app.get('/')
async def root():
    return {
        'status': 'running',
        'message': 'Healthcare AI Analyzer v2.0 with Graph RAG + MCP',
        'docs': 'http://localhost:8080/docs'
    }


@app.post('/upload', response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail='Only PDF files are supported')

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, 'wb') as f:
        shutil.copyfileobj(file.file, f)

    result = process_document(file_path, file.filename)

    if 'error' in result:
        raise HTTPException(status_code=422, detail=result['error'])

    return UploadResponse(
        filename=file.filename,
        pages=result['pages'],
        entities_found=len(result['entities']),
        message=f"Processed {result['chunks_stored']} chunks + {result.get('graph_nodes', 0)} graph nodes",
        graph_nodes=result.get('graph_nodes', 0),
        graph_edges=result.get('graph_edges', 0)
    )


@app.post('/ask', response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail='Question cannot be empty')

    result = route_question(
        question=request.question,
        use_llm_routing=request.use_llm_routing
    )

    return QuestionResponse(
        answer=result['answer'],
        sources=result.get('sources', []),
        entities=[],
        tool_used=result.get('tool_used'),
        graph_entities=result.get('graph_entities', []),
        method=result.get('method')
    )


@app.get('/documents', response_model=DocumentInfoResponse)
async def get_documents():
    stats = get_index_stats()
    from app.graph_builder import get_graph_stats
    graph_stats = get_graph_stats()
    return DocumentInfoResponse(
        total_chunks=stats['total_chunks'],
        documents=stats['documents'],
        graph_nodes=graph_stats['nodes'],
        graph_edges=graph_stats['edges']
    )


@app.get('/graph')
async def get_graph_info():
    from app.graph_builder import get_graph_stats
    return get_graph_stats()


@app.delete('/reset')
async def reset_index():
    from app.embeddings import faiss_index, chunk_store, VECTOR_STORE_PATH, CHUNK_STORE_PATH
    faiss_index.reset()
    chunk_store.clear()
    for path in [VECTOR_STORE_PATH, CHUNK_STORE_PATH]:
        if os.path.exists(path):
            os.remove(path)
    return {'message': 'Vector store and graph cleared.'}
