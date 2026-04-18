from __future__ import annotations

import hashlib
import json
from contextlib import contextmanager
from typing import Any, Iterable

import psycopg2
from psycopg2.extras import Json, RealDictCursor

from etl.config import SETTINGS


def get_conn():
    return psycopg2.connect(
        host=SETTINGS.postgres_host,
        port=SETTINGS.postgres_port,
        user=SETTINGS.postgres_user,
        password=SETTINGS.postgres_password,
        dbname=SETTINGS.postgres_db,
    )


@contextmanager
def get_cursor(dict_cursor: bool = False):
    conn = get_conn()
    try:
        cursor_factory = RealDictCursor if dict_cursor else None
        with conn.cursor(cursor_factory=cursor_factory) as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def deterministic_hash(payload: dict[str, Any]) -> str:
    normalized = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def insert_raw_records(records: Iterable[dict[str, Any]]) -> int:
    inserted = 0
    with get_cursor() as cur:
        for rec in records:
            payload_hash = deterministic_hash(rec)
            cur.execute(
                """
                INSERT INTO raw_records (
                    source_name, source_url, external_id, title, body, author, payload_hash
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (source_name, external_id) DO NOTHING
                """,
                (
                    rec["source_name"],
                    rec["source_url"],
                    rec["external_id"],
                    rec["title"],
                    rec.get("body"),
                    rec.get("author"),
                    payload_hash,
                ),
            )
            inserted += cur.rowcount
    return inserted


def fetch_unenriched(limit: int) -> list[dict[str, Any]]:
    with get_cursor(dict_cursor=True) as cur:
        cur.execute(
            """
            SELECT r.id, r.title, r.body, r.author, r.source_name, r.source_url, r.external_id
            FROM raw_records r
            LEFT JOIN enriched_records e ON e.raw_record_id = r.id
            WHERE e.id IS NULL
            ORDER BY r.id
            LIMIT %s
            """,
            (limit,),
        )
        return list(cur.fetchall())


def upsert_enriched(record: dict[str, Any]) -> None:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO enriched_records (
                raw_record_id, normalized_title, normalized_body, sentiment_score, quality_score
            ) VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (raw_record_id) DO UPDATE
            SET normalized_title = EXCLUDED.normalized_title,
                normalized_body = EXCLUDED.normalized_body,
                sentiment_score = EXCLUDED.sentiment_score,
                quality_score = EXCLUDED.quality_score,
                enriched_at = NOW()
            """,
            (
                record["raw_record_id"],
                record["normalized_title"],
                record["normalized_body"],
                record["sentiment_score"],
                record["quality_score"],
            ),
        )


def fetch_ungeolocated(limit: int) -> list[dict[str, Any]]:
    with get_cursor(dict_cursor=True) as cur:
        cur.execute(
            """
            SELECT r.id, r.title, r.body, r.source_url
            FROM raw_records r
            LEFT JOIN geolocated_records g ON g.raw_record_id = r.id
            WHERE g.id IS NULL
            ORDER BY r.id
            LIMIT %s
            """,
            (limit,),
        )
        return list(cur.fetchall())


def upsert_geolocation(record: dict[str, Any]) -> None:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO geolocated_records (
                raw_record_id, country_code, country_name, city, latitude, longitude
            ) VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (raw_record_id) DO UPDATE
            SET country_code = EXCLUDED.country_code,
                country_name = EXCLUDED.country_name,
                city = EXCLUDED.city,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                geolocated_at = NOW()
            """,
            (
                record["raw_record_id"],
                record.get("country_code"),
                record.get("country_name"),
                record.get("city"),
                record.get("latitude"),
                record.get("longitude"),
            ),
        )


def fetch_for_dedup(limit: int) -> list[dict[str, Any]]:
    with get_cursor(dict_cursor=True) as cur:
        cur.execute(
            """
            SELECT r.id, r.title, COALESCE(r.body, '') AS body
            FROM raw_records r
            ORDER BY r.id DESC
            LIMIT %s
            """,
            (limit,),
        )
        return list(cur.fetchall())


def upsert_canonical_records(canonical_payload: list[dict[str, Any]]) -> int:
    upserted = 0
    with get_cursor() as cur:
        for row in canonical_payload:
            cur.execute(
                """
                INSERT INTO canonical_records (
                    canonical_key, raw_record_ids, representative_raw_record_id, duplicate_count
                ) VALUES (%s, %s, %s, %s)
                ON CONFLICT (canonical_key) DO UPDATE
                SET raw_record_ids = EXCLUDED.raw_record_ids,
                    representative_raw_record_id = EXCLUDED.representative_raw_record_id,
                    duplicate_count = EXCLUDED.duplicate_count,
                    deduplicated_at = NOW()
                """,
                (
                    row["canonical_key"],
                    row["raw_record_ids"],
                    row["representative_raw_record_id"],
                    row["duplicate_count"],
                ),
            )
            upserted += 1
    return upserted


def log_failure(
    stage_name: str,
    error_message: str,
    payload: dict[str, Any] | None = None,
    source_name: str | None = None,
    source_url: str | None = None,
    external_id: str | None = None,
) -> None:
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO etl_failures (
                stage_name, source_name, source_url, external_id, error_message, payload
            ) VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (stage_name, source_name, source_url, external_id, error_message, Json(payload or {})),
        )


def fetch_metrics_snapshot() -> dict[str, int]:
    with get_cursor(dict_cursor=True) as cur:
        cur.execute(
            """
            SELECT
              (SELECT COUNT(*) FROM raw_records) AS raw_count,
              (SELECT COUNT(*) FROM enriched_records) AS enriched_count,
              (SELECT COUNT(*) FROM geolocated_records) AS geolocated_count,
              (SELECT COUNT(*) FROM canonical_records) AS canonical_count,
              (SELECT COUNT(*) FROM etl_failures) AS failures_count
            """
        )
        row = cur.fetchone() or {}
        return {
            "raw_count": int(row.get("raw_count", 0)),
            "enriched_count": int(row.get("enriched_count", 0)),
            "geolocated_count": int(row.get("geolocated_count", 0)),
            "canonical_count": int(row.get("canonical_count", 0)),
            "failures_count": int(row.get("failures_count", 0)),
        }
