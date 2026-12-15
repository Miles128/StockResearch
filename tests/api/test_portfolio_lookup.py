"""Portfolio lookup API tests."""

from fastapi.testclient import TestClient


def test_lookup_stock_by_name(client: TestClient) -> None:
    resp = client.post("/api/v1/portfolio/holdings/lookup", json={"query": "贵州茅台"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "confirmed"
    assert data["symbol"] == "600519"


def _buy(client: TestClient, *, cost_price: float, lots: int) -> dict:
    resp = client.post(
        "/api/v1/portfolio/holdings/transactions",
        json={
            "transactions": [
                {
                    "side": "buy",
                    "symbol": "600519",
                    "name": "贵州茅台",
                    "cost_price": cost_price,
                    "lots": lots,
                }
            ]
        },
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_transactions_merge_same_symbol(client: TestClient) -> None:
    first = _buy(client, cost_price=1800.0, lots=1)
    assert first["holdings"][0]["quantity"] == 100

    second = _buy(client, cost_price=1900.0, lots=2)
    assert second["holdings"][0]["quantity"] == 300
    assert second["holdings"][0]["id"] == first["holdings"][0]["id"]

    listing = client.get("/api/v1/portfolio/holdings")
    assert len(listing.json()) == 1


def test_transactions_convert_lots_to_quantity(client: TestClient) -> None:
    body = _buy(client, cost_price=1800.0, lots=2)
    assert body["holdings"][0]["quantity"] == 200
