from fastapi.testclient import TestClient

import etl.metrics_api as metrics_api


def test_metrics_summary_endpoint(monkeypatch):
    monkeypatch.setattr(
        metrics_api,
        "fetch_metrics_snapshot",
        lambda: {
            "raw_count": 10,
            "enriched_count": 9,
            "geolocated_count": 9,
            "canonical_count": 8,
            "failures_count": 1,
        },
    )
    client = TestClient(metrics_api.app)
    response = client.get("/api/v1/metrics/summary")
    assert response.status_code == 200
    assert response.json()["raw_count"] == 10
