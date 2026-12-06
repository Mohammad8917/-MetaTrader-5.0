"""Behavioral tests for analysis implementation batch 02."""
from datetime import UTC, datetime, timedelta

import pytest

from analysis.common.atr import average_true_range
from analysis.common.indicators import (
    exponential_moving_average,
    relative_strength_index,
    simple_moving_average,
)
from analysis.levels.breakouts import detect_breakouts
from analysis.levels.clustering import PriceCluster, cluster_prices
from analysis.levels.reference_levels import rolling_reference_levels
from analysis.levels.touches import find_touches
from analysis.levels.zones import PriceZone, build_zones
from analysis.liquidity.equal_levels import EqualLevel, find_equal_levels
from analysis.liquidity.sweeps import detect_liquidity_sweeps
from analysis.structure.bos_choch import BreakKind, detect_structure_breaks
from analysis.structure.trend import Trend, classify_trend
from analysis.swings.pivots import Pivot, PivotKind, detect_pivots
from analysis.trendlines.trendline import fit_trendline
from core.contracts import Candle


def candles(rows):
    base=datetime(2026,1,1,tzinfo=UTC)
    return tuple(Candle(base+timedelta(minutes=i),o,h,l,c) for i,(o,h,l,c) in enumerate(rows))

def test_atr_wilder_and_validation():
    cs=candles([(10,12,9,11),(11,13,10,12),(12,14,11,13)])
    assert average_true_range(cs,2)==(None,3.0,3.0)
    assert average_true_range(cs,4)==(None,None,None)
    with pytest.raises(ValueError): average_true_range(cs,0)

def test_indicators_values_and_validation():
    assert simple_moving_average([1,2,3,4],2)==(None,1.5,2.5,3.5)
    assert simple_moving_average([1],2)==(None,)
    assert relative_strength_index([1],2)==(None,)
    assert exponential_moving_average([1,2,3,4],2)==(None,1.5,2.5,3.5)
    assert relative_strength_index([1,2,3,4],2)[2]==100
    assert relative_strength_index([4,3,2,1],2)[2]==0
    assert relative_strength_index([1,1,1],2)[2]==50
    with pytest.raises(ValueError): simple_moving_average([1],0)
    with pytest.raises(ValueError): simple_moving_average([float("nan")],1)

def test_pivots_are_confirmed_and_strict():
    cs=candles([(2,3,1,2),(3,5,2,4),(2,3,1,2),(1,2,0,1),(2,3,1,2)])
    ps=detect_pivots(cs,1,1)
    assert any(p.kind is PivotKind.HIGH and p.index==1 and p.confirmation_index==2 for p in ps)
    with pytest.raises(ValueError): detect_pivots(cs,1,0)

def test_trend_classification():
    ps=(Pivot(1,2,None,10,PivotKind.HIGH),Pivot(2,3,None,5,PivotKind.LOW),
        Pivot(3,4,None,12,PivotKind.HIGH),Pivot(4,5,None,7,PivotKind.LOW),
        Pivot(5,6,None,14,PivotKind.HIGH),Pivot(6,7,None,9,PivotKind.LOW))
    assert classify_trend(ps).trend is Trend.BULLISH
    assert classify_trend(ps[:2]).trend is Trend.UNKNOWN
    with pytest.raises(TypeError, match="pivots must be a sequence"):
        classify_trend(iter(ps))
    with pytest.raises(ValueError): classify_trend(ps,0)

def test_bos_and_choch_use_confirmed_levels():
    cs=candles([(10,11,9,10),(10,11,9,10),(10,13,9,12)])
    ps=(Pivot(0,1,cs[0].timestamp,11,PivotKind.HIGH),)
    events=detect_structure_breaks(cs,ps,Trend.BEARISH)
    assert len(events)==1 and events[0].kind is BreakKind.CHOCH
    assert detect_structure_breaks(cs,ps[:0])==()
    with pytest.raises(TypeError, match="pivots must be a sequence"):
        detect_structure_breaks(cs,iter(ps))

def test_price_clustering():
    result=cluster_prices([10.0,10.1,12.0],0.2)
    assert len(result)==2 and result[0].center==pytest.approx(10.05)
    assert cluster_prices([],0)==()
    with pytest.raises(ValueError): cluster_prices([1],-1)

def test_touch_detection():
    cs=candles([(10,12,9,11),(11,13,10,12),(12,14,11,13)])
    assert len(find_touches(cs,10,0))==2
    assert len(find_touches(cs,11,0,wick_based=False))==1
    with pytest.raises(ValueError): find_touches(cs,10,-1)

def test_zone_construction():
    z=build_zones(cluster_prices([10,10.1],0.2),0.1)[0]
    assert z.lower==pytest.approx(9.9) and z.upper==pytest.approx(10.2)
    with pytest.raises(ValueError): build_zones([], -1)

def test_breakouts_are_close_confirmed():
    cs=candles([(9,10,8,9),(10,12,9,11)])
    zone=build_zones(cluster_prices([10],0))[0]
    events=detect_breakouts(cs,[zone])
    assert len(events)==1 and events[0].direction=="bullish"
    assert detect_breakouts(cs,[])==()

def test_reference_levels_exclude_current_bar():
    cs=candles([(10,12,8,11),(11,13,9,12),(12,15,10,14)])
    levels=rolling_reference_levels(cs,2)
    assert len(levels)==3 and levels[0].price==13 and levels[1].price==8 and levels[2].price==12
    with pytest.raises(ValueError): rolling_reference_levels(cs,0)

def test_trendline_geometry():
    ps=(Pivot(1,2,None,10,PivotKind.HIGH),Pivot(3,4,None,14,PivotKind.HIGH))
    line=fit_trendline(ps,PivotKind.HIGH)
    assert line.slope==2 and line.value_at(4)==16
    with pytest.raises(ValueError): fit_trendline(ps[:1],PivotKind.HIGH)

def test_equal_levels_and_sweeps():
    ps=(Pivot(1,2,None,10,PivotKind.HIGH),Pivot(3,4,None,10.1,PivotKind.HIGH))
    levels=find_equal_levels(ps,0.2)
    assert len(levels)==1 and levels[0].kind is PivotKind.HIGH
    cs=candles([(10,10.5,9,10),(10,11,9.5,9.8)])
    events=detect_liquidity_sweeps(cs,levels)
    assert len(events)==2 and all(e.direction=="buy_side" for e in events)
    assert find_equal_levels(ps,0.01)==()
    with pytest.raises(ValueError): find_equal_levels(ps,-1)


def test_invalid_input_and_remaining_decision_paths():
    cs=candles([(10,12,8,11),(11,13,9,12)])
    with pytest.raises(TypeError): average_true_range([object()],1)
    with pytest.raises(ValueError): average_true_range((cs[0],cs[0]),1)
    with pytest.raises(TypeError): simple_moving_average(1,1)
    with pytest.raises(ValueError): relative_strength_index([1,2],True)
    assert exponential_moving_average([1],2)==(None,)
    with pytest.raises(TypeError): detect_pivots([object()],1,1)
    with pytest.raises(ValueError): detect_pivots((cs[0],cs[0]),1,1)
    with pytest.raises(TypeError): classify_trend([object()])
    with pytest.raises(ValueError): detect_structure_breaks(cs,(), "bullish")
    with pytest.raises(TypeError): detect_structure_breaks([object()],())
    with pytest.raises(ValueError): cluster_prices([True],0)
    with pytest.raises(ValueError): find_touches(cs,True,0)
    with pytest.raises(ValueError): find_touches(cs,10,0,wick_based=1)
    with pytest.raises(TypeError): build_zones([object()])
    zone=build_zones(cluster_prices([10],0))[0]
    down= candles([(11,12,10,11),(9,10,8,9)])
    assert detect_breakouts(down,[zone])[0].direction=="bearish"
    with pytest.raises(TypeError): detect_breakouts([object()],[])
    with pytest.raises(TypeError): rolling_reference_levels([object()],1)
    with pytest.raises(ValueError): rolling_reference_levels((cs[0],cs[0]),1)
    ps=(Pivot(1,2,None,10,PivotKind.HIGH),Pivot(3,4,None,10.1,PivotKind.HIGH))
    with pytest.raises(ValueError): find_equal_levels(ps,0.1,1)
    with pytest.raises(TypeError): find_equal_levels([object()],0.1)
    low = EqualLevel(PivotKind.LOW, 5.0, (1, 2), 0.1)
    low_candles=candles([(5.5,6,5,5.5),(5.5,5.8,4,5.5)])
    sweeps=detect_liquidity_sweeps(low_candles,[low])
    assert len(sweeps)==1 and sweeps[0].direction=="sell_side"
    with pytest.raises(TypeError): detect_liquidity_sweeps([object()],[low])
    with pytest.raises(ValueError): fit_trendline(ps,"high")
    with pytest.raises(ValueError): fit_trendline(ps[:1],PivotKind.HIGH)
    line=fit_trendline(ps,PivotKind.HIGH)
    with pytest.raises(ValueError): line.value_at(True)

def test_breakout_non_crossing_paths_at_both_zone_boundaries():
    zone=build_zones(cluster_prices([10],0))[0]
    bullish_approach=candles([(9,10,8,9),(10,11,9,10)])
    bearish_approach=candles([(11,12,10,11),(10,11,9,10)])
    assert detect_breakouts(bullish_approach,[zone])==()
    assert detect_breakouts(bearish_approach,[zone])==()


def test_touch_detection_empty_no_contact_and_tolerance_boundary():
    assert find_touches([],10,0)==()
    cs=candles([(11,12,11,11.5)])
    assert find_touches(cs,10,0.5)==()
    touches=find_touches(cs,10,1)
    assert len(touches)==1 and touches[0].distance==1.0
    with pytest.raises(ValueError,match="level must be finite"):
        find_touches(cs,float("nan"),0)
    with pytest.raises(ValueError,match="tolerance must be finite"):
        find_touches(cs,10,float("inf"))
    with pytest.raises(ValueError,match="tolerance must be numeric"):
        find_touches(cs,10,"1")


def test_trendline_rejects_duplicate_pivot_indices():
    duplicate_indices=(
        Pivot(1,2,None,10,PivotKind.HIGH),
        Pivot(1,3,None,11,PivotKind.HIGH),
    )
    with pytest.raises(ValueError,match="indices must increase"):
        fit_trendline(duplicate_indices,PivotKind.HIGH)

def test_breakouts_accept_single_candle_without_comparisons():
    zone=build_zones(cluster_prices([10],0))[0]
    assert detect_breakouts(candles([(9,10,8,9)]),[zone])==()


def test_touch_detection_rejects_non_candle_records():
    with pytest.raises(TypeError,match="candles must contain Candle"):
        find_touches([object()],10,0)

def test_breakouts_reject_non_chronological_candles():
    zone=build_zones(cluster_prices([10],0))[0]
    ordered=candles([(9,10,8,9),(10,11,9,10)])
    with pytest.raises(ValueError,match="chronological"):
        detect_breakouts(tuple(reversed(ordered)),[zone])



def test_price_grouping_rejects_overflow_and_keeps_large_finite_means():
    with pytest.raises(ValueError, match="finite"):
        cluster_prices([1.0], 10**1000)
    with pytest.raises(ValueError, match="finite"):
        cluster_prices([10**1000], 0)
    clusters = cluster_prices([1e308, 1e308], 0)
    assert clusters[0].center == 1e308
    assert clusters[0].lower == 1e308
    assert clusters[0].upper == 1e308

    with pytest.raises(ValueError, match="finite"):
        build_zones(clusters, float("nan"))
    with pytest.raises(ValueError, match="finite"):
        build_zones(clusters, 10**1000)
    with pytest.raises(ValueError, match="remain finite"):
        build_zones(clusters, 1e308)
    assert build_zones(clusters)[0].center == 1e308


def test_equal_levels_reject_non_finite_inputs_and_use_stable_mean():
    pivots = (
        Pivot(1, 2, None, 1e308, PivotKind.HIGH),
        Pivot(3, 4, None, 1e308, PivotKind.HIGH),
    )
    levels = find_equal_levels(pivots, 0)
    assert levels[0].price == 1e308
    with pytest.raises(ValueError, match="finite"):
        find_equal_levels(pivots, float("nan"))
    with pytest.raises(ValueError, match="finite"):
        find_equal_levels(pivots, 10**1000)

def test_indicators_handle_large_finite_values_without_intermediate_overflow():
    assert simple_moving_average([1e308, 1e308], 2) == (None, 1e308)
    assert simple_moving_average([1e308, 1e308, -1e308], 2) == (
        None,
        1e308,
        0.0,
    )
    assert exponential_moving_average([1e308, 1e308], 2) == (None, 1e308)
    assert relative_strength_index([-1e308, 1e308, -1e308], 1) == (
        None,
        100.0,
        0.0,
    )
    with pytest.raises(ValueError, match="finite"):
        simple_moving_average([10**1000], 1)
    with pytest.raises(ValueError, match="finite"):
        exponential_moving_average([10**1000], 1)
    with pytest.raises(ValueError, match="finite"):
        relative_strength_index([10**1000, 1], 1)


def test_atr_rejects_unrepresentable_true_range_and_keeps_large_finite_range():
    large = candles([(0, 1e308, 0, 0), (0, 1e308, 0, 0)])
    assert average_true_range(large, 2) == (None, 1e308)
    extreme = (
        Candle(datetime(2026, 1, 1, tzinfo=UTC), -1e308, 1e308, -1e308, 0),
        Candle(datetime(2026, 1, 1, 0, 1, tzinfo=UTC), -1e308, 1e308, -1e308, 0),
    )
    with pytest.raises(ValueError, match="True range exceeded"):
        average_true_range(extreme, 1)


def test_trendline_rejects_non_finite_coefficients_and_evaluation():
    extreme = (
        Pivot(1, 2, None, -1e308, PivotKind.HIGH),
        Pivot(2, 3, None, 1e308, PivotKind.HIGH),
    )
    with pytest.raises(ValueError, match="coefficients"):
        fit_trendline(extreme, PivotKind.HIGH)

    with pytest.raises(ValueError, match="coefficients"):
        fit_trendline(
            (
                Pivot(0, 1, None, 1.0, PivotKind.HIGH),
                Pivot(10**1000, 10**1000 + 1, None, 2.0, PivotKind.HIGH),
            ),
            PivotKind.HIGH,
        )

    line = fit_trendline(
        (
            Pivot(1, 2, None, 10.0, PivotKind.HIGH),
            Pivot(2, 3, None, 12.0, PivotKind.HIGH),
        ),
        PivotKind.HIGH,
    )
    with pytest.raises(ValueError, match="finite numeric range"):
        line.value_at(10**1000)


def test_pivot_contract_rejects_invalid_indices_kind_and_prices():
    with pytest.raises(ValueError, match="non-negative integer"):
        Pivot(True, 2, None, 1.0, PivotKind.HIGH)
    with pytest.raises(ValueError, match="follow the pivot index"):
        Pivot(2, 2, None, 1.0, PivotKind.HIGH)
    with pytest.raises(ValueError, match="PivotKind"):
        Pivot(1, 2, None, 1.0, "high")
    for price in (True, float("nan"), float("inf"), 10**1000):
        with pytest.raises(ValueError, match="finite"):
            Pivot(1, 2, None, price, PivotKind.HIGH)
    with pytest.raises(TypeError, match="sequence"):
        detect_pivots(iter(candles([(1, 2, 0, 1)])), 1, 1)


def test_breakouts_and_reference_levels_reject_non_sequence_inputs():
    zone = build_zones(cluster_prices([10], 0))[0]
    with pytest.raises(TypeError, match="candles must be a sequence"):
        detect_breakouts(iter(candles([(9, 10, 8, 9)])), [zone])
    with pytest.raises(TypeError, match="zones must be a sequence"):
        detect_breakouts(candles([(9, 10, 8, 9)]), iter([zone]))
    with pytest.raises(TypeError, match="candles must be a sequence"):
        rolling_reference_levels(iter(candles([(9, 10, 8, 9)])), 1)


def test_liquidity_sweeps_reject_invalid_sequences_and_unrepresentable_overshoot():
    level = EqualLevel(PivotKind.HIGH, 0.0, (1, 2), 0.0)
    with pytest.raises(TypeError, match="candles must be a sequence"):
        detect_liquidity_sweeps(iter(candles([(1, 2, -1, -0.5)])), [level])
    with pytest.raises(TypeError, match="levels must be a sequence"):
        detect_liquidity_sweeps(candles([(1, 2, -1, -0.5)]), iter([level]))

    extreme_candles = (
        Candle(datetime(2026, 1, 1, tzinfo=UTC), -1e308, 1e308, -1e308, -1e308),
    )
    extreme_level = EqualLevel(PivotKind.HIGH, -9e307, (1, 2), 0.0)
    with pytest.raises(ValueError, match="overshoot must remain finite"):
        detect_liquidity_sweeps(extreme_candles, [extreme_level])

    with pytest.raises(ValueError, match="price must be finite"):
        detect_liquidity_sweeps(
            candles([(1, 2, 0, 1)]),
            [EqualLevel(PivotKind.HIGH, float("nan"), (1, 2), 0.0)],
        )


def test_analysis_numeric_and_collection_contract_edges():
    cs = candles([(10, 12, 9, 11), (11, 13, 10, 12), (12, 14, 11, 13)])
    with pytest.raises(TypeError, match="sequence"):
        average_true_range(iter(cs), 1)
    with pytest.raises(ValueError, match="finite"):
        simple_moving_average([True], 1)
    assert simple_moving_average([1.0, 2.0], 1) == (1.0, 2.0)
    assert relative_strength_index([0.0, 0.0, 0.0], 1) == (
        None,
        50.0,
        50.0,
    )
    assert relative_strength_index([1.0, 2.0, 1.5, 2.5], 2)[-1] == pytest.approx(
        85.71428571428571
    )
    with pytest.raises(ValueError, match="finite"):
        cluster_prices([float("inf")], 0)
    with pytest.raises(TypeError, match="sequence"):
        detect_breakouts(cs, iter([PriceZone(10, 11, 10.5, 2)]))
    with pytest.raises(TypeError, match="sequence"):
        find_equal_levels(iter(()), 0.1)
    with pytest.raises(ValueError, match="finite"):
        find_equal_levels((), True)


def test_zone_builder_rejects_malformed_cluster_contracts():
    with pytest.raises(ValueError, match="padding"):
        build_zones([], True)
    with pytest.raises(TypeError, match="sequence"):
        build_zones(iter(()))

    with pytest.raises(ValueError, match="lower bound"):
        build_zones([PriceCluster(1.0, (1.0,), 2.0, 1.0)])

    with pytest.raises(ValueError, match="finite numbers"):
        build_zones([PriceCluster(1.0, (1.0,), True, 1.0)])

    with pytest.raises(ValueError, match="finite"):
        build_zones([PriceCluster(1.0, (1.0,), 1.0, float("inf"))])

    class UnrepresentablePrice:
        def __float__(self):
            raise OverflowError("price cannot be represented")

    with pytest.raises(ValueError, match="finite numbers"):
        build_zones([PriceCluster(1.0, (1.0,), UnrepresentablePrice(), 1.0)])


def test_liquidity_sweep_validates_level_contract_and_sell_side_overflow():
    cs = candles([(5.5, 6.0, 4.0, 5.5)])
    with pytest.raises(ValueError, match="kind must be PivotKind"):
        detect_liquidity_sweeps(
            cs,
            [EqualLevel("low", 5.0, (1, 2), 0.1)],
        )
    with pytest.raises(ValueError, match="price must be finite"):
        detect_liquidity_sweeps(
            cs,
            [EqualLevel(PivotKind.LOW, True, (1, 2), 0.1)],
        )

    extreme_candles = (
        Candle(
            datetime(2026, 1, 1, tzinfo=UTC),
            1e308,
            1e308,
            -1e308,
            1e308,
        ),
    )
    extreme_low = EqualLevel(PivotKind.LOW, 9e307, (1, 2), 0.0)
    with pytest.raises(ValueError, match="overshoot must remain finite"):
        detect_liquidity_sweeps(extreme_candles, [extreme_low])


def test_trend_classifier_covers_bearish_and_sideways_decisions():
    bearish = (
        Pivot(1, 2, None, 14, PivotKind.HIGH),
        Pivot(2, 3, None, 10, PivotKind.LOW),
        Pivot(3, 4, None, 12, PivotKind.HIGH),
        Pivot(4, 5, None, 8, PivotKind.LOW),
        Pivot(5, 6, None, 10, PivotKind.HIGH),
        Pivot(6, 7, None, 6, PivotKind.LOW),
    )
    assert classify_trend(bearish).trend is Trend.BEARISH

    sideways = (
        Pivot(1, 2, None, 10, PivotKind.HIGH),
        Pivot(2, 3, None, 5, PivotKind.LOW),
        Pivot(3, 4, None, 10, PivotKind.HIGH),
        Pivot(4, 5, None, 5, PivotKind.LOW),
        Pivot(5, 6, None, 10, PivotKind.HIGH),
        Pivot(6, 7, None, 5, PivotKind.LOW),
    )
    assert classify_trend(sideways).trend is Trend.SIDEWAYS


def test_trendline_rejects_non_sequence_inputs():
    with pytest.raises(TypeError, match="sequence"):
        fit_trendline(iter(()), PivotKind.HIGH)
    with pytest.raises(TypeError, match="Pivot objects"):
        fit_trendline([object()], PivotKind.HIGH)


def test_trend_classifier_rejects_out_of_order_confirmation_indices():
    pivots = (
        Pivot(3, 5, None, 12, PivotKind.HIGH),
        Pivot(1, 2, None, 10, PivotKind.HIGH),
    )
    with pytest.raises(ValueError, match="ordered by confirmation index"):
        classify_trend(pivots)


def test_structure_breaks_reject_unordered_candles_and_pivot_history():
    ordered_candles = candles([(10, 11, 9, 10), (10, 12, 9, 11)])
    reversed_candles = tuple(reversed(ordered_candles))
    with pytest.raises(ValueError, match="candles must be chronological"):
        detect_structure_breaks(reversed_candles, ())

    unordered_pivots = (
        Pivot(1, 4, None, 10, PivotKind.HIGH),
        Pivot(2, 3, None, 9, PivotKind.LOW),
    )
    with pytest.raises(ValueError, match="ordered by confirmation index"):
        detect_structure_breaks(ordered_candles, unordered_pivots)

    duplicate_pivots = (
        Pivot(1, 2, None, 10, PivotKind.HIGH),
        Pivot(1, 3, None, 11, PivotKind.HIGH),
    )
    with pytest.raises(ValueError, match="pairs must be unique"):
        detect_structure_breaks(ordered_candles, duplicate_pivots)


def test_equal_level_rejects_duplicate_pivot_identity():
    pivot = Pivot(1, 2, None, 10.0, PivotKind.HIGH)
    with pytest.raises(ValueError, match="pairs must be unique"):
        find_equal_levels((pivot, pivot), 0.1)


def test_trendline_rejects_confirmation_order_inconsistent_with_pivot_order():
    pivots = (
        Pivot(1, 10, None, 10.0, PivotKind.HIGH),
        Pivot(2, 3, None, 12.0, PivotKind.HIGH),
    )
    with pytest.raises(ValueError, match="confirmations must follow"):
        fit_trendline(pivots, PivotKind.HIGH)


def test_price_zone_value_object_rejects_invalid_geometry_and_observations():
    with pytest.raises(ValueError, match="lower bound"):
        PriceZone(11.0, 10.0, 10.5, 2)
    with pytest.raises(ValueError, match="center must lie"):
        PriceZone(10.0, 12.0, 13.0, 2)
    with pytest.raises(ValueError, match="observations"):
        PriceZone(10.0, 12.0, 11.0, 0)
    with pytest.raises(ValueError, match="finite"):
        PriceZone(10.0, float("inf"), 11.0, 2)
