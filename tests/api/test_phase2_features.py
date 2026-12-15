"""Phase 2 feature API tests."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from stockresearch.core.schemas import (
    AshareFactorOut,
    DebateResult,
    DimensionResult,
    FactorSourceOut,
    ResearchReportOut,
)
from stockresearch.services.research_memory import search_research_memory


def _sample_report() -> ResearchReportOut:
    return ResearchReportOut(
        symbol="600519",
        name="贵州茅台",
        dimensions={
            "fundamental": DimensionResult(
                agent="fundamental",
                score=7.5,
                confidence="high",
                highlights=["盈利稳健"],
                risks=["估值偏高"],
                data_sources=["akshare_financials"],
            )
        },
        composite_score=7.5,
        composite_confidence="high",
        bias="bullish",
        summary="贵州茅台综合偏多，白酒板块景气度尚可。",
        debate=DebateResult(
            rounds=[],
            judge_verdict="偏多",
            consensus="偏多",
            core_divergence="分歧中等",
            final_bias="bullish",
            confidence="medium",
        ),
        ashare_factors=[
            AshareFactorOut(
                category="资金与筹码",
                name="龙虎榜与游资席位",
                status="verified",
                impact="sentiment",
                evidence=["龙虎榜数据：akshare_lhb"],
                source_details=[
                    FactorSourceOut(
                        key="akshare_lhb",
                        label="龙虎榜",
                        layer="L2",
                        provider="akshare",
                        status="verified",
                    )
                ],
            )
        ],
    )


def test_memory_search(client: TestClient, db_session: Session) -> None:
    from stockresearch.api.routes.research import persist_report
    from stockresearch.services.local_user import get_or_create_mvp_user

    user = get_or_create_mvp_user(db_session)
    persist_report(db_session, user.id, _sample_report())

    local = search_research_memory(db_session, user.id, "白酒")
    assert len(local.hits) == 1

    resp = client.get("/api/v1/research/memory/search?q=白酒")
    assert resp.status_code == 200
    assert len(resp.json()["hits"]) == 1


def test_briefing_generate(client: TestClient) -> None:
    resp = client.post("/api/v1/briefing/generate?kind=intraday", json={})
    assert resp.status_code == 200
    body = resp.json()
    assert body["kind"] == "intraday"
    assert body["title"] == "盘中简报"
    assert body["sections"]
    titles = {s["title"] for s in body["sections"]}
    assert "综合结论" in titles or "持仓表现" in titles


def test_briefing_generate_premarket(client: TestClient) -> None:
    resp = client.post("/api/v1/briefing/generate?kind=premarket", json={})
    assert resp.status_code == 200
    body = resp.json()
    assert body["kind"] == "premarket"
    assert body["title"] == "盘前简报"
    assert body["sections"]
    titles = {s["title"] for s in body["sections"]}
    assert "综合结论" in titles or "持仓表现" in titles
