from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class PredictionInput(BaseModel):
    ReviewText: str = "I absolutely loved this product, it worked perfectly!"
    Platform: str = "X (Twitter)"

class PredictionResponse(BaseModel):
    success: bool
    prediction: Any
    latency_ms: float

class HistoryLog(BaseModel):
    id: int
    timestamp: str
    input_data: Dict[str, Any]
    prediction: Any
    latency_ms: float
