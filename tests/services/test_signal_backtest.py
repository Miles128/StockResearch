"""Unit tests for the forward-return helper shared by post-hoc and replay views."""

from stockresearch.services.signal_backtest import _forward_return_pct


def test_forward_return_pct() -> None:
    bars = [
        {"date": "2024-01-01", "close": 100.0},
        {"date": "2024-01-02", "close": 101.0},
        {"date": "2024-01-03", "close": 110.0},
    ]
    assert _forward_return_pct(bars, 0, 2) == 10.0
    assert _forward_return_pct(bars, 0, 5) is None
