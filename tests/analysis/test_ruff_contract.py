"""Regression tests for the repository's explicit Ruff decisions."""

from importlib import import_module
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[2]

EXPECTED_RULES = {
    "F401",
    "I001",
    "RUF022",
    "TRY004",
    "RUF007",
    "BLE001",
    "S110",
    "PYI034",
    "PYI036",
    "RUF012",
}

EXPECTED_EXPORTS = {
    "analysis": [
        "BreakKind",
        "Breakout",
        "EqualLevel",
        "LiquiditySweep",
        "Pivot",
        "PivotKind",
        "PriceCluster",
        "PriceZone",
        "ReferenceLevel",
        "StructureBreak",
        "Touch",
        "Trend",
        "TrendAssessment",
        "Trendline",
        "average_true_range",
        "build_zones",
        "classify_trend",
        "cluster_prices",
        "common",
        "detect_breakouts",
        "detect_liquidity_sweeps",
        "detect_pivots",
        "detect_structure_breaks",
        "exponential_moving_average",
        "find_equal_levels",
        "find_touches",
        "fit_trendline",
        "levels",
        "liquidity",
        "relative_strength_index",
        "rolling_reference_levels",
        "simple_moving_average",
        "structure",
        "swings",
        "trendlines",
    ],
    "analysis.common": [
        "average_true_range",
        "exponential_moving_average",
        "relative_strength_index",
        "simple_moving_average",
    ],
    "analysis.levels": [
        "Breakout",
        "PriceCluster",
        "PriceZone",
        "ReferenceLevel",
        "Touch",
        "build_zones",
        "cluster_prices",
        "detect_breakouts",
        "find_touches",
        "rolling_reference_levels",
    ],
    "analysis.liquidity": [
        "EqualLevel",
        "LiquiditySweep",
        "detect_liquidity_sweeps",
        "find_equal_levels",
    ],
    "analysis.structure": [
        "BreakKind",
        "StructureBreak",
        "Trend",
        "TrendAssessment",
        "classify_trend",
        "detect_structure_breaks",
    ],
    "mt5.symbol_metadata": ["SymbolDiscovery", "SymbolMetadata"],
}


def test_ruff_rule_selection_and_exception_are_explicit():
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lint = config["tool"]["ruff"]["lint"]

    assert set(lint["select"]) == EXPECTED_RULES
    assert lint["ignore"] == ["TRY004"]
    assert "RUF022" not in lint["ignore"]

    decisions = (ROOT / "docs/validation/RUFF_DECISIONS.md").read_text(
        encoding="utf-8"
    )
    assert "TRY004" in decisions
    assert "ValueError" in decisions
    assert "RUF022" in decisions
    assert "noqa" in decisions


def test_public_exports_are_preserved_and_alphabetically_ordered():
    for module_name, expected_names in EXPECTED_EXPORTS.items():
        module = import_module(module_name)
        actual_names = module.__all__

        assert actual_names == expected_names
        assert actual_names == sorted(actual_names)
        assert len(actual_names) == len(set(actual_names))
        assert all(hasattr(module, name) for name in actual_names)
