"""
Business service for the trading simulator.

Contains the business logic, validations and P&L calculations.
"""

from datetime import datetime
from typing import List, Optional, Dict

from .models import (
    Portfolio, Trade, Position, PositionWithPL, 
    PortfolioSummary, TradeType
)
from .repository import SimulatorRepository
from .exceptions import (
    InsufficientFundsError,
    InsufficientPositionError,
    InvalidTickerError,
    ValidationError,
)

# Import data service for current prices
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from services.data_service import get_stock_basic


class SimulatorService:
    """
    Main trading simulator service.
    
    Responsible for:
    - Business validations
    - P&L calculations
    - Trade orchestration
    """
    
    def __init__(self, repository: Optional[SimulatorRepository] = None):
        """
        Initialize the service.
        
        Args:
            repository: Data repository (optional, creates a default one)
        """
        self.repository = repository or SimulatorRepository()
    
    # ========================================
    # PORTFOLIO OPERATIONS
    # ========================================
    
    def create_portfolio(
        self,
        name: str,
        initial_capital: float,
        description: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Portfolio:
        """
        Create a new simulation portfolio.
        
        Args:
            name: Portfolio name
            initial_capital: Initial capital in R$
            description: Optional description
            user_id: Owner user ID (required when authentication is enabled)
        
        Returns:
            Created portfolio
        
        Raises:
            ValidationError: If data is invalid
        """
        # Validations
        if not name or not name.strip():
            raise ValidationError("Nome da carteira é obrigatório", "name")
        
        if initial_capital <= 0:
            raise ValidationError("Capital inicial deve ser maior que zero", "initialCapital")
        
        portfolio = Portfolio(
            name=name.strip(),
            initial_capital=initial_capital,
            description=description.strip() if description else None,
            user_id=user_id,
        )
        
        return self.repository.create_portfolio(portfolio)
    
    def get_portfolio(self, portfolio_id: str, user_id: Optional[str] = None) -> Portfolio:
        """
        Find a portfolio by ID.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            Portfolio found
        """
        return self.repository.get_portfolio(portfolio_id, user_id=user_id)
    
    def list_portfolios(self, user_id: Optional[str] = None) -> List[Portfolio]:
        """
        List all portfolios of the user.
        
        Args:
            user_id: User ID (filters the user's portfolios)
        
        Returns:
            List of portfolios
        """
        return self.repository.list_portfolios(user_id=user_id)
    
    def update_portfolio(
        self,
        portfolio_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        initial_capital: Optional[float] = None,
        user_id: Optional[str] = None
    ) -> Portfolio:
        """
        Update an existing portfolio.
        
        Args:
            portfolio_id: Portfolio ID
            name: New name (optional)
            description: New description (optional)
            initial_capital: New initial capital (optional)
            user_id: User ID (to check ownership)
        
        Returns:
            Updated portfolio
        """
        portfolio = self.repository.get_portfolio(portfolio_id, user_id=user_id)
        
        if name is not None:
            if not name.strip():
                raise ValidationError("Nome da carteira não pode ser vazio", "name")
            portfolio.name = name.strip()
        
        if description is not None:
            portfolio.description = description.strip() if description else None
        
        if initial_capital is not None:
            if initial_capital <= 0:
                raise ValidationError("Capital inicial deve ser maior que zero", "initialCapital")
            portfolio.initial_capital = initial_capital
        
        return self.repository.update_portfolio(portfolio)
    
    def delete_portfolio(self, portfolio_id: str, user_id: Optional[str] = None) -> bool:
        """
        Remove a portfolio and all its trades.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            True if removed
        """
        return self.repository.delete_portfolio(portfolio_id, user_id=user_id)
    
    # ========================================
    # TRADE OPERATIONS
    # ========================================
    
    def create_trade(
        self,
        portfolio_id: str,
        ticker: str,
        trade_type: str,
        quantity: int,
        price: float,
        fees: float = 0.0,
        notes: Optional[str] = None,
        executed_at: Optional[str] = None,
        validate_funds: bool = True,
        user_id: Optional[str] = None
    ) -> Trade:
        """
        Record a new buy or sell trade.
        
        Args:
            portfolio_id: Portfolio ID
            ticker: Stock ticker
            trade_type: Type (BUY or SELL)
            quantity: Quantity
            price: Price per share
            fees: Fees (optional)
            notes: Notes (optional)
            executed_at: Execution date (optional, uses now if not provided)
            validate_funds: Whether to validate balance/position (default: True)
            user_id: User ID (to check portfolio ownership)
        
        Returns:
            Created trade
        
        Raises:
            ValidationError: If data is invalid
            InsufficientFundsError: If balance is insufficient for the purchase
            InsufficientPositionError: If position is insufficient for the sale
            InvalidTickerError: If the ticker does not exist
        """
        # Basic validations
        if not ticker or not ticker.strip():
            raise ValidationError("Ticker é obrigatório", "ticker")
        
        ticker = ticker.strip().upper()
        
        if trade_type not in ("BUY", "SELL"):
            raise ValidationError("Tipo deve ser BUY ou SELL", "tradeType")
        
        if quantity <= 0:
            raise ValidationError("Quantidade deve ser maior que zero", "quantity")
        
        if price <= 0:
            raise ValidationError("Preço deve ser maior que zero", "price")
        
        if fees < 0:
            raise ValidationError("Taxas não podem ser negativas", "fees")
        
        # Convert type
        trade_type_enum = TradeType.BUY if trade_type == "BUY" else TradeType.SELL
        
        # Fetch portfolio (checks ownership if user_id provided)
        portfolio = self.repository.get_portfolio(portfolio_id, user_id=user_id)
        
        # Business validations
        if validate_funds:
            if trade_type_enum == TradeType.BUY:
                # Check available balance
                cash_balance = self._calculate_cash_balance(portfolio_id)
                required = (quantity * price) + fees
                
                if required > cash_balance:
                    raise InsufficientFundsError(required, cash_balance)
            else:
                # Check available position
                position = self._get_position_for_ticker(portfolio_id, ticker)
                
                if position is None or position.quantity < quantity:
                    available = position.quantity if position else 0
                    raise InsufficientPositionError(ticker, quantity, available)
        
        # Create trade
        trade = Trade(
            portfolio_id=portfolio_id,
            ticker=ticker,
            trade_type=trade_type_enum,
            quantity=quantity,
            price=price,
            fees=fees,
            notes=notes.strip() if notes else None,
            executed_at=executed_at or (datetime.utcnow().isoformat() + "Z"),
        )
        
        return self.repository.create_trade(trade)
    
    def get_trade(self, trade_id: str, user_id: Optional[str] = None) -> Trade:
        """
        Find a trade by ID.
        
        Args:
            trade_id: Trade ID
            user_id: User ID (to check ownership)
        
        Returns:
            Trade found
        """
        return self.repository.get_trade(trade_id, user_id=user_id)
    
    def list_trades(
        self,
        portfolio_id: str,
        ticker: Optional[str] = None,
        trade_type: Optional[str] = None,
        limit: Optional[int] = None,
        user_id: Optional[str] = None
    ) -> List[Trade]:
        """
        List trades of a portfolio.
        
        Args:
            portfolio_id: Portfolio ID
            ticker: Filter by ticker
            trade_type: Filter by type (BUY/SELL)
            limit: Result limit
            user_id: User ID (to check portfolio ownership)
        
        Returns:
            List of trades
        """
        # Check portfolio ownership
        self.repository.get_portfolio(portfolio_id, user_id=user_id)
        
        type_enum = None
        if trade_type:
            type_enum = TradeType.BUY if trade_type == "BUY" else TradeType.SELL
        
        return self.repository.list_trades(
            portfolio_id=portfolio_id,
            ticker=ticker.upper() if ticker else None,
            trade_type=type_enum,
            limit=limit
        )
    
    def delete_trade(self, trade_id: str, user_id: Optional[str] = None) -> bool:
        """
        Remove a trade.
        
        Args:
            trade_id: Trade ID
            user_id: User ID (to check ownership)
        
        Returns:
            True if removed
        """
        return self.repository.delete_trade(trade_id, user_id=user_id)
    
    # ========================================
    # POSITIONS & SUMMARY
    # ========================================
    
    def get_positions(self, portfolio_id: str, user_id: Optional[str] = None) -> List[Position]:
        """
        Return the current positions of a portfolio.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            List of positions
        """
        # Check portfolio ownership
        self.repository.get_portfolio(portfolio_id, user_id=user_id)
        return self.repository.get_positions(portfolio_id)
    
    def get_positions_with_pl(self, portfolio_id: str, user_id: Optional[str] = None) -> List[PositionWithPL]:
        """
        Return positions with P&L information.
        
        Fetch current prices via API and calculate gains/losses.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            List of positions with P&L
        """
        # Check portfolio ownership
        self.repository.get_portfolio(portfolio_id, user_id=user_id)
        
        positions = self.repository.get_positions(portfolio_id)
        
        if not positions:
            return []
        
        # Fetch current prices
        current_prices = self._get_current_prices([p.ticker for p in positions])
        
        positions_with_pl = []
        for position in positions:
            current_price = current_prices.get(position.ticker, position.avg_price)
            current_value = position.quantity * current_price
            profit_loss = current_value - position.total_invested
            profit_loss_percent = (
                (profit_loss / position.total_invested * 100)
                if position.total_invested > 0 else 0
            )
            
            positions_with_pl.append(PositionWithPL(
                ticker=position.ticker,
                quantity=position.quantity,
                avg_price=position.avg_price,
                current_price=current_price,
                total_invested=position.total_invested,
                current_value=current_value,
                profit_loss=profit_loss,
                profit_loss_percent=profit_loss_percent,
            ))
        
        return positions_with_pl
    
    def get_portfolio_summary(self, portfolio_id: str, user_id: Optional[str] = None) -> PortfolioSummary:
        """
        Return consolidated summary of a portfolio.
        
        Includes all positions, total P&L, statistics, etc.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            Portfolio summary
        """
        portfolio = self.repository.get_portfolio(portfolio_id, user_id=user_id)
        positions_with_pl = self.get_positions_with_pl(portfolio_id)
        
        # Aggregate calculations
        total_invested = sum(p.total_invested for p in positions_with_pl)
        current_value = sum(p.current_value for p in positions_with_pl)
        cash_balance = self._calculate_cash_balance(portfolio_id)
        total_equity = cash_balance + current_value
        
        total_profit_loss = current_value - total_invested
        total_profit_loss_percent = (
            (total_profit_loss / total_invested * 100)
            if total_invested > 0 else 0
        )
        
        # Fees
        total_fees = self.repository.get_total_fees(portfolio_id)
        
        # Realized trades
        realized_trades = self.repository.get_realized_trades(portfolio_id)
        realized_profit_loss = sum(t["profit_loss"] for t in realized_trades)
        
        # Statistics
        total_trades = self.repository.get_trade_count(portfolio_id)
        winning_trades = len([t for t in realized_trades if t["profit_loss"] > 0])
        losing_trades = len([t for t in realized_trades if t["profit_loss"] < 0])
        win_rate = (
            (winning_trades / len(realized_trades) * 100)
            if realized_trades else 0
        )
        
        return PortfolioSummary(
            portfolio=portfolio,
            positions=positions_with_pl,
            total_invested=total_invested,
            current_value=current_value,
            cash_balance=cash_balance,
            total_equity=total_equity,
            total_profit_loss=total_profit_loss,
            total_profit_loss_percent=total_profit_loss_percent,
            realized_profit_loss=realized_profit_loss,
            total_fees_paid=total_fees,
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
        )
    
    def get_realized_trades(self, portfolio_id: str, user_id: Optional[str] = None) -> List[dict]:
        """
        Return realized sell trades with calculated P&L.

        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)

        Returns:
            List of realized trades with P&L
        """
        # Check portfolio ownership
        self.repository.get_portfolio(portfolio_id, user_id=user_id)
        return self.repository.get_realized_trades(portfolio_id)

    # ========================================
    # HELPER METHODS
    # ========================================
    
    def _calculate_cash_balance(self, portfolio_id: str) -> float:
        """
        Calculate the cash balance of a portfolio.
        
        Balance = Initial capital - Purchases + Sales - Fees
        
        Args:
            portfolio_id: Portfolio ID
        
        Returns:
            Cash balance
        """
        portfolio = self.repository.get_portfolio(portfolio_id)
        trades = self.repository.list_trades(portfolio_id)
        
        balance = portfolio.initial_capital
        
        for trade in trades:
            if trade.trade_type == TradeType.BUY:
                balance -= trade.total_with_fees
            else:
                balance += trade.total_with_fees
        
        return balance
    
    def _get_position_for_ticker(
        self, 
        portfolio_id: str, 
        ticker: str
    ) -> Optional[Position]:
        """
        Fetch the position of a specific ticker.
        
        Args:
            portfolio_id: Portfolio ID
            ticker: Stock ticker
        
        Returns:
            Position or None if there is none
        """
        positions = self.repository.get_positions(portfolio_id)
        
        for position in positions:
            if position.ticker == ticker.upper():
                return position
        
        return None
    
    def _get_current_prices(self, tickers: List[str]) -> Dict[str, float]:
        """
        Fetch current prices for a list of tickers.
        
        Uses the Brapi API to get quotes.
        
        Args:
            tickers: List of stock tickers
        
        Returns:
            Dictionary {ticker: price}
        """
        prices = {}
        
        for ticker in tickers:
            try:
                stock_data = get_stock_basic(ticker)
                if stock_data and stock_data.get("price"):
                    prices[ticker] = stock_data["price"]
            except Exception:
                # If it fails, we use 0 (will be handled by the caller)
                pass
        
        return prices
    
    def validate_ticker(self, ticker: str) -> bool:
        """
        Check whether a ticker exists on B3.
        
        Args:
            ticker: Stock ticker
        
        Returns:
            True if valid
        """
        try:
            stock_data = get_stock_basic(ticker.upper())
            return stock_data is not None and stock_data.get("price", 0) > 0
        except Exception:
            return False
    
    def get_current_price(self, ticker: str) -> Optional[float]:
        """
        Fetch the current price of a ticker.
        
        Args:
            ticker: Stock ticker
        
        Returns:
            Current price or None
        """
        try:
            stock_data = get_stock_basic(ticker.upper())
            return stock_data.get("price") if stock_data else None
        except Exception:
            return None
