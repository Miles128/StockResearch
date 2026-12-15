"""Read-only research-signal verification: forward returns after historical report bias."""

from __future__ import annotations

import logging
from datetime import date, datetime
from typing import TYPE_CHECKING

from stockresearch.core.schemas import (
    ReportPostHocHorizon,
)
from stockresearch.db.models import ResearchReport
from stockresearch.services.daily_bars import get_bars_meta_for_symbol

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

_MIN_SAMPLE_FOR_CONFIDENCE = 8


def _parse_date(value: str) -> datetime | None:
    from stockresearch.utils.dates import parse_date_any

    return parse_date_any(value)


def _forward_return_pct(
    bars: list[dict[str, float | str]], start_idx: int, horizon: int
) -> float | None:
    if start_idx < 0 or start_idx >= len(bars):
        return None
    end_idx = start_idx + horizon
    if end_idx >= len(bars):
        return None
    start_close = float(bars[start_idx]["close"])
    end_close = float(bars[end_idx]["close"])
    if start_close <= 0:
        return None
    return (end_close - start_close) / start_close * 100.0


def _start_idx_for_day(bars: list[dict[str, float | str]], report_day: date) -> int:
    start_idx = -1
    for i, bar in enumerate(bars):
        bar_dt = _parse_date(str(bar.get("date", "")))
        if bar_dt and bar_dt.date() >= report_day:
            start_idx = i
            break
    return start_idx


async def compute_report_post_hoc(
    db: Session,
    user_id: int,
    report_id: int,
    *,
    horizons: tuple[int, ...] = (5, 10, 20),
) -> list[ReportPostHocHorizon]:
    """Per-report forward returns after creation (research verification, not a strategy)."""
    row = (
        db.query(ResearchReport)
        .filter(ResearchReport.user_id == user_id, ResearchReport.id == report_id)
        .one_or_none()
    )
    if row is None:
        return []
    meta = await get_bars_meta_for_symbol(row.symbol, days=180)
    if meta.adjust != "qfq" or not meta.bars:
        return [
            ReportPostHocHorizon(
                days=h,
                return_pct=None,
                partial=True,
                note=meta.note or "前复权日线不可用",
            )
            for h in horizons
        ]
    start_idx = _start_idx_for_day(meta.bars, row.created_at.date())
    if start_idx < 0:
        return [
            ReportPostHocHorizon(days=h, return_pct=None, partial=True, note="尚无后续交易日")
            for h in horizons
        ]
    out: list[ReportPostHocHorizon] = []
    for h in horizons:
        ret = _forward_return_pct(meta.bars, start_idx, h)
        out.append(
            ReportPostHocHorizon(
                days=h,
                return_pct=round(ret, 2) if ret is not None else None,
                partial=ret is None,
                note=None if ret is not None else "窗口未满",
                bars_adjust="qfq",
                bars_source=meta.source,
            )
        )
    return out
