from __future__ import annotations

import re


POSITIVE_WORDS = {"good", "great", "amazing", "love", "happy", "success", "inspire", "best", "positive"}
NEGATIVE_WORDS = {"bad", "sad", "hard", "hate", "worst", "negative", "failure", "pain", "angry"}


def normalize_text(text: str | None) -> str:
    if not text:
        return ""
    normalized = re.sub(r"\s+", " ", text.strip().lower())
    return normalized


def sentiment_score(text: str) -> float:
    tokens = re.findall(r"[a-z]+", text.lower())
    if not tokens:
        return 0.0
    positive_hits = sum(1 for t in tokens if t in POSITIVE_WORDS)
    negative_hits = sum(1 for t in tokens if t in NEGATIVE_WORDS)
    return max(min((positive_hits - negative_hits) / len(tokens), 1.0), -1.0)


def quality_score(title: str, body: str) -> float:
    token_count = len(re.findall(r"\w+", f"{title} {body}"))
    diversity = len(set(re.findall(r"[a-z]+", f"{title} {body}".lower())))
    if token_count == 0:
        return 0.0
    score = min(1.0, (token_count / 30.0) * 0.6 + (diversity / max(token_count, 1)) * 0.4)
    return round(score, 4)


def enrich_record(record: dict) -> dict:
    normalized_title = normalize_text(record.get("title"))
    normalized_body = normalize_text(record.get("body"))
    sentiment = round(sentiment_score(f"{normalized_title} {normalized_body}"), 4)
    quality = quality_score(normalized_title, normalized_body)
    return {
        "raw_record_id": record["id"],
        "normalized_title": normalized_title,
        "normalized_body": normalized_body,
        "sentiment_score": sentiment,
        "quality_score": quality,
    }
