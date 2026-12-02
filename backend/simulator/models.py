"""
Data models for the trading simulator.

Uses dataclasses to represent the system entities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional
import uuid


class TradeType(Enum):
    """Type of trading operation."""
    BUY = "BUY"
    SELL = "SELL"


@dataclass
class Portfolio:
    """
    Represents a simulation portfolio.
    
    Attributes:
        id: Unique identifier (UUID)
        name: Portfolio name
        description: Optional description
        initial_capital: Initial capital in R$
        user_id: Owner user ID
        created_at: Creation date
        updated_at: Last update date
    """
    name: str
    initial_capital: float
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    description: Optional[str] = None
    user_id: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "initialCapital": self.initial_capital,
            "userId": self.user_id,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Portfolio":
        """Create instance from dictionary."""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data["name"],
            description=data.get("description"),
            initial_capital=data.get("initialCapital", data.get("initial_capital", 0)),
            user_id=data.get("userId", data.get("user_id")),
            created_at=data.get("createdAt", data.get("created_at", datetime.utcnow().isoformat() + "Z")),
            updated_at=data.get("updatedAt", data.get("updated_at", datetime.utcnow().isoformat() + "Z")),
        )


@dataclass
class Trade:
    """
    Represents a buy or sell trade.
    
    Attributes:
        id: Unique identifier (UUID)
        portfolio_id: Portfolio ID
        ticker: Stock ticker (e.g. PETR4)
        trade_type: Trade type (BUY/SELL)
        quantity: Number of shares
        price: Price per share
        total_value: Total trade value
        fees: Fees (brokerage, etc)
        notes: Notes
        executed_at: Execution date/time
        created_at: Record date
    """
    portfolio_id: str
    ticker: str
    trade_type: TradeType
    quantity: int
    price: float
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    fees: float = 0.0
    notes: Optional[str] = None
    executed_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    @property
    def total_value(self) -> float:
        """Calculate the total trade value."""
        return self.quantity * self.price
    
    @property
    def total_with_fees(self) -> float:
        """Calcula o valor total incluindo taxas."""
        if self.trade_type == TradeType.BUY:
            return self.total_value + self.fees
        return self.total_value - self.fees
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "portfolioId": self.portfolio_id,
            "ticker": self.ticker,
            "tradeType": self.trade_type.value,
            "quantity": self.quantity,
            "price": round(self.price, 2),
            "totalValue": round(self.total_value, 2),
            "fees": round(self.fees, 2),
            "notes": self.notes,
            "executedAt": self.executed_at,
            "createdAt": self.created_at,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Trade":
        """Create instance from dictionary."""
        trade_type_str = data.get("tradeType", data.get("trade_type", "BUY"))
        trade_type = TradeType(trade_type_str) if isinstance(trade_type_str, str) else trade_type_str
        
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            portfolio_id=data.get("portfolioId", data.get("portfolio_id", "")),
            ticker=data["ticker"].upper(),
            trade_type=trade_type,
            quantity=int(data["quantity"]),
            price=float(data["price"]),
            fees=float(data.get("fees", 0)),
            notes=data.get("notes"),
            executed_at=data.get("executedAt", data.get("executed_at", datetime.utcnow().isoformat() + "Z")),
            created_at=data.get("createdAt", data.get("created_at", datetime.utcnow().isoformat() + "Z")),
        )


@dataclass
class Position:
    """
    Represents a current position in an asset.
    
    Attributes:
        portfolio_id: Portfolio ID
        ticker: Stock ticker
        quantity: Number of shares
        avg_price: Average purchase price
        total_invested: Total invested
    """
    portfolio_id: str
    ticker: str
    quantity: int
    avg_price: float
    total_invested: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "portfolioId": self.portfolio_id,
            "ticker": self.ticker,
            "quantity": self.quantity,
            "avgPrice": round(self.avg_price, 2),
            "totalInvested": round(self.total_invested, 2),
        }


@dataclass
class PositionWithPL:
    """
    Position with Profit/Loss information.
    
    Attributes:
        ticker: Stock ticker
        quantity: Number of shares
        avg_price: Average purchase price
        current_price: Current price
        total_invested: Total invested
        current_value: Current value of the position
        profit_loss: P&L in R$
        profit_loss_percent: P&L in %
    """
    ticker: str
    quantity: int
    avg_price: float
    current_price: float
    total_invested: float
    current_value: float
    profit_loss: float
    profit_loss_percent: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "ticker": self.ticker,
            "quantity": self.quantity,
            "avgPrice": round(self.avg_price, 2),
            "currentPrice": round(self.current_price, 2),
            "totalInvested": round(self.total_invested, 2),
            "currentValue": round(self.current_value, 2),
            "profitLoss": round(self.profit_loss, 2),
            "profitLossPercent": round(self.profit_loss_percent, 2),
        }


@dataclass
class PortfolioSummary:
    """
    Consolidated summary of a portfolio.
    
    Attributes:
        portfolio: Portfolio data
        positions: List of positions with P&L
        total_invested: Total invested in open positions
        current_value: Current value of positions
        cash_balance: Cash balance
        total_equity: Total equity (positions + cash)
        total_profit_loss: Total P&L in R$
        total_profit_loss_percent: Total P&L in %
        total_fees_paid: Total fees paid
        total_trades: Total number of trades
        winning_trades: Number of winning trades
        losing_trades: Number of losing trades
        win_rate: Hit rate (%)
        updated_at: Update date/time
    """
    portfolio: Portfolio
    positions: List[PositionWithPL]
    total_invested: float
    current_value: float
    cash_balance: float
    total_equity: float
    total_profit_loss: float
    total_profit_loss_percent: float
    total_fees_paid: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    realized_profit_loss: float = 0.0
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "portfolio": self.portfolio.to_dict(),
            "positions": [p.to_dict() for p in self.positions],
            "summary": {
                "totalInvested": round(self.total_invested, 2),
                "currentValue": round(self.current_value, 2),
                "cashBalance": round(self.cash_balance, 2),
                "totalEquity": round(self.total_equity, 2),
                "totalProfitLoss": round(self.total_profit_loss, 2),
                "totalProfitLossPercent": round(self.total_profit_loss_percent, 2),
                "realizedProfitLoss": round(self.realized_profit_loss, 2),
                "totalFeesPaid": round(self.total_fees_paid, 2),
                "totalTrades": self.total_trades,
                "winningTrades": self.winning_trades,
                "losingTrades": self.losing_trades,
                "winRate": round(self.win_rate, 1),
            },
            "updatedAt": self.updated_at,
        }
