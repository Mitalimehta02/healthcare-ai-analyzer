from pydantic import BaseModel
from typing import List, Optional

class QuestionRequest(BaseModel):
    question: str
    top_k: int = 3
    use_llm_routing: bool = False

class QuestionResponse(BaseModel):
    answer: str
    sources: List[str]
    entities: Optional[List[dict]] = []
    tool_used: Optional[str] = None
    graph_entities: Optional[List[str]] = []
    method: Optional[str] = None

class UploadResponse(BaseModel):
    filename: str
    pages: int
    entities_found: int
    message: str
    graph_nodes: Optional[int] = 0
    graph_edges: Optional[int] = 0

class EntityResponse(BaseModel):
    text: str
    label: str

class DocumentInfoResponse(BaseModel):
    total_chunks: int
    documents: List[str]
    graph_nodes: Optional[int] = 0
    graph_edges: Optional[int] = 0
