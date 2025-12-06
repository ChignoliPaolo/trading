"""Tests for the base broker interface."""
import pytest
from ib_trader.brokers.base_broker import BaseBroker


def test_base_broker_interface():
    """Test that BaseBroker enforces the required interface."""
    # Create a concrete class that doesn't implement the abstract methods
    class IncompleteBroker(BaseBroker):
        pass

    # Attempting to instantiate should raise a TypeError
    with pytest.raises(TypeError) as excinfo:
        IncompleteBroker()
    
    # Check that the error message mentions the missing methods
    error_msg = str(excinfo.value).lower()
    assert "abstract" in error_msg
    assert "connect" in error_msg
    assert "disconnect" in error_msg
    assert "place_order" in error_msg
    assert "get_positions" in error_msg
    assert "get_historical_data" in error_msg


def test_base_broker_abstract_methods():
    """Test that all abstract methods are properly defined in the base class."""
    # Create a concrete class that implements all abstract methods
    class TestBroker(BaseBroker):
        def connect(self, **kwargs):
            return True
            
        def disconnect(self):
            pass
            
        def get_account_summary(self):
            return {}
            
        def place_order(self, order_params):
            return True
            
        def get_positions(self):
            return []
            
        def get_historical_data(self, symbol, period, interval, **kwargs):
            return []
    
    # Should be able to instantiate without errors
    broker = TestBroker()
    assert broker.connect() is True
