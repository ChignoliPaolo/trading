"""Tests for the Interactive Brokers implementation."""
import pytest
from unittest.mock import MagicMock, patch
from ib_trader.brokers.interactive_brokers import InteractiveBrokers, IBWrapper


def test_ib_wrapper_error_handling():
    """Test that the IBWrapper properly handles error messages."""
    wrapper = IBWrapper()
    
    # Test error handling
    test_error = (1, 200, "Test error message")
    wrapper.error(*test_error)
    
    # Check that the error was added to _error_messages
    assert len(wrapper._error_messages) == 1
    assert "Test error message" in wrapper._error_messages[0]


def test_ib_wrapper_next_valid_id():
    """Test that the IBWrapper handles nextValidId callback."""
    wrapper = IBWrapper()
    
    # Simulate nextValidId callback
    wrapper.nextValidId(123)
    
    # Check that _next_order_id was set
    assert hasattr(wrapper, '_next_order_id')
    assert wrapper._next_order_id == 123


def test_interactive_brokers_initialization():
    """Test that InteractiveBrokers initializes with the correct parameters."""
    host = "127.0.0.1"
    port = 4001
    client_id = 999
    
    with patch('ibapi.client.EClient'), patch('ibapi.wrapper.EWrapper'):
        ib = InteractiveBrokers(host=host, port=port, client_id=client_id)
        
        assert ib.host == host
        assert ib.port == port
        assert ib.client_id == client_id
        assert not ib._connected


def test_interactive_brokers_connect_success(mock_ib_connection):
    """Test successful connection to Interactive Brokers."""
    mock_client, _ = mock_ib_connection
    
    ib = InteractiveBrokers()
    result = ib.connect()
    
    assert result is True
    assert ib.is_connected() is True
    mock_client.connect.assert_called_once()


def test_interactive_brokers_connect_failure(mocker):
    """Test connection failure to Interactive Brokers."""
    # Mock the EClient to raise an exception on connect
    mock_client = mocker.MagicMock()
    mock_client.connect.side_effect = Exception("Connection failed")
    mocker.patch('ibapi.client.EClient', return_value=mock_client)
    
    ib = InteractiveBrokers()
    result = ib.connect()
    
    assert result is False
    assert not ib.is_connected()


def test_interactive_brokers_disconnect(mock_ib_connection):
    """Test disconnecting from Interactive Brokers."""
    mock_client, _ = mock_ib_connection
    
    ib = InteractiveBrokers()
    ib.connect()
    ib.disconnect()
    
    mock_client.disconnect.assert_called_once()
    assert not ib.is_connected()


def test_place_order(mock_ib_connection):
    """Test placing an order through Interactive Brokers."""
    mock_client, _ = mock_ib_connection
    
    ib = InteractiveBrokers()
    ib.connect()
    
    order_params = {
        "symbol": "AAPL",
        "sec_type": "STK",
        "exchange": "SMART",
        "currency": "USD",
        "action": "BUY",
        "order_type": "MKT",
        "quantity": 100,
        "time_in_force": "DAY"
    }
    
    result = ib.place_order(order_params)
    
    assert result is True
    mock_client.placeOrder.assert_called_once()
    
    # Check that the order parameters were passed correctly
    args, _ = mock_client.placeOrder.call_args
    assert len(args) == 3  # orderId, contract, order
    assert args[0] > 0  # orderId should be set
    assert args[1].symbol == "AAPL"
    assert args[2].action == "BUY"
    assert args[2].totalQuantity == 100
    assert args[2].orderType == "MKT"
