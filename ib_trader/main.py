"""Main entry point for the IB Trader application."""
import os
import sys
import yaml
import logging
from typing import Dict, Any, Optional

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("trading.log")
    ]
)
logger = logging.getLogger(__name__)

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ib_trader.brokers.interactive_brokers import InteractiveBrokers
from ib_trader.strategies import ExampleMovingAverageCrossover


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from a YAML file.
    
    Args:
        config_path: Path to the configuration file.
        
    Returns:
        Dictionary containing the configuration.
    """
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        raise


def initialize_broker(config: Dict[str, Any]) -> InteractiveBrokers:
    """Initialize and connect to the broker.
    
    Args:
        config: Broker configuration dictionary.
        
    Returns:
        Initialized broker instance.
    """
    try:
        broker_config = config.get("broker", {})
        broker = InteractiveBrokers(
            host=broker_config.get("host", "127.0.0.1"),
            port=broker_config.get("port", 7497),
            client_id=broker_config.get("client_id", 1)
        )
        
        if not broker.connect():
            raise ConnectionError("Failed to connect to Interactive Brokers")
            
        logger.info("Successfully connected to Interactive Brokers")
        return broker
        
    except Exception as e:
        logger.error(f"Failed to initialize broker: {e}")
        raise


def initialize_strategy(strategy_name: str, broker: InteractiveBrokers, 
                      config: Dict[str, Any]) -> Any:
    """Initialize the selected trading strategy.
    
    Args:
        strategy_name: Name of the strategy to initialize.
        broker: Initialized broker instance.
        config: Strategy configuration.
        
    Returns:
        Initialized strategy instance.
    """
    strategy_map = {
        "moving_average_crossover": ExampleMovingAverageCrossover
    }
    
    if strategy_name not in strategy_map:
        raise ValueError(f"Unknown strategy: {strategy_name}")
    
    strategy_config = config.get("strategy", {})
    strategy = strategy_map[strategy_name](broker, strategy_config)
    
    if not strategy.initialize():
        raise RuntimeError(f"Failed to initialize strategy: {strategy_name}")
    
    logger.info(f"Successfully initialized strategy: {strategy_name}")
    return strategy


def main():
    """Main application entry point."""
    try:
        # Load configuration
        config_path = os.path.join("config", "trading_config.yaml")
        if not os.path.exists(config_path):
            config_path = os.path.join("config", "local_config.yaml")
            
        if not os.path.exists(config_path):
            raise FileNotFoundError(
                f"Configuration file not found. Please create {config_path}"
            )
            
        config = load_config(config_path)
        
        # Set up logging
        log_config = config.get("logging", {})
        log_level = getattr(logging, log_config.get("level", "INFO").upper())
        logging.getLogger().setLevel(log_level)
        
        # Initialize broker
        broker = initialize_broker(config)
        
        # Initialize strategy
        strategy_name = config.get("strategy", {}).get("name")
        if not strategy_name:
            raise ValueError("No strategy specified in configuration")
            
        strategy = initialize_strategy(strategy_name, broker, config)
        
        # Main trading loop
        logger.info("Starting trading loop. Press Ctrl+C to exit.")
        
        try:
            import time
            from datetime import datetime, time as dt_time, timedelta
            
            # Trading hours (in server time, adjust timezone if needed)
            MARKET_OPEN = dt_time(9, 30)  # 9:30 AM ET
            MARKET_CLOSE = dt_time(16, 0)  # 4:00 PM ET
            
            # Main trading loop
            while True:
                # Check connection status and reconnect if needed
                if not broker.is_connected():
                    logger.warning("Not connected to broker. Attempting to reconnect...")
                    if not broker.connect():
                        logger.error("Failed to reconnect to broker. Retrying in 60 seconds...")
                        time.sleep(60)
                        continue
                
                current_time = datetime.now().time()
                
                # Check if market is open
                if MARKET_OPEN <= current_time <= MARKET_CLOSE:
                    try:
                        # Get current market data
                        market_data = broker.get_market_data(
                            symbol=config["strategy"]["symbol"],
                            data_type="TRADES",
                            duration="1 D",
                            bar_size="1 min"
                        )
                        
                        if market_data:
                            # Get the latest bar
                            latest_bar = market_data[-1]
                            
                            # Log the current price
                            logger.info(f"Processing bar: {latest_bar}")
                            
                            # Update strategy with latest market data
                            strategy.on_bar({
                                "symbol": config["strategy"]["symbol"],
                                "timestamp": latest_bar["time"],
                                "open": latest_bar["open"],
                                "high": latest_bar["high"],
                                "low": latest_bar["low"],
                                "close": latest_bar["close"],
                                "volume": latest_bar["volume"]
                            })
                            
                            # Get current signals
                            signals = strategy.get_signals()
                            logger.info(f"Current signals: {signals}")
                            
                            # Log current positions
                            positions = broker.get_positions()
                            logger.info(f"Current positions: {positions}")
                        
                    except Exception as e:
                        logger.error(f"Error in trading loop: {e}", exc_info=True)
                        
                    # Wait for the next bar (1 minute)
                    time.sleep(60)
                else:
                    # Outside market hours
                    if current_time > MARKET_CLOSE:
                        # End of trading day
                        logger.info("End of trading day. Closing all positions.")
                        try:
                            if broker.is_connected():
                                positions = broker.get_positions()
                                if positions:
                                    logger.info(f"Closing {len(positions)} open positions...")
                                    broker.close_all_positions()
                                    logger.info("All positions closed.")
                                else:
                                    logger.info("No open positions to close.")
                        except Exception as e:
                            logger.error(f"Error closing positions: {e}")
                        
                        # Wait until market opens
                        next_market_day = datetime.now().date() + timedelta(days=1)
                        # Skip weekends
                        while next_market_day.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
                            next_market_day += timedelta(days=1)
                            
                        time_until_open = (datetime.combine(next_market_day, MARKET_OPEN) - datetime.now()).seconds
                        logger.info(f"Market closed. Next trading day: {next_market_day.strftime('%A, %B %d, %Y')}")
                        logger.info(f"Waiting until market opens in {time_until_open//3600} hours and {(time_until_open%3600)//60} minutes.")
                        time.sleep(min(time_until_open, 3600))  # Check every hour
                    else:
                        # Before market open
                        time_until_open = (datetime.combine(datetime.now().date(), MARKET_OPEN) - datetime.now()).seconds
                        logger.info(f"Market not open yet. Waiting for market to open in {time_until_open//60} minutes.")
                        time.sleep(60)  # Check every minute
        
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        except Exception as e:
            logger.error(f"Critical error in main loop: {e}", exc_info=True)
        finally:
            # Ensure all resources are properly released
            logger.info("Cleaning up resources...")
            if 'strategy' in locals():
                strategy.cleanup()
            if 'broker' in locals() and broker.is_connected():
                broker.disconnect()
            
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1
    finally:
        # Clean up
        if 'broker' in locals():
            broker.disconnect()
        if 'strategy' in locals():
            strategy.cleanup()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
