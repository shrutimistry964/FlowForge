CREATE TABLE IF NOT EXISTS raw_records (
    id BIGSERIAL PRIMARY KEY,
    source_name TEXT NOT NULL,
    source_url TEXT NOT NULL,
    external_id TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT,
    author TEXT,
    scraped_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    payload_hash TEXT NOT NULL,
    UNIQUE (source_name, external_id)
);

CREATE TABLE IF NOT EXISTS enriched_records (
    id BIGSERIAL PRIMARY KEY,
    raw_record_id BIGINT NOT NULL REFERENCES raw_records(id) ON DELETE CASCADE,
    normalized_title TEXT NOT NULL,
    normalized_body TEXT,
    sentiment_score NUMERIC(5,4) NOT NULL,
    quality_score NUMERIC(5,4) NOT NULL,
    enriched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (raw_record_id)
);

CREATE TABLE IF NOT EXISTS geolocated_records (
    id BIGSERIAL PRIMARY KEY,
    raw_record_id BIGINT NOT NULL REFERENCES raw_records(id) ON DELETE CASCADE,
    country_code TEXT,
    country_name TEXT,
    city TEXT,
    latitude NUMERIC(10,6),
    longitude NUMERIC(10,6),
    geolocated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (raw_record_id)
);

CREATE TABLE IF NOT EXISTS canonical_records (
    id BIGSERIAL PRIMARY KEY,
    canonical_key TEXT NOT NULL UNIQUE,
    raw_record_ids BIGINT[] NOT NULL,
    representative_raw_record_id BIGINT NOT NULL REFERENCES raw_records(id) ON DELETE RESTRICT,
    duplicate_count INT NOT NULL DEFAULT 1,
    deduplicated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS etl_failures (
    id BIGSERIAL PRIMARY KEY,
    stage_name TEXT NOT NULL,
    source_name TEXT,
    source_url TEXT,
    external_id TEXT,
    error_message TEXT NOT NULL,
    payload JSONB,
    failed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_raw_records_hash ON raw_records(payload_hash);
CREATE INDEX IF NOT EXISTS idx_raw_records_scraped_at ON raw_records(scraped_at);
