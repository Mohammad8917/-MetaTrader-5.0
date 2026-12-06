"""Market structure API."""

from analysis.structure.bos_choch import (
    BreakKind,
    StructureBreak,
    detect_structure_breaks,
)
from analysis.structure.trend import Trend, TrendAssessment, classify_trend

# Public exports are alphabetically ordered; the export names themselves are unchanged.
__all__ = [
    "BreakKind",
    "StructureBreak",
    "Trend",
    "TrendAssessment",
    "classify_trend",
    "detect_structure_breaks",
]
