# Batch 02 — Single-Responsibility Register

This document defines the exclusive responsibility and dependency boundary of each of the 20 implementation files in analysis batch 02. It does not add implementation behavior.

| # | File | Sole responsibility | Explicitly out of scope |
|---:|---|---|---|
| 1 | `analysis/__init__.py` | Publish the stable analysis-layer public API. | Calculations, validation policies, market-data access. |
| 2 | `analysis/common/__init__.py` | Re-export shared numerical indicator functions. | Indicator calculations or strategy decisions. |
| 3 | `analysis/common/atr.py` | Calculate the Wilder Average True Range series from canonical candles. | SMA/EMA/RSI, pivots, volatility regimes, position sizing. |
| 4 | `analysis/common/indicators.py` | Calculate SMA, EMA and RSI from numeric sequences. | ATR, candle parsing, market-structure interpretation. |
| 5 | `analysis/swings/__init__.py` | Re-export pivot types and the pivot detector. | Pivot calculations or trend classification. |
| 6 | `analysis/swings/pivots.py` | Detect strict local highs/lows and their right-bar confirmation index. | Trend direction, BOS/CHOCH, equal-liquidity grouping. |
| 7 | `analysis/structure/__init__.py` | Re-export trend and structure-break interfaces. | Structure calculations or event policy. |
| 8 | `analysis/structure/trend.py` | Classify HH/HL and LH/LL sequences into bullish, bearish, sideways or unknown. | Detecting pivots, price-level breaks, signal generation. |
| 9 | `analysis/structure/bos_choch.py` | Detect close-confirmed breaks of already-confirmed pivots and label BOS/CHOCH using the current bias. | Discovering pivots, computing trend sequences, detecting zone breakouts. |
| 10 | `analysis/levels/__init__.py` | Re-export the price-level analysis interfaces. | Level calculations or orchestration. |
| 11 | `analysis/levels/clustering.py` | Group generic scalar price observations by a numeric adjacency tolerance. | Pivot semantics, candle touches, zone boundaries, liquidity labels. |
| 12 | `analysis/levels/touches.py` | Find candle wick- or close-based contact with one supplied scalar price. | Grouping prices, creating zones, counting liquidity pools. |
| 13 | `analysis/levels/zones.py` | Convert precomputed generic price clusters into bounded price zones. | Detecting touches, discovering clusters, detecting breakouts. |
| 14 | `analysis/levels/breakouts.py` | Detect close-confirmed transitions across supplied zone boundaries. | Creating zones, finding reference levels, BOS/CHOCH classification. |
| 15 | `analysis/levels/reference_levels.py` | Produce prior rolling-window high, low and close reference values for each eligible current bar. | Clustering, touch counts, zones, breakout decisions. |
| 16 | `analysis/trendlines/__init__.py` | Re-export trendline geometry types and fitting function. | Geometry calculations or channel logic. |
| 17 | `analysis/trendlines/trendline.py` | Fit a straight line through the latest two confirmed pivots of one kind and evaluate its value at an index. | Channel width, touch validation, breakout decisions, trend classification. |
| 18 | `analysis/liquidity/__init__.py` | Re-export equal-level and sweep interfaces. | Liquidity calculations or signal decisions. |
| 19 | `analysis/liquidity/equal_levels.py` | Group confirmed pivot highs separately from pivot lows into equal-liquidity reference levels, preserving source pivot indices. | Generic scalar clustering, candle sweeps, breakout confirmation. |
| 20 | `analysis/liquidity/sweeps.py` | Detect a wick beyond a supplied equal-liquidity level followed by a close back inside that level on the same candle. | Discovering equal levels, pivot detection, BOS/CHOCH, trade execution. |

## Dependency boundaries

- `atr.py`, `indicators.py`, `pivots.py`, `touches.py`, `reference_levels.py`, `breakouts.py`, and `sweeps.py` consume canonical candle data; none obtains market data.
- `trend.py`, `bos_choch.py`, `trendline.py`, and `equal_levels.py` consume confirmed pivot objects; only `pivots.py` detects pivots.
- `clustering.py` is generic numeric grouping. `equal_levels.py` is domain-specific grouping of typed pivot highs/lows and preserves pivot indices. They do not share responsibilities.
- `touches.py` answers whether a candle contacts one scalar level. `zones.py` builds bounds from clusters. `breakouts.py` consumes those bounds and detects close crossings. These are three separate stages.
- `reference_levels.py` derives temporal prior-window extrema and prior close; it does not cluster them or turn them into zones.
- `sweeps.py` consumes completed equal-level references; it never discovers those references.
- All package `__init__.py` files are export boundaries only and must not acquire calculation logic.

## Change-control rule

A new requirement must be assigned to exactly one owner above. Other modules may consume its public output but must not duplicate its algorithm. A change that crosses these boundaries requires an explicit responsibility review and corresponding tests before the frozen batch can be unfrozen.
