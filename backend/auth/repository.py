"""
Repositories for persisting authentication data.

Implements SQLite database access for users and tokens.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from .models import User, MagicLinkToken
from .exceptions import UserNotFoundError, TokenNotFoundError


class UserRepository:
    """Repository for user operations in the database."""
    
    def __init__(self, db_path: str = "database/auth.db"):
        """
        Initialize the repository.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = Path(__file__).parent.parent / db_path
        self._ensure_tables()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def _ensure_tables(self) -> None:
        """Create tables if they do not exist."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT,
                    phone TEXT,
                    birth_date TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_login_at TEXT
                )
            """)
            
            # Index for email lookup
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_users_email 
                ON users(email)
            """)
            
            conn.commit()
    
    def _row_to_user(self, row: sqlite3.Row) -> User:
        """Convert a database row to User."""
        return User(
            id=row["id"],
            email=row["email"],
            name=row["name"],
            phone=row["phone"],
            birth_date=row["birth_date"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            last_login_at=row["last_login_at"],
        )
    
    def create(self, user: User) -> User:
        """
        Create a new user.
        
        Args:
            user: User data
            
        Returns:
            Created user
        """
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO users (
                    id, email, name, phone, birth_date, 
                    is_active, created_at, updated_at, last_login_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user.id,
                    user.email.lower().strip(),
                    user.name,
                    user.phone,
                    user.birth_date,
                    1 if user.is_active else 0,
                    user.created_at,
                    user.updated_at,
                    user.last_login_at,
                ),
            )
            conn.commit()
        
        return user
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """
        Find user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User found or None
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            
        if row:
            return self._row_to_user(row)
        return None
    
    def get_by_email(self, email: str) -> Optional[User]:
        """
        Find user by email.
        
        Args:
            email: User email
            
        Returns:
            User found or None
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email.lower().strip(),)
            )
            row = cursor.fetchone()
            
        if row:
            return self._row_to_user(row)
        return None
    
    def update(self, user: User) -> User:
        """
        Update a user's data.
        
        Args:
            user: User with updated data
            
        Returns:
            Updated user
        """
        user.updated_at = datetime.utcnow().isoformat() + "Z"
        
        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE users SET
                    email = ?,
                    name = ?,
                    phone = ?,
                    birth_date = ?,
                    is_active = ?,
                    updated_at = ?,
                    last_login_at = ?
                WHERE id = ?
                """,
                (
                    user.email.lower().strip(),
                    user.name,
                    user.phone,
                    user.birth_date,
                    1 if user.is_active else 0,
                    user.updated_at,
                    user.last_login_at,
                    user.id,
                ),
            )
            conn.commit()
        
        return user
    
    def update_last_login(self, user_id: str) -> None:
        """
        Update last login date.
        
        Args:
            user_id: User ID
        """
        now = datetime.utcnow().isoformat() + "Z"
        
        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE users SET
                    last_login_at = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (now, now, user_id),
            )
            conn.commit()
    
    def delete(self, user_id: str) -> bool:
        """
        Remove a user (soft delete).
        
        Args:
            user_id: User ID
            
        Returns:
            True if removed
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE users SET 
                    is_active = 0,
                    updated_at = ?
                WHERE id = ?
                """,
                (datetime.utcnow().isoformat() + "Z", user_id),
            )
            conn.commit()
            return cursor.rowcount > 0
    
    def list_all(self, include_inactive: bool = False) -> List[User]:
        """
        List all users.
        
        Args:
            include_inactive: If True, includes inactive users
            
        Returns:
            List of users
        """
        query = "SELECT * FROM users"
        if not include_inactive:
            query += " WHERE is_active = 1"
        query += " ORDER BY created_at DESC"
        
        with self._get_connection() as conn:
            cursor = conn.execute(query)
            rows = cursor.fetchall()
            
        return [self._row_to_user(row) for row in rows]
    
    def get_or_create(self, email: str) -> tuple[User, bool]:
        """
        Get an existing user or create a new one.
        
        Args:
            email: User email
            
        Returns:
            Tuple (user, created) where created indicates whether it was created
        """
        existing = self.get_by_email(email)
        if existing:
            return existing, False
        
        user = User(email=email)
        self.create(user)
        return user, True


class TokenRepository:
    """Repository for magic link tokens."""
    
    def __init__(self, db_path: str = "database/auth.db"):
        """
        Initialize the repository.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = Path(__file__).parent.parent / db_path
        self._ensure_tables()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def _ensure_tables(self) -> None:
        """Create tables if they do not exist."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS magic_link_tokens (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    token TEXT UNIQUE NOT NULL,
                    expires_at TEXT NOT NULL,
                    used_at TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)
            
            # Index for token lookup
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_tokens_token 
                ON magic_link_tokens(token)
            """)
            
            # Index for user lookup
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_tokens_user 
                ON magic_link_tokens(user_id)
            """)
            
            conn.commit()
    
    def _row_to_token(self, row: sqlite3.Row) -> MagicLinkToken:
        """Convert a database row to MagicLinkToken."""
        return MagicLinkToken(
            id=row["id"],
            user_id=row["user_id"],
            token=row["token"],
            expires_at=row["expires_at"],
            used_at=row["used_at"],
            created_at=row["created_at"],
        )
    
    def create(self, token: MagicLinkToken) -> MagicLinkToken:
        """
        Create a new token.
        
        Args:
            token: Token data
            
        Returns:
            Created token
        """
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO magic_link_tokens (
                    id, user_id, token, expires_at, used_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    token.id,
                    token.user_id,
                    token.token,
                    token.expires_at,
                    token.used_at,
                    token.created_at,
                ),
            )
            conn.commit()
        
        return token
    
    def get_by_token(self, token_str: str) -> Optional[MagicLinkToken]:
        """
        Find token by value.
        
        Args:
            token_str: Token value
            
        Returns:
            Token found or None
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM magic_link_tokens WHERE token = ?",
                (token_str,)
            )
            row = cursor.fetchone()
            
        if row:
            return self._row_to_token(row)
        return None
    
    def mark_as_used(self, token_id: str) -> bool:
        """
        Mark token as used.
        
        Args:
            token_id: Token ID
            
        Returns:
            True if marked successfully
        """
        now = datetime.utcnow().isoformat() + "Z"
        
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE magic_link_tokens SET used_at = ?
                WHERE id = ? AND used_at IS NULL
                """,
                (now, token_id),
            )
            conn.commit()
            return cursor.rowcount > 0
    
    def invalidate_user_tokens(self, user_id: str) -> int:
        """
        Invalidate all pending tokens of a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Number of invalidated tokens
        """
        now = datetime.utcnow().isoformat() + "Z"
        
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE magic_link_tokens SET used_at = ?
                WHERE user_id = ? AND used_at IS NULL
                """,
                (now, user_id),
            )
            conn.commit()
            return cursor.rowcount
    
    def cleanup_expired(self, days_old: int = 7) -> int:
        """
        Remove old expired tokens.
        
        Args:
            days_old: Days after which a token is considered old
            
        Returns:
            Number of removed tokens
        """
        cutoff = (datetime.utcnow() - timedelta(days=days_old)).isoformat() + "Z"
        
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                DELETE FROM magic_link_tokens 
                WHERE created_at < ? AND used_at IS NOT NULL
                """,
                (cutoff,),
            )
            conn.commit()
            return cursor.rowcount


# Additional import at the top
from datetime import timedelta
