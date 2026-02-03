from pydantic import BaseModel
from typing import List

class DocumentChunk(BaseModel):
    document_id: str
    text: str
    knowledge_class: str
    authority_level: int
    domain: List[str]
    mandatory: bool
