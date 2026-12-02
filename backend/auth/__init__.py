"""
Authentication module with Magic Link.

This module implements passwordless authentication using magic links
sent by email.
"""

from .models import User, MagicLinkToken
from .repository import UserRepository, TokenRepository
from .service import AuthService
from .decorators import require_auth, optional_auth, get_current_user, get_current_user_id
from .exceptions import (
    AuthenticationError,
    TokenNotFoundError,
    TokenExpiredError,
    TokenAlreadyUsedError,
    UserNotFoundError,
    UserNotActiveError,
    InvalidTokenError,
)

__all__ = [
    # Models
    "User",
    "MagicLinkToken",
    # Repositories
    "UserRepository",
    "TokenRepository",
    # Service
    "AuthService",
    # Decorators
    "require_auth",
    "optional_auth",
    "get_current_user",
    "get_current_user_id",
    # Exceptions
    "AuthenticationError",
    "TokenNotFoundError",
    "TokenExpiredError",
    "TokenAlreadyUsedError",
    "UserNotFoundError",
    "UserNotActiveError",
    "InvalidTokenError",
]
