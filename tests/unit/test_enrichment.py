from etl.enrichment import enrich_record, normalize_text


def test_normalize_text():
    assert normalize_text("  Hello   WORLD ") == "hello world"


def test_enrich_record_generates_scores():
    row = {"id": 7, "title": "Great Success", "body": "I love this positive outcome."}
    out = enrich_record(row)
    assert out["raw_record_id"] == 7
    assert out["normalized_title"] == "great success"
    assert out["sentiment_score"] > 0
    assert 0 <= out["quality_score"] <= 1
