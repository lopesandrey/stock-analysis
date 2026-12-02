"""
Main authentication service.

Implements the business logic for magic link authentication.
"""

import logging
from typing import Optional, Tuple

from .models import User, MagicLinkToken
from .repository import UserRepository, TokenRepository
from .email_service import get_email_service, EmailServiceInterface
from .jwt_utils import generate_jwt
from .exceptions import (
    TokenNotFoundError,
    TokenExpiredError,
    TokenAlreadyUsedError,
    InvalidTokenError,
    UserNotFoundError,
    UserNotActiveError,
)

logger = logging.getLogger(__name__)


class AuthService:
    """
    Authentication service with Magic Link.
    
    Flow:
    1. User provides email
    2. System generates token and sends it by email
    3. User clicks the link
    4. System validates token and generates JWT
    """
    
    def __init__(
        self,
        user_repo: Optional[UserRepository] = None,
        token_repo: Optional[TokenRepository] = None,
        email_service: Optional[EmailServiceInterface] = None,
    ):
        """
        Initialize the service.
        
        Args:
            user_repo: User repository
            token_repo: Token repository
            email_service: Email service
        """
        self.user_repo = user_repo or UserRepository()
        self.token_repo = token_repo or TokenRepository()
        self.email_service = email_service or get_email_service()
    
    def register_user(
        self,
        email: str,
        name: str,
        phone: str,
        birth_date: str,
    ) -> Tuple[User, str]:
        """
        Register a new user and send a magic link.
        
        Required fields: email, name, phone, date of birth.
        
        Args:
            email: User email
            name: Nome completo
            phone: Telefone
            birth_date: Date of birth (format: YYYY-MM-DD)
            
        Returns:
            Tuple (user, message)
            
        Raises:
            ValueError: If email already exists or fields are invalid
        """
        email = email.lower().strip()
        
        # Check whether it already exists
        existing_user = self.user_repo.get_by_email(email)
        if existing_user:
            raise ValueError("Este email já está cadastrado. Use o login.")
        
        # Validate required fields
        if not name or not name.strip():
            raise ValueError("Nome é obrigatório")
        if not phone or not phone.strip():
            raise ValueError("Telefone é obrigatório")
        if not birth_date or not birth_date.strip():
            raise ValueError("Data de nascimento é obrigatória")
        
        # Create user
        user = User(
            email=email,
            name=name.strip(),
            phone=phone.strip(),
            birth_date=birth_date.strip(),
        )
        self.user_repo.create(user)
        logger.info(f"Novo usuário registrado: {email}")
        
        # Create and send magic link
        self.token_repo.invalidate_user_tokens(user.id)
        token = MagicLinkToken.create_for_user(user.id)
        self.token_repo.create(token)
        
        email_sent = self.email_service.send_magic_link(
            to_email=user.email,
            token=token.token,
            user_name=user.name,
        )
        
        if not email_sent:
            logger.error(f"Falha ao enviar email para {email}")
            # User was created, but email failed
            return user, "Conta criada, mas houve erro ao enviar email. Solicite novo link."
        
        return user, "Conta criada! Verifique seu email para fazer login."
    
    def request_magic_link(self, email: str) -> Tuple[bool, str]:
        """
        Request a magic link for login (existing users only).
        
        Args:
            email: Email of the registered user
            
        Returns:
            Tuple (success, message)
            
        Raises:
            UserNotFoundError: If email is not registered
        """
        email = email.lower().strip()
        
        # Fetch existing user
        user = self.user_repo.get_by_email(email)
        
        if not user:
            raise UserNotFoundError("Email não cadastrado. Faça seu registro primeiro.")
        
        if not user.is_active:
            raise UserNotActiveError("Conta desativada. Entre em contato com o suporte.")
        
        # Invalidate previous tokens
        self.token_repo.invalidate_user_tokens(user.id)
        
        # Create new token
        token = MagicLinkToken.create_for_user(user.id)
        self.token_repo.create(token)
        
        # Send email
        email_sent = self.email_service.send_magic_link(
            to_email=user.email,
            token=token.token,
            user_name=user.name,
        )
        
        if not email_sent:
            logger.error(f"Falha ao enviar email para {email}")
            return False, "Erro ao enviar email. Tente novamente."
        
        return True, "Link de acesso enviado! Verifique seu email."
    
    def verify_magic_link(self, token_str: str) -> Tuple[User, str]:
        """
        Verify magic link and generate JWT.
        
        Args:
            token_str: Token received in the link
            
        Returns:
            Tuple (user, jwt_token)
            
        Raises:
            TokenNotFoundError: Token not found
            TokenExpiredError: Token expired
            InvalidTokenError: Token already used
            UserNotFoundError: User not found
        """
        # Fetch token
        token = self.token_repo.get_by_token(token_str)
        
        if not token:
            raise TokenNotFoundError("Link inválido ou expirado")
        
        # Check whether it was already used
        if token.is_used:
            raise TokenAlreadyUsedError("Este link já foi utilizado")
        
        # Check expiration
        if token.is_expired:
            raise TokenExpiredError("Link expirado. Solicite um novo.")
        
        # Mark as used
        self.token_repo.mark_as_used(token.id)
        
        # Fetch user
        user = self.user_repo.get_by_id(token.user_id)
        
        if not user:
            raise UserNotFoundError("Usuário não encontrado")
        
        if not user.is_active:
            raise UserNotActiveError("Conta desativada")
        
        # Update last login
        self.user_repo.update_last_login(user.id)
        
        # Generate JWT
        jwt_token = generate_jwt(
            user_id=user.id,
            email=user.email,
            additional_claims={
                "name": user.name,
            },
        )
        
        logger.info(f"Login bem-sucedido: {user.email}")
        
        return user, jwt_token
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Find user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User or None
        """
        return self.user_repo.get_by_id(user_id)
    
    def get_all_users(self) -> list[User]:
        """
        [DEV ONLY] List all registered users.
        
        WARNING: This method is for development only.
        Remove in production.
        
        Returns:
            List of active users
        """
        return self.user_repo.list_all(include_inactive=False)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Find user by email.
        
        Args:
            email: User email
            
        Returns:
            User or None
        """
        return self.user_repo.get_by_email(email.lower().strip())
    
    def update_user_profile(
        self,
        user_id: str,
        name: Optional[str] = None,
        phone: Optional[str] = None,
        birth_date: Optional[str] = None,
    ) -> User:
        """
        Update user profile.
        
        Args:
            user_id: User ID
            name: Novo nome
            phone: Novo telefone
            birth_date: New date of birth
            
        Returns:
            Updated user
            
        Raises:
            UserNotFoundError: User not found
        """
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            raise UserNotFoundError("Usuário não encontrado")
        
        if name is not None:
            user.name = name
        if phone is not None:
            user.phone = phone
        if birth_date is not None:
            user.birth_date = birth_date
        
        return self.user_repo.update(user)
    
    def update_user_name(self, user_id: str, name: str) -> Optional[User]:
        """
        Update only the user's name.
        
        Args:
            user_id: User ID
            name: Novo nome
            
        Returns:
            Updated user or None if not found
        """
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            return None
        
        user.name = name
        return self.user_repo.update(user)
    
    def deactivate_user(self, user_id: str) -> bool:
        """
        Deactivate user account.
        
        Args:
            user_id: User ID
            
        Returns:
            True if deactivated successfully
        """
        # Invalidate all tokens
        self.token_repo.invalidate_user_tokens(user_id)
        
        # Deactivate user
        return self.user_repo.delete(user_id)
    
    def cleanup(self) -> int:
        """
        Clean up old expired tokens.
        
        Returns:
            Number of removed tokens
        """
        return self.token_repo.cleanup_expired()


# Global instance for use in endpoints
_auth_service: Optional[AuthService] = None


def get_auth_service() -> AuthService:
    """
    Get the authentication service instance.
    
    Returns:
        AuthService instance
    """
    global _auth_service
    
    if _auth_service is None:
        _auth_service = AuthService()
    
    return _auth_service
