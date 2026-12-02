"""
📈 Stock Buy and Sell Simulation Module

This module allows simulating trading operations to track
potential gains and losses without risking real money.
"""

from .models import Portfolio, Trade, Position, PositionWithPL, PortfolioSummary, TradeType
from .service import SimulatorService
from .repository import SimulatorRepository
from .exceptions import (
    SimulatorException,
    InsufficientFundsError,
    InsufficientPositionError,
    PortfolioNotFoundError,
    TradeNotFoundError,
    InvalidTickerError,
)

__all__ = [
    # Models
    "Portfolio",
    "Trade",
    "Position",
    "PositionWithPL",
    "PortfolioSummary",
    "TradeType",
    # Service
    "SimulatorService",
    # Repository
    "SimulatorRepository",
    # Exceptions
    "SimulatorException",
    "InsufficientFundsError",
    "InsufficientPositionError",
    "PortfolioNotFoundError",
    "TradeNotFoundError",
    "InvalidTickerError",
]
