"""
Data repository for the trading simulator.

Implements the data access layer using SQLite.
"""

import os
import sqlite3
from datetime import datetime
from typing import List, Optional
from contextlib import contextmanager

from .models import Portfolio, Trade, Position, TradeType
from .exceptions import PortfolioNotFoundError, TradeNotFoundError


# Database path
DATABASE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "simulator.db")


class SimulatorRepository:
    """
    Repository for persisting simulator data.
    
    Uses SQLite for local storage.
    """
    
    def __init__(self, db_path: str = DATABASE_PATH):
        """
        Initialize the repository.
        
        Args:
            db_path: Path to the database file
        """
        self.db_path = db_path
        self._ensure_database_exists()
    
    def _ensure_database_exists(self):
        """Ensure the database and tables exist."""
        # Create directory if it does not exist
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        # Create tables
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Portfolios table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS portfolios (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    initial_capital REAL NOT NULL DEFAULT 0,
                    user_id TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Trades table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trades (
                    id TEXT PRIMARY KEY,
                    portfolio_id TEXT NOT NULL,
                    ticker TEXT NOT NULL,
                    trade_type TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    price REAL NOT NULL,
                    fees REAL DEFAULT 0,
                    notes TEXT,
                    executed_at TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id) ON DELETE CASCADE
                )
            """)
            
            # Indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trades_portfolio
                ON trades(portfolio_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trades_ticker
                ON trades(portfolio_id, ticker)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_portfolios_user
                ON portfolios(user_id)
            """)
            
            # Migration: add user_id column if it does not exist
            try:
                cursor.execute("ALTER TABLE portfolios ADD COLUMN user_id TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    # ========================================
    # PORTFOLIO OPERATIONS
    # ========================================
    
    def create_portfolio(self, portfolio: Portfolio) -> Portfolio:
        """
        Create a new portfolio.
        
        Args:
            portfolio: Portfolio data
        
        Returns:
            Created portfolio
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO portfolios (id, name, description, initial_capital, user_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                portfolio.id,
                portfolio.name,
                portfolio.description,
                portfolio.initial_capital,
                portfolio.user_id,
                portfolio.created_at,
                portfolio.updated_at,
            ))
            conn.commit()
        
        return portfolio
    
    def get_portfolio(self, portfolio_id: str, user_id: Optional[str] = None) -> Portfolio:
        """
        Find a portfolio by ID.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            Portfolio found
        
        Raises:
            PortfolioNotFoundError: If not found or not owned by the user
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            if user_id:
                cursor.execute(
                    "SELECT * FROM portfolios WHERE id = ? AND user_id = ?",
                    (portfolio_id, user_id)
                )
            else:
                cursor.execute("SELECT * FROM portfolios WHERE id = ?", (portfolio_id,))
            
            row = cursor.fetchone()
            
            if not row:
                raise PortfolioNotFoundError(portfolio_id)
            
            return self._row_to_portfolio(row)
    
    def list_portfolios(self, user_id: Optional[str] = None) -> List[Portfolio]:
        """
        List all portfolios.
        
        Args:
            user_id: Filter by user (optional)
        
        Returns:
            List of portfolios
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            if user_id:
                cursor.execute(
                    "SELECT * FROM portfolios WHERE user_id = ? ORDER BY created_at DESC",
                    (user_id,)
                )
            else:
                cursor.execute("SELECT * FROM portfolios ORDER BY created_at DESC")
            
            rows = cursor.fetchall()
            
            return [self._row_to_portfolio(row) for row in rows]
    
    def update_portfolio(self, portfolio: Portfolio) -> Portfolio:
        """
        Update an existing portfolio.
        
        Args:
            portfolio: Updated data
        
        Returns:
            Updated portfolio
        
        Raises:
            PortfolioNotFoundError: If not found
        """
        # Check whether it exists (without filtering by user_id since it was already checked in the service)
        self.get_portfolio(portfolio.id)
        
        portfolio.updated_at = datetime.utcnow().isoformat() + "Z"
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE portfolios
                SET name = ?, description = ?, initial_capital = ?, updated_at = ?
                WHERE id = ?
            """, (
                portfolio.name,
                portfolio.description,
                portfolio.initial_capital,
                portfolio.updated_at,
                portfolio.id,
            ))
            conn.commit()
        
        return portfolio
    
    def delete_portfolio(self, portfolio_id: str, user_id: Optional[str] = None) -> bool:
        """
        Remove a portfolio and all its trades.
        
        Args:
            portfolio_id: Portfolio ID
            user_id: User ID (to check ownership)
        
        Returns:
            True if removed successfully
        
        Raises:
            PortfolioNotFoundError: If not found or not owned by the user
        """
        # Check whether it exists and belongs to the user
        self.get_portfolio(portfolio_id, user_id=user_id)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Remove trades first (manual cascade for compatibility)
            cursor.execute("DELETE FROM trades WHERE portfolio_id = ?", (portfolio_id,))
            
            # Remove portfolio
            cursor.execute("DELETE FROM portfolios WHERE id = ?", (portfolio_id,))
            conn.commit()
        
        return True
    
    def _row_to_portfolio(self, row: sqlite3.Row) -> Portfolio:
        """Convert a database row to Portfolio."""
        return Portfolio(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            initial_capital=row["initial_capital"],
            user_id=row["user_id"] if "user_id" in row.keys() else None,
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
    
    # ========================================
    # TRADE OPERATIONS
    # ========================================
    
    def create_trade(self, trade: Trade) -> Trade:
        """
        Record a new trade.
        
        Args:
            trade: Trade data
        
        Returns:
            Created trade
        """
        # Check whether the portfolio exists
        self.get_portfolio(trade.portfolio_id)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO trades 
                (id, portfolio_id, ticker, trade_type, quantity, price, fees, notes, executed_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trade.id,
                trade.portfolio_id,
                trade.ticker.upper(),
                trade.trade_type.value,
                trade.quantity,
                trade.price,
                trade.fees,
                trade.notes,
                trade.executed_at,
                trade.created_at,
            ))
            conn.commit()
        
        return trade
    
    def get_trade(self, trade_id: str) -> Trade:
        """
        Find a trade by ID.
        
        Args:
            trade_id: Trade ID
        
        Returns:
            Trade found
        
        Raises:
            TradeNotFoundError: If not found
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM trades WHERE id = ?", (trade_id,))
            row = cursor.fetchone()
            
            if not row:
                raise TradeNotFoundError(trade_id)
            
            return self._row_to_trade(row)
    
    def list_trades(
        self, 
        portfolio_id: str, 
        ticker: Optional[str] = None,
        trade_type: Optional[TradeType] = None,
        limit: Optional[int] = None
    ) -> List[Trade]:
        """
        List trades of a portfolio.
        
        Args:
            portfolio_id: Portfolio ID
            ticker: Filter by ticker (optional)
            trade_type: Filter by type (optional)
            limit: Result limit (optional)
        
        Returns:
            List of trades
        """
        query = "SELECT * FROM trades WHERE portfolio_id = ?"
        params = [portfolio_id]
        
        if ticker:
            query += " AND ticker = ?"
            params.append(ticker.upper())
        
        if trade_type:
            query += " AND trade_type = ?"
            params.append(trade_type.value)
        
        query += " ORDER BY executed_at DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [self._row_to_trade(row) for row in rows]
    
    def delete_trade(self, trade_id: str) -> bool:
        """
        Remove a trade.
        
        Args:
            trade_id: Trade ID
        
        Returns:
            True if removed successfully
        
        Raises:
            TradeNotFoundError: If not found
        """
        # Check whether it exists
        self.get_trade(trade_id)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trades WHERE id = ?", (trade_id,))
            conn.commit()
        
        return True
    
    def _row_to_trade(self, row: sqlite3.Row) -> Trade:
        """Convert a database row to Trade."""
        return Trade(
            id=row["id"],
            portfolio_id=row["portfolio_id"],
            ticker=row["ticker"],
            trade_type=TradeType(row["trade_type"]),
            quantity=row["quantity"],
            price=row["price"],
            fees=row["fees"] or 0,
            notes=row["notes"],
            executed_at=row["executed_at"],
            created_at=row["created_at"],
        )
    
    # ========================================
    # POSITION CALCULATIONS
    # ========================================
    
    def get_positions(self, portfolio_id: str) -> List[Position]:
        """
        Calculate the current positions of a portfolio.
        
        Group trades by ticker and calculate net quantity and average price.
        
        Args:
            portfolio_id: Portfolio ID
        
        Returns:
            List of positions
        """
        trades = self.list_trades(portfolio_id)
        
        # Group by ticker
        positions_map: dict = {}
        
        for trade in trades:
            ticker = trade.ticker
            
            if ticker not in positions_map:
                positions_map[ticker] = {
                    "quantity": 0,
                    "total_cost": 0.0,
                }
            
            if trade.trade_type == TradeType.BUY:
                # Buy: add quantity and cost
                old_qty = positions_map[ticker]["quantity"]
                old_cost = positions_map[ticker]["total_cost"]
                
                positions_map[ticker]["quantity"] = old_qty + trade.quantity
                positions_map[ticker]["total_cost"] = old_cost + trade.total_value
            else:
                # Sell: reduce quantity (keeps average price)
                positions_map[ticker]["quantity"] -= trade.quantity
                
                # Reduce the cost proportionally
                if positions_map[ticker]["quantity"] > 0:
                    avg_price = positions_map[ticker]["total_cost"] / (positions_map[ticker]["quantity"] + trade.quantity)
                    positions_map[ticker]["total_cost"] = avg_price * positions_map[ticker]["quantity"]
                else:
                    positions_map[ticker]["total_cost"] = 0
        
        # Convert to list of Position
        positions = []
        for ticker, data in positions_map.items():
            if data["quantity"] > 0:
                avg_price = data["total_cost"] / data["quantity"] if data["quantity"] > 0 else 0
                positions.append(Position(
                    portfolio_id=portfolio_id,
                    ticker=ticker,
                    quantity=data["quantity"],
                    avg_price=avg_price,
                    total_invested=data["total_cost"],
                ))
        
        return positions
    
    def get_total_fees(self, portfolio_id: str) -> float:
        """
        Calculate the total fees paid in a portfolio.
        
        Args:
            portfolio_id: Portfolio ID
        
        Returns:
            Total fees
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COALESCE(SUM(fees), 0) as total FROM trades WHERE portfolio_id = ?",
                (portfolio_id,)
            )
            row = cursor.fetchone()
            return row["total"] if row else 0.0
    
    def get_trade_count(self, portfolio_id: str) -> int:
        """
        Count the number of trades in a portfolio.
        
        Args:
            portfolio_id: Portfolio ID
        
        Returns:
            Number of trades
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) as count FROM trades WHERE portfolio_id = ?",
                (portfolio_id,)
            )
            row = cursor.fetchone()
            return row["count"] if row else 0
    
    def get_realized_trades(self, portfolio_id: str) -> List[dict]:
        """
        Return sell trades made for realized P&L calculation.
        
        Args:
            portfolio_id: Portfolio ID
        
        Returns:
            List of sell trades with average purchase price
        """
        sells = self.list_trades(portfolio_id, trade_type=TradeType.SELL)
        
        if not sells:
            return []
        
        # For each sale, we need to calculate the average purchase price at that moment
        # This requires sorting trades by date and calculating incrementally
        all_trades = self.list_trades(portfolio_id)
        all_trades.sort(key=lambda t: t.executed_at)
        
        realized = []
        positions_at_time: dict = {}
        
        for trade in all_trades:
            ticker = trade.ticker
            
            if ticker not in positions_at_time:
                positions_at_time[ticker] = {"qty": 0, "cost": 0.0}
            
            if trade.trade_type == TradeType.BUY:
                positions_at_time[ticker]["qty"] += trade.quantity
                positions_at_time[ticker]["cost"] += trade.total_value
            else:
                # Sell - calculate realized P&L
                if positions_at_time[ticker]["qty"] > 0:
                    avg_price = positions_at_time[ticker]["cost"] / positions_at_time[ticker]["qty"]
                    pl = (trade.price - avg_price) * trade.quantity - trade.fees
                    
                    realized.append({
                        "trade_id": trade.id,
                        "ticker": ticker,
                        "quantity": trade.quantity,
                        "sell_price": trade.price,
                        "avg_buy_price": avg_price,
                        "profit_loss": pl,
                        "executed_at": trade.executed_at,
                    })
                    
                    # Update position
                    positions_at_time[ticker]["qty"] -= trade.quantity
                    positions_at_time[ticker]["cost"] = (
                        avg_price * positions_at_time[ticker]["qty"]
                    )
        
        return realized
