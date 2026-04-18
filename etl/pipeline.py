from __future__ import annotations

import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

import redis

from etl.config import SETTINGS
from etl.db import (
    fetch_for_dedup,
    fetch_unenriched,
    fetch_ungeolocated,
    insert_raw_records,
    log_failure,
    upsert_canonical_records,
    upsert_enriched,
    upsert_geolocation,
)
from etl.dedup import deduplicate
from etl.enrichment import enrich_record
from etl.geolocation import geolocate_record
from etl.scraper import scrape_quotes

logger = logging.getLogger(__name__)


@dataclass
class StageResult:
    stage: str
    processed: int
    failed: int
    checkpoint: str


def redis_client() -> redis.Redis:
    return redis.Redis(host=SETTINGS.redis_host, port=SETTINGS.redis_port, decode_responses=True)


def mark_checkpoint(stage_name: str, payload: dict) -> str:
    key = f"etl:checkpoint:{stage_name}"
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    redis_client().hset(key, mapping={k: str(v) for k, v in payload.items()})
    return key


def run_ingestion() -> dict:
    records = scrape_quotes()
    inserted = insert_raw_records(records)
    checkpoint = mark_checkpoint("ingestion", {"scraped": len(records), "inserted": inserted})
    logger.info("Ingestion completed. scraped=%s inserted=%s", len(records), inserted)
    return asdict(StageResult("ingestion", inserted, 0, checkpoint))


def run_enrichment() -> dict:
    rows = fetch_unenriched(SETTINGS.etl_batch_size)
    processed = 0
    failed = 0
    for row in rows:
        try:
            output = enrich_record(row)
            upsert_enriched(output)
            processed += 1
        except Exception as exc:  # noqa: BLE001
            failed += 1
            log_failure(
                stage_name="enrichment",
                error_message=str(exc),
                payload=row,
                source_name=row.get("source_name"),
                source_url=row.get("source_url"),
                external_id=row.get("external_id"),
            )
    checkpoint = mark_checkpoint("enrichment", {"processed": processed, "failed": failed})
    logger.info("Enrichment completed. processed=%s failed=%s", processed, failed)
    return asdict(StageResult("enrichment", processed, failed, checkpoint))


def run_geolocation() -> dict:
    rows = fetch_ungeolocated(SETTINGS.etl_batch_size)
    processed = 0
    failed = 0
    for row in rows:
        try:
            output = geolocate_record(row)
            upsert_geolocation(output)
            processed += 1
        except Exception as exc:  # noqa: BLE001
            failed += 1
            log_failure(stage_name="geolocation", error_message=str(exc), payload=row, source_url=row.get("source_url"))
    checkpoint = mark_checkpoint("geolocation", {"processed": processed, "failed": failed})
    logger.info("Geolocation completed. processed=%s failed=%s", processed, failed)
    return asdict(StageResult("geolocation", processed, failed, checkpoint))


def run_deduplication() -> dict:
    rows = fetch_for_dedup(SETTINGS.etl_batch_size)
    groups = deduplicate(rows)
    upserted = upsert_canonical_records(groups)
    checkpoint = mark_checkpoint("deduplication", {"groups": upserted, "input_size": len(rows)})
    logger.info("Deduplication completed. groups=%s input_size=%s", upserted, len(rows))
    return asdict(StageResult("deduplication", upserted, 0, checkpoint))
