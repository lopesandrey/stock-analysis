"""
Custom exceptions for the trading simulator.
"""


class SimulatorException(Exception):
    """Base exception for the simulator."""
    
    def __init__(self, message: str, code: str = "SIMULATOR_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "error": self.message,
            "code": self.code,
        }


class PortfolioNotFoundError(SimulatorException):
    """Portfolio not found."""
    
    def __init__(self, portfolio_id: str):
        super().__init__(
            message=f"Carteira não encontrada: {portfolio_id}",
            code="PORTFOLIO_NOT_FOUND"
        )
        self.portfolio_id = portfolio_id


class TradeNotFoundError(SimulatorException):
    """Trade not found."""
    
    def __init__(self, trade_id: str):
        super().__init__(
            message=f"Operação não encontrada: {trade_id}",
            code="TRADE_NOT_FOUND"
        )
        self.trade_id = trade_id


class InsufficientFundsError(SimulatorException):
    """Insufficient balance for the operation."""
    
    def __init__(self, required: float, available: float):
        super().__init__(
            message=f"Saldo insuficiente. Necessário: R$ {required:.2f}, Disponível: R$ {available:.2f}",
            code="INSUFFICIENT_FUNDS"
        )
        self.required = required
        self.available = available


class InsufficientPositionError(SimulatorException):
    """Insufficient position for sale."""
    
    def __init__(self, ticker: str, required: int, available: int):
        super().__init__(
            message=f"Posição insuficiente em {ticker}. Necessário: {required}, Disponível: {available}",
            code="INSUFFICIENT_POSITION"
        )
        self.ticker = ticker
        self.required = required
        self.available = available


class InvalidTickerError(SimulatorException):
    """Invalid or not found ticker."""
    
    def __init__(self, ticker: str):
        super().__init__(
            message=f"Ticker inválido ou não encontrado: {ticker}",
            code="INVALID_TICKER"
        )
        self.ticker = ticker


class ValidationError(SimulatorException):
    """Data validation error."""
    
    def __init__(self, message: str, field: str = None):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR"
        )
        self.field = field
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        result = super().to_dict()
        if self.field:
            result["field"] = self.field
        return result
