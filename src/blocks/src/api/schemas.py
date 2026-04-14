from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime

class SessionRequest(BaseModel):
    text: str
    session_id: str
    wearable_provider: Optional[str] = None
    wearable_token: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class SessionResponse(BaseModel):
    session_id: str
    response_text: str
    diagnostics: Dict[str, Any]
    somatic_recipe: Optional[str]
    action_plan: List[str]
    snapshot_id: str
    confidence: float
    warnings: List[str] = []

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime

class AuthToken(BaseModel):
    api_key: str = Field(..., min_length=32)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600