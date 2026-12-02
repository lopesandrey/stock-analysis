"""
Decorators for protecting routes with authentication.

Provides @require_auth and @optional_auth for Flask endpoints.
"""

from functools import wraps
from typing import Optional, Callable

from flask import request, g, jsonify

from .jwt_utils import decode_jwt, get_user_id_from_token
from .exceptions import (
    InvalidTokenError,
    TokenExpiredError,
    UnauthorizedError,
)


def _extract_token_from_request() -> Optional[str]:
    """
    Extract JWT token from the Authorization header.
    
    Expected format: Bearer <token>
    
    Returns:
        JWT token or None
    """
    auth_header = request.headers.get("Authorization", "")
    
    if not auth_header:
        return None
    
    parts = auth_header.split()
    
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    
    return parts[1]


def _set_current_user(user_id: str, email: Optional[str] = None) -> None:
    """
    Set current user in the request context.
    
    Args:
        user_id: User ID
        email: User email
    """
    g.current_user_id = user_id
    g.current_user_email = email


def get_current_user() -> Optional[dict]:
    """
    Get current user data from the context.
    
    Returns:
        Dictionary with id and email, or None
    """
    user_id = getattr(g, "current_user_id", None)
    
    if not user_id:
        return None
    
    return {
        "id": user_id,
        "email": getattr(g, "current_user_email", None),
    }


def get_current_user_id() -> Optional[str]:
    """
    Get current user ID.
    
    Returns:
        User ID or None
    """
    return getattr(g, "current_user_id", None)


def require_auth(f: Callable) -> Callable:
    """
    Decorator that requires authentication to access the endpoint.
    
    Extract and validate the JWT token from the Authorization header.
    If valid, populates g.current_user_id and g.current_user_email.
    
    Usage:
        @app.route("/protected")
        @require_auth
        def protected_route():
            user_id = get_current_user_id()
            return {"user_id": user_id}
    
    Returns:
        401 if token is missing or invalid
        403 if token expired
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token_from_request()
        
        if not token:
            return jsonify({
                "error": "Token de autenticação não fornecido",
                "code": "UNAUTHORIZED",
            }), 401
        
        try:
            payload = decode_jwt(token)
            
            user_id = payload.get("sub")
            email = payload.get("email")
            
            if not user_id:
                return jsonify({
                    "error": "Token inválido",
                    "code": "INVALID_TOKEN",
                }), 401
            
            _set_current_user(user_id, email)
            
            return f(*args, **kwargs)
            
        except TokenExpiredError:
            return jsonify({
                "error": "Token expirado. Faça login novamente.",
                "code": "TOKEN_EXPIRED",
            }), 403
            
        except InvalidTokenError as e:
            return jsonify({
                "error": str(e),
                "code": "INVALID_TOKEN",
            }), 401
    
    return decorated


def optional_auth(f: Callable) -> Callable:
    """
    Decorator that tries to authenticate but does not require it.
    
    If a valid token is present, populates g.current_user_id.
    If missing or invalid, continues without authentication.
    
    Useful for endpoints that work with or without login,
    but may provide extra features for logged-in users.
    
    Usage:
        @app.route("/public")
        @optional_auth
        def public_route():
            user_id = get_current_user_id()
            if user_id:
                return {"message": "Hello, logged-in user!"}
            return {"message": "Hello, visitor!"}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token_from_request()
        
        if token:
            try:
                payload = decode_jwt(token)
                user_id = payload.get("sub")
                email = payload.get("email")
                
                if user_id:
                    _set_current_user(user_id, email)
                    
            except (TokenExpiredError, InvalidTokenError):
                # Invalid token, but not required
                pass
        
        return f(*args, **kwargs)
    
    return decorated


def require_admin(f: Callable) -> Callable:
    """
    Decorator that requires administrator authentication.
    
    Check whether the user has the 'admin' role in the token.
    Must be used after @require_auth.
    
    Usage:
        @app.route("/admin")
        @require_auth
        @require_admin
        def admin_route():
            return {"message": "Admin only"}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token_from_request()
        
        if not token:
            return jsonify({
                "error": "Acesso negado",
                "code": "FORBIDDEN",
            }), 403
        
        try:
            payload = decode_jwt(token)
            role = payload.get("role", "user")
            
            if role != "admin":
                return jsonify({
                    "error": "Acesso restrito a administradores",
                    "code": "FORBIDDEN",
                }), 403
            
            return f(*args, **kwargs)
            
        except (TokenExpiredError, InvalidTokenError):
            return jsonify({
                "error": "Acesso negado",
                "code": "FORBIDDEN",
            }), 403
    
    return decorated
