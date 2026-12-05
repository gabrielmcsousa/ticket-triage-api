from fastapi.testclient import TestClient


def test_healthcheck(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_triage_and_list_tickets(client: TestClient) -> None:
    payload = {
        "raw_text": "Checkout endpoint returns 500 error when applying a discount code.",
        "source": "web_form",
    }
    create_resp = client.post("/tickets/triage", json=payload)
    assert create_resp.status_code == 201

    created = create_resp.json()
    assert created["category"] == "bug"
    assert created["severity"] == "high"
    assert created["classifier_provider"] == "stub"
    assert "id" in created

    list_resp = client.get("/tickets", params={"category": "bug"})
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 1
    assert items[0]["id"] == created["id"]


def test_triage_rejects_short_text(client: TestClient) -> None:
    response = client.post("/tickets/triage", json={"raw_text": "short"})
    assert response.status_code == 422