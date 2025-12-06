"""Interactive Brokers API implementation."""
import os
from typing import Any, Dict, List, Optional

from ibapi.client import EClient
from ibapi.wrapper import EWrapper
from ibapi.contract import Contract
from ibapi.order import Order

from .base_broker import BaseBroker


class IBWrapper(EWrapper):
    """Wrapper for Interactive Brokers API callbacks."""

    def __init__(self):
        super().__init__()
        self._data = []
        self._error_messages = []

    def error(self, reqId, errorCode, errorString, advancedOrderRejectJson=""):
        """Handle error messages."""
        error_msg = f"Error {errorCode}: {errorString}"
        if advancedOrderRejectJson:
            error_msg += f" {advancedOrderRejectJson}"
        self._error_messages.append(error_msg)
        print(error_msg)

    def nextValidId(self, orderId: int):
        """Callback for next valid order ID."""
        self._next_order_id = orderId


class InteractiveBrokers(BaseBroker):
    """Interactive Brokers API implementation."""

    def __init__(self, host: str = "127.0.0.1", port: int = 7497, client_id: int = 1):
        """Initialize the Interactive Brokers client.

        Args:
            host: The host where TWS or IB Gateway is running.
            port: The port to connect to (7497 for TWS, 4001 for IB Gateway).
            client_id: The client ID to use for this connection.
        """
        self.host = host
        self.port = port
        self.client_id = client_id
        self.wrapper = IBWrapper()
        self.client = None
        self._connected = False

    def connect(self, **kwargs) -> bool:
        """Connect to Interactive Brokers TWS or IB Gateway."""
        try:
            if self.client is not None:
                self.disconnect()

            self.client = EClient(self.wrapper)
            self.client.connect(
                self.host,
                self.port,
                clientId=self.client_id,
            )
            self._connected = True
            return True
        except Exception as e:
            print(f"Failed to connect to IB: {e}")
            self._connected = False
            return False

    def disconnect(self) -> None:
        """Disconnect from Interactive Brokers."""
        if self.client is not None:
            self.client.disconnect()
            self._connected = False
            self.client = None

    def is_connected(self) -> bool:
        """Check if connected to IB."""
        return self._connected and self.client is not None and self.client.isConnected()

    def get_account_summary(self) -> Dict[str, Any]:
        """Get account summary from Interactive Brokers."""
        if not self.is_connected():
            raise ConnectionError("Not connected to Interactive Brokers")

        # This is a simplified example. You would typically implement this using reqAccountSummary
        # and handle the callbacks in the wrapper.
        return {"status": "Not implemented"}

    def place_order(self, order_params: Dict[str, Any]) -> bool:
        """Place an order with Interactive Brokers."""
        if not self.is_connected():
            raise ConnectionError("Not connected to Interactive Brokers")

        try:
            contract = Contract()
            contract.symbol = order_params.get("symbol", "")
            contract.secType = order_params.get("sec_type", "STK")
            contract.exchange = order_params.get("exchange", "SMART")
            contract.currency = order_params.get("currency", "USD")

            order = Order()
            order.action = order_params.get("action", "BUY")
            order.orderType = order_params.get("order_type", "MKT")
            order.totalQuantity = order_params.get("quantity", 1)
            order.tif = order_params.get("time_in_force", "DAY")

            self.client.placeOrder(
                self.wrapper._next_order_id, contract, order
            )
            return True
        except Exception as e:
            print(f"Error placing order: {e}")
            return False

    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions from Interactive Brokers."""
        if not self.is_connected():
            raise ConnectionError("Not connected to Interactive Brokers")

        # This is a simplified example. You would typically implement this using reqPositions
        # and handle the callbacks in the wrapper.
        return []

    def close_all_positions(self) -> None:
        """Close all open positions."""
        if not self.is_connected():
            raise ConnectionError("Not connected to Interactive Brokers")
            
        positions = self.get_positions()
        for position in positions:
            try:
                order_params = {
                    "symbol": position["symbol"],
                    "action": "SELL" if position["position"] > 0 else "BUY",
                    "order_type": "MKT",
                    "quantity": abs(position["position"]),
                    "time_in_force": "DAY"
                }
                self.place_order(order_params)
            except Exception as e:
                print(f"Error closing position {position}: {e}")

    def get_market_data(self, symbol: str, data_type: str = "TRADES", 
                       duration: str = "1 D", bar_size: str = "1 min") -> list:
        """Get market data for a symbol.
        
        Args:
            symbol: The symbol to get data for
            data_type: Type of data (TRADES, BID, ASK, etc.)
            duration: Amount of data to fetch (e.g., '1 D', '1 W', '1 M')
            bar_size: Size of each bar (e.g., '1 min', '5 mins', '1 hour')
            
        Returns:
            List of bars with market data
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Interactive Brokers")
            
        # In a real implementation, this would make an API call to IB
        # For now, return an empty list
        return []

    def get_historical_data(
        self, symbol: str, period: str, interval: str, **kwargs
    ) -> Any:
        """Get historical market data from Interactive Brokers."""
        if not self.is_connected():
            raise ConnectionError("Not connected to Interactive Brokers")

        # This is a simplified example. You would typically implement this using reqHistoricalData
        # and handle the callbacks in the wrapper.
        return []
