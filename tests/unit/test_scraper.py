import types

import etl.scraper as scraper


def test_scraper_handles_pagination(monkeypatch):
    page_one = """
    <html><body>
      <div class="quote"><span class="text">"One"</span><small class="author">A</small></div>
      <li class="next"><a href="/page/2/">Next</a></li>
    </body></html>
    """
    page_two = """
    <html><body>
      <div class="quote"><span class="text">"Two"</span><small class="author">B</small></div>
    </body></html>
    """
    responses = [page_one, page_two]

    class DummyResponse:
        def __init__(self, text: str):
            self.text = text

        def raise_for_status(self):
            return None

    def fake_get(url, timeout=20, proxies=None):  # noqa: ANN001
        return DummyResponse(responses.pop(0))

    monkeypatch.setattr(scraper.requests, "get", fake_get)
    monkeypatch.setattr(
        scraper,
        "SETTINGS",
        types.SimpleNamespace(
            scrape_urls=("https://quotes.toscrape.com/",),
            scrape_max_pages=3,
            scrape_proxies=(),
        ),
    )

    out = scraper.scrape_quotes()
    assert len(out) == 2
    assert out[0]["author"] == "A"
    assert out[1]["author"] == "B"
