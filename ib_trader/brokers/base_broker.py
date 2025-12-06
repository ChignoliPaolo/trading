"""Base class for all broker implementations."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseBroker(ABC):
    """Abstract base class that defines the interface for all brokers."""

    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """Connect to the broker's API.

        Returns:
            bool: True if connection was successful, False otherwise.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from the broker's API."""
        pass

    @abstractmethod
    def get_account_summary(self) -> Dict[str, Any]:
        """Get the account summary.

        Returns:
            Dict[str, Any]: Account summary information.
        """
        pass

    @abstractmethod
    def place_order(self, order_params: Dict[str, Any]) -> bool:
        """Place an order.

        Args:
            order_params: Dictionary containing order parameters.

        Returns:
            bool: True if order was placed successfully, False otherwise.
        """
        pass

    @abstractmethod
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get all open positions.

        Returns:
            List[Dict[str, Any]]: List of open positions.
        """
        pass

    @abstractmethod
    def get_historical_data(
        self, symbol: str, period: str, interval: str, **kwargs
    ) -> Any:
        """Get historical market data.

        Args:
            symbol: The symbol to get data for.
            period: The time period to get data for (e.g., '1d', '1mo', '1y').
            interval: The interval between data points (e.g., '1m', '1h', '1d').
            **kwargs: Additional parameters specific to the broker.

        Returns:
            Any: The historical data in a format specific to the implementation.
        """
        pass
