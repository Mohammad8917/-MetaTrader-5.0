"""Pure SMA, EMA and Wilder RSI calculations."""
from collections.abc import Sequence
from math import fsum, isfinite


def _data(values: Sequence[float]) -> list[float]:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise TypeError("values must be a sequence")
    normalized_values = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("values must be finite")
        try:
            normalized = float(value)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError("values must be finite") from exc
        if not isfinite(normalized):
            raise ValueError("values must be finite")
        normalized_values.append(normalized)
    return normalized_values


def _period(period: int) -> None:
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be positive")


def _mean(values: Sequence[float]) -> float:
    divisor = len(values)
    return fsum(value / divisor for value in values)


def simple_moving_average(
    values: Sequence[float], period: int
) -> tuple[float | None, ...]:
    _period(period)
    data = _data(values)
    output: list[float | None] = [None] * len(data)
    if len(data) < period:
        return tuple(output)
    value = _mean(data[:period])
    output[period - 1] = value
    for index in range(period, len(data)):
        if period == 1:
            value = data[index]
        else:
            value = fsum(
                (
                    value,
                    data[index] / period,
                    -data[index - period] / period,
                )
            )
        if not isfinite(value):
            raise ValueError("SMA calculation exceeded the finite numeric range")
        output[index] = value
    return tuple(output)


def exponential_moving_average(
    values: Sequence[float], period: int
) -> tuple[float | None, ...]:
    _period(period)
    data = _data(values)
    output: list[float | None] = [None] * len(data)
    if len(data) < period:
        return tuple(output)
    value = _mean(data[:period])
    output[period - 1] = value
    alpha = 2 / (period + 1)
    for index in range(period, len(data)):
        value = alpha * data[index] + (1 - alpha) * value
        if not isfinite(value):
            raise ValueError("EMA calculation exceeded the finite numeric range")
        output[index] = value
    return tuple(output)


def relative_strength_index(
    values: Sequence[float], period: int = 14
) -> tuple[float | None, ...]:
    _period(period)
    data = _data(values)
    output: list[float | None] = [None] * len(data)
    if len(data) <= period:
        return tuple(output)

    scale = max(abs(value) for value in data)
    if scale == 0:
        output[period:] = [50.0] * (len(data) - period)
        return tuple(output)

    normalized = [value / scale for value in data]
    changes = [
        normalized[index] - normalized[index - 1]
        for index in range(1, len(normalized))
    ]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    average_gain = _mean(gains[:period])
    average_loss = _mean(losses[:period])

    def calculate_rsi(gain: float, loss: float) -> float:
        if loss == 0 and gain > 0:
            return 100.0
        if loss == 0:
            return 50.0
        if gain == 0:
            return 0.0
        return 100 - 100 / (1 + gain / loss)

    output[period] = calculate_rsi(average_gain, average_loss)
    for index in range(period + 1, len(data)):
        change_index = index - 1
        average_gain = (
            average_gain * (period - 1) + gains[change_index]
        ) / period
        average_loss = (
            average_loss * (period - 1) + losses[change_index]
        ) / period
        output[index] = calculate_rsi(average_gain, average_loss)
    return tuple(output)
