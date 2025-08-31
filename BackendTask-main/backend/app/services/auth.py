from fastapi import Header, HTTPException, status
from ..config import settings

def token_guard(x_api_token: str | None = Header(default=None, alias="X-API-TOKEN")) -> None:
    if settings.API_TOKEN and x_api_token != settings.API_TOKEN:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API token")
