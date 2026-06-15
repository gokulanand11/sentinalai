"""
Authentication service.
"""
from datetime import timedelta
from typing import Optional
from app.core.security import verify_password, create_access_token
from app.models import UserModel
from app.schemas import UserRole


class AuthService:
    """Authentication business logic."""
    
    @staticmethod
    def register(name: str, email: str, password: str, role: UserRole = UserRole.ANALYST) -> dict:
        """Register a new user."""
        # Check if user already exists
        existing_user = UserModel.get_by_email(email)
        if existing_user:
            raise ValueError("Email already registered")
        
        # Create user
        user = UserModel.create(name, email, password, role)
        
        # Remove password from response
        user.pop("password", None)
        return user
    
    @staticmethod
    def login(email: str, password: str) -> Optional[tuple]:
        """Login user and return user data with token."""
        # Get user by email
        user = UserModel.get_by_email(email)
        if not user:
            return None
        
        # Verify password
        if not verify_password(password, user.get("password", "")):
            return None
        
        # Create access token
        token_data = {
            "sub": user["_id"],
            "email": user["email"],
            "role": user["role"]
        }
        access_token = create_access_token(token_data)
        
        # Remove password from response
        user.pop("password", None)
        
        return user, access_token
    
    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        """Verify JWT token and return payload."""
        from app.core.security import decode_token
        payload = decode_token(token)
        return payload
    
    @staticmethod
    def get_current_user(token: str) -> Optional[dict]:
        """Get current user from token."""
        from app.core.security import decode_token
        payload = decode_token(token)
        if not payload:
            return None
        
        user_id = payload.get("sub")
        user = UserModel.get_by_id(user_id)
        if user:
            user.pop("password", None)
        return user
