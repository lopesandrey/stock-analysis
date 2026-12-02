"""
Custom exceptions for the authentication module.
"""


class AuthenticationError(Exception):
    """Base authentication error."""
    
    def __init__(self, message: str = "Erro de autenticação"):
        self.message = message
        super().__init__(self.message)


class TokenNotFoundError(AuthenticationError):
    """Token not found in the database."""
    
    def __init__(self, message: str = "Token não encontrado"):
        super().__init__(message)


class TokenExpiredError(AuthenticationError):
    """Token expirado."""
    
    def __init__(self, message: str = "Token expirado"):
        super().__init__(message)


class InvalidTokenError(AuthenticationError):
    """Invalid or malformed token."""
    
    def __init__(self, message: str = "Token inválido"):
        super().__init__(message)


class UserNotFoundError(AuthenticationError):
    """User not found."""
    
    def __init__(self, message: str = "Usuário não encontrado"):
        super().__init__(message)


class UserAlreadyExistsError(AuthenticationError):
    """User already exists."""
    
    def __init__(self, message: str = "Usuário já cadastrado"):
        super().__init__(message)


class UserNotActiveError(AuthenticationError):
    """User is not active."""
    
    def __init__(self, message: str = "Conta desativada"):
        super().__init__(message)


class TokenAlreadyUsedError(AuthenticationError):
    """Token has already been used."""
    
    def __init__(self, message: str = "Este link já foi utilizado"):
        super().__init__(message)


class UnauthorizedError(AuthenticationError):
    """Unauthorized access."""
    
    def __init__(self, message: str = "Acesso não autorizado"):
        super().__init__(message)
