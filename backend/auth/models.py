"""
Data models for authentication.

Uses dataclasses to represent users and tokens.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
import uuid
import secrets


@dataclass
class User:
    """
    Represents a system user.
    
    Attributes:
        id: Unique identifier (UUID)
        email: User email (unique)
        name: User name
        phone: User phone
        birth_date: Date of birth (format: YYYY-MM-DD)
        is_active: Whether the user is active
        created_at: Creation date
        updated_at: Last update date
        last_login_at: Last login date
    """
    email: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: Optional[str] = None
    phone: Optional[str] = None
    birth_date: Optional[str] = None  # Format: YYYY-MM-DD
    is_active: bool = True
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    last_login_at: Optional[str] = None
    
    def to_dict(self, include_sensitive: bool = False) -> dict:
        """
        Convert to dictionary.
        
        Args:
            include_sensitive: If True, includes sensitive fields
        """
        data = {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "phone": self.phone,
            "birthDate": self.birth_date,
            "isActive": self.is_active,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at,
            "lastLoginAt": self.last_login_at,
        }
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create instance from dictionary."""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            email=data["email"].lower().strip(),
            name=data.get("name"),
            phone=data.get("phone", data.get("telefone")),
            birth_date=data.get("birthDate", data.get("birth_date", data.get("dataNascimento"))),
            is_active=data.get("isActive", data.get("is_active", True)),
            created_at=data.get("createdAt", data.get("created_at", datetime.utcnow().isoformat() + "Z")),
            updated_at=data.get("updatedAt", data.get("updated_at", datetime.utcnow().isoformat() + "Z")),
            last_login_at=data.get("lastLoginAt", data.get("last_login_at")),
        )
    
    def update(self, **kwargs) -> "User":
        """Update user fields."""
        for key, value in kwargs.items():
            if hasattr(self, key) and value is not None:
                setattr(self, key, value)
        self.updated_at = datetime.utcnow().isoformat() + "Z"
        return self


@dataclass
class MagicLinkToken:
    """
    Token for authentication via Magic Link.
    
    Attributes:
        id: Unique identifier (UUID)
        user_id: Associated user ID
        token: Secret token (hash)
        expires_at: Expiration date
        used_at: Date it was used (None if not used)
        created_at: Creation date
    """
    user_id: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    token: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    expires_at: str = field(
        default_factory=lambda: (datetime.utcnow() + timedelta(minutes=15)).isoformat() + "Z"
    )
    used_at: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    @property
    def is_expired(self) -> bool:
        """Check whether the token has expired."""
        expires = datetime.fromisoformat(self.expires_at.replace("Z", "+00:00"))
        now = datetime.utcnow().replace(tzinfo=expires.tzinfo)
        return now > expires
    
    @property
    def is_used(self) -> bool:
        """Check whether the token was already used."""
        return self.used_at is not None
    
    @property
    def is_valid(self) -> bool:
        """Check whether the token is valid (not expired and not used)."""
        return not self.is_expired and not self.is_used
    
    def mark_as_used(self) -> "MagicLinkToken":
        """Marca o token como usado."""
        self.used_at = datetime.utcnow().isoformat() + "Z"
        return self
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "userId": self.user_id,
            "expiresAt": self.expires_at,
            "usedAt": self.used_at,
            "createdAt": self.created_at,
            # Token is not included for security
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "MagicLinkToken":
        """Create instance from dictionary."""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            user_id=data.get("userId", data.get("user_id", "")),
            token=data.get("token", secrets.token_urlsafe(32)),
            expires_at=data.get("expiresAt", data.get("expires_at")),
            used_at=data.get("usedAt", data.get("used_at")),
            created_at=data.get("createdAt", data.get("created_at", datetime.utcnow().isoformat() + "Z")),
        )
    
    @classmethod
    def create_for_user(cls, user_id: str, expiration_minutes: int = 15) -> "MagicLinkToken":
        """
        Create a new token for a user.
        
        Args:
            user_id: User ID
            expiration_minutes: Minutes until expiration (default: 15)
        """
        return cls(
            user_id=user_id,
            expires_at=(datetime.utcnow() + timedelta(minutes=expiration_minutes)).isoformat() + "Z",
        )
