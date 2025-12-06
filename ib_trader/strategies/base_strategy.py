"""Base class for all trading strategies."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from ..brokers.base_broker import BaseBroker


class BaseStrategy(ABC):
    """Abstract base class that defines the interface for all trading strategies."""

    def __init__(self, broker: BaseBroker, config: Optional[Dict[str, Any]] = None):
        """Initialize the strategy with a broker and configuration.

        Args:
            broker: An instance of a broker that implements the BaseBroker interface.
            config: A dictionary containing configuration parameters for the strategy.
        """
        self.broker = broker
        self.config = config or {}
        self.initialized = False

    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the strategy.

        This method should be called before running the strategy.

        Returns:
            bool: True if initialization was successful, False otherwise.
        """
        pass

    @abstractmethod
    def on_bar(self, data: Dict[str, Any]) -> None:
        """Process a new bar of market data.

        This method is called for each new bar of data.

        Args:
            data: A dictionary containing the market data for the current bar.
        """
        pass

    @abstractmethod
    def on_tick(self, tick_data: Dict[str, Any]) -> None:
        """Process a new tick of market data.

        This method is called for each new tick of data.

        Args:
            tick_data: A dictionary containing the tick data.
        """
        pass

    @abstractmethod
    def on_order_update(self, order_data: Dict[str, Any]) -> None:
        """Handle order updates.

        This method is called when there is an update to an order.

        Args:
            order_data: A dictionary containing the order update data.
        """
        pass

    @abstractmethod
    def on_position_update(self, position_data: Dict[str, Any]) -> None:
        """Handle position updates.

        This method is called when there is an update to a position.

        Args:
            position_data: A dictionary containing the position update data.
        """
        pass

    @abstractmethod
    def get_signals(self) -> Dict[str, Any]:
        """Get the current trading signals from the strategy.

        Returns:
            Dict[str, Any]: A dictionary containing the current signals.
        """
        pass

    def cleanup(self) -> None:
        """Clean up resources used by the strategy.

        This method should be called when the strategy is no longer needed.
        """
        pass
