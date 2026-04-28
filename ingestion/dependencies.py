"""
ACOD — Security Dependencies
=============================
Handles API key validation for incoming hardware alerts.
"""

from fastapi import Header, HTTPException, status
from config.settings import INGESTION_API_KEY

async def validate_api_key(x_api_key: str = Header(...)):
    """
    Validates that the incoming request contains the correct X-API-Key header.
    Raises a 401 Unauthorized exception if the key is missing or incorrect.
    """
    if x_api_key != INGESTION_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    return x_api_key
