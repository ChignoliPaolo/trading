"""Pytest configuration and fixtures for testing the trading system."""
import os
import pytest
from typing import Dict, Any


@pytest.fixture
def test_config() -> Dict[str, Any]:
    """Return a test configuration dictionary."""
    return {
        "broker": {
            "name": "interactive_brokers",
            "host": "127.0.0.1",
            "port": 4001,  # Use a different port for testing
            "client_id": 999  # Use a different client ID for testing
        },
        "strategy": {
            "name": "moving_average_crossover",
            "symbol": "AAPL",
            "fast_ma_period": 5,
            "slow_ma_period": 10,
            "quantity": 1
        },
        "logging": {
            "level": "WARNING",  # Reduce logging during tests
            "file": "test_trading.log",
            "console": False
        },
        "paper_trading": True,
        "data": {
            "history_days": 5,
            "interval": "1d"
        }
    }


@pytest.fixture
def mock_ib_connection(mocker):
    """Mock the Interactive Brokers connection."""
    # Mock the EClient and EWrapper
    mock_client = mocker.MagicMock()
    mock_wrapper = mocker.MagicMock()
    
    # Mock the connection to always succeed
    mock_client.connect.return_value = True
    mock_client.isConnected.return_value = True
    
    # Mock the EClient and EWrapper classes
    mocker.patch('ibapi.client.EClient', return_value=mock_client)
    mocker.patch('ibapi.wrapper.EWrapper', return_value=mock_wrapper)
    
    return mock_client, mock_wrapper
