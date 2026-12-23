from typing import Literal
from pydantic import BaseModel,Field

category_type=Literal["billing","refund","subscription","technical","account","general","products","spam"]
urgency_type=Literal["low","medium","high","urgent"]

class Classification(BaseModel):
    category: category_type
    urgency: urgency_type
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str

class DraftResponse(BaseModel):
    reply:str
    cited_chunk_ids:list[str]
