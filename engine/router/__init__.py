"""Stage 2: Semantic channel character router and Emergent Trend Incubator."""

from engine.router.classifier import load_channels, route_opportunity
from engine.router.incubator import EmergentIncubator

__all__ = ["load_channels", "route_opportunity", "EmergentIncubator"]
