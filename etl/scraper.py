from __future__ import annotations

import uuid
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from etl.config import SETTINGS


def _proxy_for_index(index: int) -> dict[str, str] | None:
    if not SETTINGS.scrape_proxies:
        return None
    chosen = SETTINGS.scrape_proxies[index % len(SETTINGS.scrape_proxies)]
    return {"http": chosen, "https": chosen}


def _fetch_page(url: str, page_idx: int) -> requests.Response:
    response = requests.get(url, timeout=20, proxies=_proxy_for_index(page_idx))
    response.raise_for_status()
    return response


def scrape_quotes() -> list[dict[str, str]]:
    scraped: list[dict[str, str]] = []
    page_idx = 0
    for source_url in SETTINGS.scrape_urls:
        page_url = source_url
        pages_seen = 0
        while page_url and pages_seen < SETTINGS.scrape_max_pages:
            response = _fetch_page(page_url, page_idx)
            page_idx += 1
            pages_seen += 1
            soup = BeautifulSoup(response.text, "html.parser")
            quote_blocks = soup.select("div.quote")

            for block in quote_blocks:
                quote_text = block.select_one("span.text")
                quote_author = block.select_one("small.author")
                if not quote_text:
                    continue
                body = quote_text.get_text(strip=True).strip('"')
                author = quote_author.get_text(strip=True) if quote_author else "unknown"
                external_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source_url}:{author}:{body}"))
                scraped.append(
                    {
                        "source_name": "quotes.toscrape",
                        "source_url": page_url,
                        "external_id": external_id,
                        "title": body[:90],
                        "body": body,
                        "author": author,
                    }
                )

            next_button = soup.select_one("li.next a")
            page_url = urljoin(page_url, next_button["href"]) if next_button and next_button.get("href") else None
    return scraped
