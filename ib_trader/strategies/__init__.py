"""Trading strategies implementation."""

from .base_strategy import BaseStrategy
from .example_strategy import ExampleMovingAverageCrossover

__all__ = ["BaseStrategy", "ExampleMovingAverageCrossover"]
