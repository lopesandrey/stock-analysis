"""
Utilities for generating and validating JWT.

Uses PyJWT for JWT token operations.
"""

import os
from datetime import datetime, timedelta
from typing import Optional

import jwt

from .exceptions import InvalidTokenError, TokenExpiredError


# Default settings
DEFAULT_SECRET = "change-this-secret-in-production"
DEFAULT_ALGORITHM = "HS256"
DEFAULT_EXPIRATION_HOURS = 168  # 7 days


def get_jwt_config() -> dict:
    """
    Get JWT settings from the environment.
    
    Returns:
        Dictionary with secret, algorithm and expiration
    """
    return {
        "secret": os.getenv("JWT_SECRET", DEFAULT_SECRET),
        "algorithm": os.getenv("JWT_ALGORITHM", DEFAULT_ALGORITHM),
        "expiration_hours": int(os.getenv("JWT_EXPIRATION_HOURS", DEFAULT_EXPIRATION_HOURS)),
    }


def generate_jwt(
    user_id: str,
    email: str,
    additional_claims: Optional[dict] = None,
    expiration_hours: Optional[int] = None,
) -> str:
    """
    Generate a JWT token for the user.
    
    Args:
        user_id: User ID
        email: User email
        additional_claims: Additional claims to include in the token
        expiration_hours: Hours until expiration (uses default if not provided)
        
    Returns:
        JWT token as string
    """
    config = get_jwt_config()
    
    exp_hours = expiration_hours or config["expiration_hours"]
    expiration = datetime.utcnow() + timedelta(hours=exp_hours)
    
    payload = {
        "sub": user_id,  # Subject (user ID)
        "email": email,
        "iat": datetime.utcnow(),  # Issued at
        "exp": expiration,  # Expiration
        "type": "access",  # Token type
    }
    
    if additional_claims:
        payload.update(additional_claims)
    
    token = jwt.encode(
        payload,
        config["secret"],
        algorithm=config["algorithm"],
    )
    
    return token


def decode_jwt(token: str) -> dict:
    """
    Decode and validate a JWT token.
    
    Args:
        token: JWT token as string
        
    Returns:
        Token payload as dictionary
        
    Raises:
        InvalidTokenError: If the token is invalid
        TokenExpiredError: If the token has expired
    """
    config = get_jwt_config()
    
    try:
        payload = jwt.decode(
            token,
            config["secret"],
            algorithms=[config["algorithm"]],
        )
        return payload
        
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Token JWT expirado")
        
    except jwt.InvalidTokenError as e:
        raise InvalidTokenError(f"Token JWT inválido: {str(e)}")


def get_user_id_from_token(token: str) -> str:
    """
    Extract the user ID from a JWT token.
    
    Args:
        token: JWT token
        
    Returns:
        User ID (token subject)
        
    Raises:
        InvalidTokenError: If the token is invalid or has no subject
    """
    payload = decode_jwt(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise InvalidTokenError("Token não contém ID do usuário")
    
    return user_id


def get_email_from_token(token: str) -> str:
    """
    Extract the user email from a JWT token.
    
    Args:
        token: JWT token
        
    Returns:
        User email
        
    Raises:
        InvalidTokenError: If the token is invalid or has no email
    """
    payload = decode_jwt(token)
    
    email = payload.get("email")
    if not email:
        raise InvalidTokenError("Token não contém email do usuário")
    
    return email


def is_token_valid(token: str) -> bool:
    """
    Check whether a JWT token is valid.
    
    Args:
        token: JWT token
        
    Returns:
        True if valid, False otherwise
    """
    try:
        decode_jwt(token)
        return True
    except (InvalidTokenError, TokenExpiredError):
        return False


def refresh_token_if_needed(
    token: str,
    refresh_threshold_hours: int = 24,
) -> Optional[str]:
    """
    Renew the token if it is close to expiring.
    
    Args:
        token: Current JWT token
        refresh_threshold_hours: Remaining hours to consider renewal
        
    Returns:
        New token if renewed, None if not needed
    """
    try:
        payload = decode_jwt(token)
        
        exp_timestamp = payload.get("exp")
        if not exp_timestamp:
            return None
        
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        remaining = exp_datetime - datetime.utcnow()
        
        if remaining.total_seconds() < (refresh_threshold_hours * 3600):
            # Token is close to expiring, generate a new one
            return generate_jwt(
                user_id=payload["sub"],
                email=payload["email"],
            )
        
        return None
        
    except (InvalidTokenError, TokenExpiredError):
        return None
