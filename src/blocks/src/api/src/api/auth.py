import os
import secrets
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)
HTTP_BEARER = HTTPBearer(auto_error=False)

VALID_API_KEYS = os.getenv("VALID_API_KEYS", "").split(",")

async def verify_api_key(api_key: str = Security(API_KEY_HEADER)) -> str:
    if not api_key or api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )
    return api_key

async def verify_bearer(
    creds: Optional[HTTPAuthorizationCredentials] = Security(HTTP_BEARER)
) -> str:
    if not creds or creds.credentials != os.getenv("JWT_SECRET", "dev_secret"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer token"
        )
    return creds.credentials