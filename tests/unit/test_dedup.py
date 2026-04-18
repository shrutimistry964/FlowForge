from etl.dedup import deduplicate


def test_deduplicate_groups_similar_records():
    rows = [
        {"id": 1, "title": "Hello, World!", "body": "Sample body"},
        {"id": 2, "title": "hello world", "body": "sample body"},
        {"id": 3, "title": "Different", "body": "Record"},
    ]
    groups = deduplicate(rows)
    grouped = {g["duplicate_count"] for g in groups}
    assert 2 in grouped
    assert 1 in grouped
