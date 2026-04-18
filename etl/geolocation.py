from __future__ import annotations

import hashlib


COUNTRY_FIXTURES = [
    ("US", "United States", "New York", 40.7128, -74.0060),
    ("IN", "India", "Mumbai", 19.0760, 72.8777),
    ("DE", "Germany", "Berlin", 52.5200, 13.4050),
    ("BR", "Brazil", "Sao Paulo", -23.5505, -46.6333),
    ("JP", "Japan", "Tokyo", 35.6762, 139.6503),
]


def deterministic_geo(seed_value: str) -> dict:
    digest = hashlib.sha256(seed_value.encode("utf-8")).hexdigest()
    idx = int(digest[:6], 16) % len(COUNTRY_FIXTURES)
    country_code, country_name, city, latitude, longitude = COUNTRY_FIXTURES[idx]
    return {
        "country_code": country_code,
        "country_name": country_name,
        "city": city,
        "latitude": latitude,
        "longitude": longitude,
    }


def geolocate_record(record: dict) -> dict:
    seed = f'{record.get("title", "")}:{record.get("source_url", "")}'
    geo = deterministic_geo(seed)
    geo["raw_record_id"] = record["id"]
    return geo
