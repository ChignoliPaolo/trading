"""Example implementation of a moving average crossover strategy."""
from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

from .base_strategy import BaseStrategy
from ..brokers.base_broker import BaseBroker


class ExampleMovingAverageCrossover(BaseStrategy):
    """A simple moving average crossover strategy.
    
    This strategy generates buy signals when the fast moving average crosses above
    the slow moving average, and sell signals when it crosses below.
    """
    
    def __init__(self, broker: BaseBroker, config: Optional[Dict[str, Any]] = None):
        """Initialize the strategy.
        
        Args:
            broker: An instance of a broker that implements the BaseBroker interface.
            config: Configuration dictionary. Expected keys:
                - symbol: The trading symbol (e.g., 'AAPL')
                - fast_ma_period: Period for fast moving average (default: 10)
                - slow_ma_period: Period for slow moving average (default: 30)
                - quantity: Number of shares to trade (default: 1)
        """
        super().__init__(broker, config)
        self.symbol = self.config.get("symbol", "")
        self.fast_ma_period = self.config.get("fast_ma_period", 10)
        self.slow_ma_period = self.config.get("slow_ma_period", 30)
        self.quantity = self.config.get("quantity", 1)
        
        # Internal state
        self.price_history = []
        self.position = 0
        self.initialized = False
    
    def initialize(self) -> bool:
        """Initialize the strategy."""
        if not self.symbol:
            print("Error: No symbol specified in config")
            return False
            
        # Load initial data or set up any required state
        self.price_history = []
        self.position = 0
        self.initialized = True
        return True
    
    def _calculate_moving_averages(self) -> tuple:
        """Calculate the moving averages based on price history.
        
        Returns:
            tuple: (fast_ma, slow_ma) or (None, None) if not enough data
        """
        if len(self.price_history) < self.slow_ma_period:
            return None, None
            
        prices = pd.Series(self.price_history)
        fast_ma = prices.rolling(window=self.fast_ma_period).mean().iloc[-1]
        slow_ma = prices.rolling(window=self.slow_ma_period).mean().iloc[-1]
        
        return fast_ma, slow_ma
    
    def on_bar(self, data: Dict[str, Any]) -> None:
        """Process a new bar of market data."""
        if not self.initialized:
            return
            
        # Update price history with the latest close price
        if "close" in data:
            self.price_history.append(data["close"])
        
        # Only proceed if we have enough data
        if len(self.price_history) < self.slow_ma_period:
            return
        
        # Calculate moving averages
        fast_ma, slow_ma = self._calculate_moving_averages()
        
        if fast_ma is None or slow_ma is None:
            return
        
        # Generate trading signals
        if fast_ma > slow_ma and self.position <= 0:
            # Buy signal: fast MA crosses above slow MA
            self._enter_long()
        elif fast_ma < slow_ma and self.position >= 0:
            # Sell signal: fast MA crosses below slow MA
            self._exit_position()
    
    def on_tick(self, tick_data: Dict[str, Any]) -> None:
        """Process a new tick of market data."""
        # This strategy doesn't use tick-by-tick data
        pass
    
    def on_order_update(self, order_data: Dict[str, Any]) -> None:
        """Handle order updates."""
        # Update position based on filled orders
        if order_data.get("status") == "Filled":
            if order_data["action"].lower() == "buy":
                self.position += order_data["filled"]
            elif order_data["action"].lower() == "sell":
                self.position -= order_data["filled"]
    
    def on_position_update(self, position_data: Dict[str, Any]) -> None:
        """Handle position updates."""
        if position_data.get("symbol") == self.symbol:
            self.position = position_data.get("position", 0)
    
    def get_signals(self) -> Dict[str, Any]:
        """Get the current trading signals."""
        if len(self.price_history) < self.slow_ma_period:
            return {"signal": "hold", "reason": "Insufficient data"}
            
        fast_ma, slow_ma = self._calculate_moving_averages()
        
        if fast_ma is None or slow_ma is None:
            return {"signal": "hold", "reason": "Insufficient data"}
        
        if fast_ma > slow_ma and self.position <= 0:
            return {"signal": "buy", "fast_ma": fast_ma, "slow_ma": slow_ma}
        elif fast_ma < slow_ma and self.position >= 0:
            return {"signal": "sell", "fast_ma": fast_ma, "slow_ma": slow_ma}
        else:
            return {"signal": "hold", "fast_ma": fast_ma, "slow_ma": slow_ma}
    
    def _enter_long(self) -> None:
        """Enter a long position."""
        if not self.initialized:
            return
            
        order_params = {
            "symbol": self.symbol,
            "action": "BUY",
            "order_type": "MKT",
            "quantity": self.quantity,
            "time_in_force": "DAY"
        }
        
        success = self.broker.place_order(order_params)
        if success:
            print(f"Placed BUY order for {self.quantity} shares of {self.symbol}")
    
    def _exit_position(self) -> None:
        """Exit the current position."""
        if not self.initialized or self.position == 0:
            return
            
        order_params = {
            "symbol": self.symbol,
            "action": "SELL",
            "order_type": "MKT",
            "quantity": abs(self.position),
            "time_in_force": "DAY"
        }
        
        success = self.broker.place_order(order_params)
        if success:
            print(f"Placed SELL order for {abs(self.position)} shares of {self.symbol}")
    
    def cleanup(self) -> None:
        """Clean up resources."""
        self.price_history = []
        self.position = 0
        self.initialized = False
