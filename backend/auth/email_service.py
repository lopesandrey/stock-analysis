"""
Email sending service for authentication.

Implements an abstraction for different email providers.
"""

import os
import logging
from abc import ABC, abstractmethod
from typing import Optional

logger = logging.getLogger(__name__)


class EmailServiceInterface(ABC):
    """Abstract interface for email services."""
    
    @abstractmethod
    def send_magic_link(
        self,
        to_email: str,
        token: str,
        user_name: Optional[str] = None,
    ) -> bool:
        """
        Send email with magic link.
        
        Args:
            to_email: Recipient email
            token: Magic link token
            user_name: User name (optional)
            
        Returns:
            True if sent successfully
        """
        pass


class ConsoleEmailService(EmailServiceInterface):
    """
    Email service for development.
    
    Prints the link to the console instead of sending email.
    """
    
    def __init__(self, frontend_url: Optional[str] = None):
        """
        Initialize the service.
        
        Args:
            frontend_url: Frontend base URL
        """
        self.frontend_url = frontend_url or os.getenv(
            "FRONTEND_URL", 
            "http://localhost:8888"
        )
    
    def send_magic_link(
        self,
        to_email: str,
        token: str,
        user_name: Optional[str] = None,
    ) -> bool:
        """Imprime magic link no console."""
        magic_link = f"{self.frontend_url}/auth/verify?token={token}"
        
        name = user_name or to_email.split("@")[0]
        
        print("\n" + "=" * 60)
        print("📧 MAGIC LINK EMAIL (Development Mode)")
        print("=" * 60)
        print(f"To: {to_email}")
        print(f"Subject: Seu link de acesso - B3 Analysis")
        print("-" * 60)
        print(f"Olá {name}!")
        print()
        print("Você solicitou acesso ao B3 Analysis.")
        print("Clique no link abaixo para fazer login:")
        print()
        print(f"🔗 {magic_link}")
        print()
        print("Este link expira em 15 minutos.")
        print("Se você não solicitou este acesso, ignore este email.")
        print("=" * 60 + "\n")
        
        logger.info(f"Magic link gerado para {to_email}: {magic_link}")
        
        return True


class ResendEmailService(EmailServiceInterface):
    """
    Email service using Resend.
    
    Requires the Resend API key configured in RESEND_API_KEY.
    Docs: https://resend.com/docs
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        from_email: Optional[str] = None,
        frontend_url: Optional[str] = None,
    ):
        """
        Initialize the service.
        
        Args:
            api_key: Resend API key
            from_email: Sender email
            frontend_url: Frontend base URL
        """
        self.api_key = api_key or os.getenv("RESEND_API_KEY")
        self.from_email = from_email or os.getenv(
            "EMAIL_FROM", 
            "B3 Analysis <noreply@example.com>"
        )
        self.frontend_url = frontend_url or os.getenv(
            "FRONTEND_URL",
            "http://localhost:8888"
        )
        
        if not self.api_key:
            logger.warning("RESEND_API_KEY não configurada, usando modo console")
    
    def _get_email_html(
        self,
        magic_link: str,
        user_name: str,
    ) -> str:
        """Generate the email HTML."""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Acesse sua conta</title>
        </head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
                     background-color: #f4f4f5; margin: 0; padding: 20px;">
            <div style="max-width: 480px; margin: 0 auto; background: white; 
                        border-radius: 12px; padding: 40px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                
                <div style="text-align: center; margin-bottom: 32px;">
                    <h1 style="color: #18181b; font-size: 24px; margin: 0;">
                        📊 B3 Analysis
                    </h1>
                </div>
                
                <p style="color: #3f3f46; font-size: 16px; line-height: 1.6;">
                    Olá <strong>{user_name}</strong>!
                </p>
                
                <p style="color: #3f3f46; font-size: 16px; line-height: 1.6;">
                    Você solicitou acesso ao B3 Analysis. Clique no botão abaixo para fazer login:
                </p>
                
                <div style="text-align: center; margin: 32px 0;">
                    <a href="{magic_link}" 
                       style="display: inline-block; background-color: #2563eb; color: white;
                              text-decoration: none; padding: 14px 32px; border-radius: 8px;
                              font-weight: 600; font-size: 16px;">
                        Acessar minha conta
                    </a>
                </div>
                
                <p style="color: #71717a; font-size: 14px; line-height: 1.5;">
                    Ou copie e cole este link no navegador:
                </p>
                <p style="color: #2563eb; font-size: 14px; word-break: break-all;">
                    {magic_link}
                </p>
                
                <hr style="border: none; border-top: 1px solid #e4e4e7; margin: 32px 0;">
                
                <p style="color: #a1a1aa; font-size: 12px; line-height: 1.5;">
                    Este link expira em <strong>15 minutos</strong>.<br>
                    Se você não solicitou este acesso, pode ignorar este email.
                </p>
            </div>
        </body>
        </html>
        """
    
    def send_magic_link(
        self,
        to_email: str,
        token: str,
        user_name: Optional[str] = None,
    ) -> bool:
        """Envia email via Resend API."""
        if not self.api_key:
            # Fallback to console if not configured
            console_service = ConsoleEmailService(self.frontend_url)
            return console_service.send_magic_link(to_email, token, user_name)
        
        try:
            import requests
            
            magic_link = f"{self.frontend_url}/auth/verify?token={token}"
            name = user_name or to_email.split("@")[0]
            
            response = requests.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": self.from_email,
                    "to": [to_email],
                    "subject": "Seu link de acesso - B3 Analysis",
                    "html": self._get_email_html(magic_link, name),
                },
                timeout=10,
            )
            
            if response.status_code == 200:
                logger.info(f"Email enviado para {to_email}")
                return True
            else:
                logger.error(f"Erro ao enviar email: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Erro ao enviar email: {str(e)}")
            return False


def get_email_service() -> EmailServiceInterface:
    """
    Return the appropriate email service based on configuration.
    
    Returns:
        Email service instance
    """
    provider = os.getenv("EMAIL_PROVIDER", "console").lower()
    
    if provider == "resend":
        return ResendEmailService()
    
    return ConsoleEmailService()
