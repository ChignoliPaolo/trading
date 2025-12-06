"""Tests for trading strategies."""
import pytest
import pandas as pd
import numpy as np
from unittest.mock import MagicMock
from ib_trader.strategies.base_strategy import BaseStrategy
from ib_trader.strategies.example_strategy import ExampleMovingAverageCrossover
from ib_trader.brokers.base_broker import BaseBroker


class MockBroker(BaseBroker):
    """Mock broker for testing strategies."""
    
    def __init__(self):
        self.orders = []
        self.positions = {}
        
    def connect(self, **kwargs):
        return True
        
    def disconnect(self):
        pass
        
    def get_account_summary(self):
        return {}
        
    def place_order(self, order_params):
        self.orders.append(order_params)
        return True
        
    def get_positions(self):
        return [{"symbol": k, "position": v} for k, v in self.positions.items()]
        
    def get_historical_data(self, symbol, period, interval, **kwargs):
        return []


def test_base_strategy_interface():
    """Test that BaseStrategy enforces the required interface."""
    # Create a concrete class that doesn't implement the abstract methods
    class IncompleteStrategy(BaseStrategy):
        pass

    # Attempting to instantiate should raise a TypeError
    with pytest.raises(TypeError) as excinfo:
        IncompleteStrategy(MockBroker())
    
    # Check that the error message mentions the missing methods
    error_msg = str(excinfo.value).lower()
    assert "abstract" in error_msg
    assert "initialize" in error_msg
    assert "on_bar" in error_msg
    assert "on_tick" in error_msg
    assert "on_order_update" in error_msg
    assert "on_position_update" in error_msg
    assert "get_signals" in error_msg


def test_example_moving_average_crossover_initialization():
    """Test initialization of the example moving average crossover strategy."""
    broker = MockBroker()
    config = {
        "symbol": "AAPL",
        "fast_ma_period": 5,
        "slow_ma_period": 10,
        "quantity": 1
    }
    
    strategy = ExampleMovingAverageCrossover(broker, config)
    
    assert strategy.symbol == "AAPL"
    assert strategy.fast_ma_period == 5
    assert strategy.slow_ma_period == 10
    assert strategy.quantity == 1
    assert not strategy.initialized
    
    # Test initialization
    assert strategy.initialize() is True
    assert strategy.initialized is True


def test_example_moving_average_crossover_signals():
    """Test signal generation of the moving average crossover strategy."""
    broker = MockBroker()
    config = {
        "symbol": "AAPL",
        "fast_ma_period": 2,
        "slow_ma_period": 4,
        "quantity": 1
    }
    
    strategy = ExampleMovingAverageCrossover(broker, config)
    strategy.initialize()
    
    # Add some price data (not enough for signals yet)
    for price in [10, 11, 12, 13, 14, 15]:
        strategy.on_bar({"symbol": "AAPL", "close": price})
    
    # Check signals (fast MA should be above slow MA)
    signals = strategy.get_signals()
    assert signals["signal"] == "buy"
    
    # Add more data to trigger a sell signal
    for price in [14, 13, 12, 11, 10]:
        strategy.on_bar({"symbol": "AAPL", "close": price})
    
    # Check signals (fast MA should be below slow MA)
    signals = strategy.get_signals()
    assert signals["signal"] == "sell"


def test_example_moving_average_crossover_trading():
    """Test trading logic of the moving average crossover strategy."""
    broker = MockBroker()
    config = {
        "symbol": "AAPL",
        "fast_ma_period": 2,
        "slow_ma_period": 4,
        "quantity": 10
    }
    
    strategy = ExampleMovingAverageCrossover(broker, config)
    strategy.initialize()
    
    # Initial state - no positions
    assert len(broker.orders) == 0
    
    # Generate a buy signal (fast MA crosses above slow MA)
    for price in [10, 11, 10, 11, 12, 13]:
        strategy.on_bar({"symbol": "AAPL", "close": price})
    
    # Should have placed a buy order
    assert len(broker.orders) == 1
    assert broker.orders[0]["action"] == "BUY"
    assert broker.orders[0]["quantity"] == 10
    
    # Simulate order fill
    strategy.on_order_update({"status": "Filled", "action": "BUY", "filled": 10})
    
    # Generate a sell signal (fast MA crosses below slow MA)
    for price in [12, 11, 10, 9, 8, 7]:
        strategy.on_bar({"symbol": "AAPL", "close": price})
    
    # Should have placed a sell order
    assert len(broker.orders) == 2
    assert broker.orders[1]["action"] == "SELL"
    assert broker.orders[1]["quantity"] == 10
