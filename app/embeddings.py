from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
import faiss
import numpy as np
import os
import pickle

print('Loading embedding model...')
EMBED_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
VECTOR_DIM = 384

VECTOR_STORE_PATH = 'data/vectorstore/faiss.index'
CHUNK_STORE_PATH  = 'data/vectorstore/chunks.pkl'

os.makedirs('data/vectorstore', exist_ok=True)

def _load_or_create_index():
    if os.path.exists(VECTOR_STORE_PATH) and os.path.exists(CHUNK_STORE_PATH):
        index = faiss.read_index(VECTOR_STORE_PATH)
        with open(CHUNK_STORE_PATH, 'rb') as f:
            chunks = pickle.load(f)
        print(f'Loaded existing index with {index.ntotal} vectors')
        return index, chunks
    return faiss.IndexFlatL2(VECTOR_DIM), []

faiss_index, chunk_store = _load_or_create_index()

def _save_index():
    os.makedirs('data/vectorstore', exist_ok=True)
    faiss.write_index(faiss_index, VECTOR_STORE_PATH)
    with open(CHUNK_STORE_PATH, 'wb') as f:
        pickle.dump(chunk_store, f)

def split_text_into_chunks(text: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
        separators=['\n\n', '\n', '. ', ' ', '']
    )
    return splitter.split_text(text)

def add_document_to_index(text: str, filename: str) -> int:
    chunks = split_text_into_chunks(text)
    if not chunks:
        return 0
    vectors = EMBED_MODEL.encode(chunks, show_progress_bar=False)
    vectors = np.array(vectors, dtype=np.float32)
    faiss_index.add(vectors)
    for chunk in chunks:
        chunk_store.append({'text': chunk, 'source': filename})
    _save_index()
    return len(chunks)

def search_similar_chunks(question: str, top_k: int = 3) -> list:
    if faiss_index.ntotal == 0:
        return []
    query_vec = EMBED_MODEL.encode([question])
    query_vec = np.array(query_vec, dtype=np.float32)
    distances, indices = faiss_index.search(query_vec, min(top_k, faiss_index.ntotal))
    results = []
    for idx in indices[0]:
        if idx != -1:
            results.append(chunk_store[idx])
    return results

def get_index_stats() -> dict:
    sources = list(set(c['source'] for c in chunk_store))
    return {'total_chunks': faiss_index.ntotal, 'documents': sources}
