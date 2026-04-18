from __future__ import annotations

from fastapi import FastAPI
from prometheus_client import CONTENT_TYPE_LATEST, Gauge, generate_latest
from starlette.responses import Response

from etl.db import fetch_metrics_snapshot

app = FastAPI(title="ETL Metrics API", version="1.0.0")

raw_gauge = Gauge("etl_raw_records_total", "Total raw records")
enriched_gauge = Gauge("etl_enriched_records_total", "Total enriched records")
geo_gauge = Gauge("etl_geolocated_records_total", "Total geolocated records")
canonical_gauge = Gauge("etl_canonical_records_total", "Total canonical groups")
failures_gauge = Gauge("etl_failures_total", "Total ETL failures")


def _snapshot() -> dict[str, int]:
    data = fetch_metrics_snapshot()
    raw_gauge.set(data["raw_count"])
    enriched_gauge.set(data["enriched_count"])
    geo_gauge.set(data["geolocated_count"])
    canonical_gauge.set(data["canonical_count"])
    failures_gauge.set(data["failures_count"])
    return data


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/metrics/summary")
def metrics_summary() -> dict[str, int]:
    return _snapshot()


@app.get("/metrics")
def metrics() -> Response:
    _snapshot()
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
