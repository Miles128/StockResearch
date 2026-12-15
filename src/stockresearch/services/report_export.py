"""Research report Markdown, PDF, JSON and CSV export."""

from __future__ import annotations

import csv
import io
import json
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from stockresearch.core.schemas import (
        ResearchReportOut,
    )

logger = logging.getLogger(__name__)

_BIAS_LABEL = {"bullish": "偏多", "bearish": "偏空", "neutral": "中性"}
_CONF_LABEL = {"high": "高", "medium": "中", "low": "低"}
_FACTOR_STATUS_LABEL = {"verified": "已验证", "partial": "部分验证", "missing": "未验证"}


def report_machine_payload(report: ResearchReportOut) -> dict[str, object]:
    """Stable machine-readable snapshot for export / downstream tools."""
    prov = report.bars_provenance
    return {
        "schema": "stockresearch.report.v1",
        "symbol": report.symbol,
        "name": report.name,
        "analysis_depth": report.analysis_depth,
        "composite_score": report.composite_score,
        "composite_confidence": report.composite_confidence,
        "bias": report.bias,
        "summary": report.summary,
        "brief_summary": report.brief_summary,
        "data_gaps": list(report.data_gaps),
        "bars_provenance": (
            {
                "source": prov.source,
                "adjust": prov.adjust,
                "as_of": prov.as_of,
                "partial": prov.partial,
                "note": prov.note,
            }
            if prov is not None
            else None
        ),
        "factors": [
            {
                "key": f.key,
                "label": f.label,
                "value": f.value,
                "percentile": f.percentile,
                "as_of": f.as_of,
                "unit": f.unit,
                "partial": f.partial,
                "note": f.note,
                "bars_source": f.bars_source,
                "bars_adjust": f.bars_adjust,
            }
            for f in report.factors
        ],
        "factor_alignment_note": report.factor_alignment_note,
        "dimension_scores": {
            key: {"score": dim.score, "confidence": dim.confidence, "agent": dim.agent}
            for key, dim in report.dimensions.items()
        },
        "deep_analysis": (
            report.deep_analysis.model_dump() if report.deep_analysis is not None else None
        ),
        "id": report.id,
        "disclaimer": report.disclaimer,
    }


def report_to_json(report: ResearchReportOut, *, indent: int = 2) -> str:
    return json.dumps(report_machine_payload(report), ensure_ascii=False, indent=indent)


def report_to_csv(report: ResearchReportOut) -> str:
    """Flat CSV: one row per numeric factor with report provenance columns."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "symbol",
            "name",
            "analysis_depth",
            "bias",
            "composite_score",
            "bars_adjust",
            "bars_source",
            "bars_as_of",
            "factor_key",
            "factor_label",
            "factor_value",
            "factor_percentile",
            "factor_as_of",
            "factor_unit",
            "factor_partial",
            "factor_bars_adjust",
            "factor_bars_source",
            "factor_note",
        ]
    )
    prov = report.bars_provenance
    bars_adjust = prov.adjust if prov else ""
    bars_source = prov.source if prov else ""
    bars_as_of = prov.as_of if prov else ""
    rows = report.factors or []
    if not rows:
        writer.writerow(
            [
                report.symbol,
                report.name,
                report.analysis_depth,
                report.bias,
                report.composite_score,
                bars_adjust,
                bars_source,
                bars_as_of,
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
            ]
        )
    for f in rows:
        writer.writerow(
            [
                report.symbol,
                report.name,
                report.analysis_depth,
                report.bias,
                report.composite_score,
                bars_adjust,
                bars_source,
                bars_as_of,
                f.key,
                f.label,
                f.value if f.value is not None else "",
                f.percentile if f.percentile is not None else "",
                f.as_of or "",
                f.unit,
                "1" if f.partial else "0",
                f.bars_adjust or "",
                f.bars_source or "",
                f.note or "",
            ]
        )
    return buf.getvalue()
