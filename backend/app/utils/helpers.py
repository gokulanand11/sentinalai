"""
Utility functions for the application.
"""
from datetime import datetime, timezone
from typing import Optional
from fastapi import Request


def get_current_user_id(request: Request) -> Optional[str]:
    """Extract user ID from request headers."""
    auth_header = request.headers.get("Authorization", "")
    
    if not auth_header.startswith("Bearer "):
        return None
    
    token = auth_header.replace("Bearer ", "")
    
    from app.core.security import decode_token
    payload = decode_token(token)
    
    return payload.get("sub") if payload else None


def get_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def format_error(message: str, status_code: int = 500) -> dict:
    """Format error response."""
    return {
        "error": message,
        "status_code": status_code,
        "timestamp": get_timestamp()
    }
