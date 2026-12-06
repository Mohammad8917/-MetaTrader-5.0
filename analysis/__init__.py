"""Market analysis public API."""

from analysis.common.atr import average_true_range
from analysis.common.indicators import (
    exponential_moving_average,
    relative_strength_index,
    simple_moving_average,
)
from analysis.levels.breakouts import Breakout, detect_breakouts
from analysis.levels.clustering import PriceCluster, cluster_prices
from analysis.levels.reference_levels import ReferenceLevel, rolling_reference_levels
from analysis.levels.touches import Touch, find_touches
from analysis.levels.zones import PriceZone, build_zones
from analysis.liquidity.equal_levels import EqualLevel, find_equal_levels
from analysis.liquidity.sweeps import LiquiditySweep, detect_liquidity_sweeps
from analysis.structure.bos_choch import (
    BreakKind,
    StructureBreak,
    detect_structure_breaks,
)
from analysis.structure.trend import Trend, TrendAssessment, classify_trend
from analysis.swings.pivots import Pivot, PivotKind, detect_pivots
from analysis.trendlines.trendline import Trendline, fit_trendline

# Keep the package modules exported as they were by the previous dynamic
# __all__ implementation, alongside the documented analysis API.
__all__ = [
    "common",
    "average_true_range",
    "simple_moving_average",
    "exponential_moving_average",
    "relative_strength_index",
    "swings",
    "Pivot",
    "PivotKind",
    "detect_pivots",
    "structure",
    "Trend",
    "TrendAssessment",
    "classify_trend",
    "BreakKind",
    "StructureBreak",
    "detect_structure_breaks",
    "levels",
    "PriceCluster",
    "cluster_prices",
    "Touch",
    "find_touches",
    "PriceZone",
    "build_zones",
    "Breakout",
    "detect_breakouts",
    "ReferenceLevel",
    "rolling_reference_levels",
    "trendlines",
    "Trendline",
    "fit_trendline",
    "liquidity",
    "EqualLevel",
    "find_equal_levels",
    "LiquiditySweep",
    "detect_liquidity_sweeps",
]
