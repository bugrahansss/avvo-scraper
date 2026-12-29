"""Fetch Avvo directory pages through the Scrape.do API.

Avvo sits behind Cloudflare. Through Scrape.do a plain request (no extra
parameters) returns the full server-rendered directory page for 1 credit.
robots.txt allows the directory pages and their ``?page=N`` pagination, and
disallows search, reviews pages and contact pages; this client only requests
directory pages and waits 2 seconds between requests by default.
"""

from __future__ import annotations

import os
import time
from typing import Iterator, List, Optional

import requests

from .parser import PageError, directory_url, parse_directory, sponsored_count, total_pages

API_URL = "https://api.scrape.do/"
TOKEN_ENV = "SCRAPEDO_TOKEN"


class ScrapeError(RuntimeError):
    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class AvvoScraper:
    """Read Avvo lawyer directory pages by practice area and city.

    >>> scraper = AvvoScraper(token="YOUR_SCRAPEDO_TOKEN")
    >>> rows = scraper.lawyers("personal injury", "IL", "Chicago", max_pages=3)
    """

    def __init__(self, token: Optional[str] = None, delay: float = 2.0, timeout: float = 120.0,
                 retries: int = 2, session: Optional[requests.Session] = None):
        self.token = token or os.environ.get(TOKEN_ENV, "")
        if not self.token:
            raise ValueError(f"A Scrape.do API token is required. Pass token=... or set {TOKEN_ENV}.")
        self.delay = max(1.0, delay)
        self.timeout = timeout
        self.retries = max(0, retries)
        self.session = session or requests.Session()
        self._last = 0.0
        self.last_page_info = {}

    def fetch(self, url: str) -> str:
        params = {"token": self.token, "url": url}
        last_error: Optional[ScrapeError] = None
        for attempt in range(self.retries + 1):
            wait = self._last + self.delay - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            try:
                response = self.session.get(API_URL, params=params, timeout=self.timeout)
            except requests.RequestException as exc:
                last_error = ScrapeError(f"Request failed: {exc}")
            else:
                self._last = time.monotonic()
                if response.status_code == 200 and response.text:
                    return response.text
                last_error = ScrapeError(f"Request failed with status {response.status_code}",
                                         status_code=response.status_code)
                if 400 <= response.status_code < 500 and response.status_code != 429:
                    break
            self._last = time.monotonic()
            if attempt < self.retries:
                time.sleep(2 * (attempt + 1))
        assert last_error is not None
        raise last_error

    def page(self, practice: str, state: str, city: str, page: int = 1) -> List[dict]:
        """One directory page: up to 20 organic lawyers."""
        html = self.fetch(directory_url(practice, state, city, page))
        self.last_page_info = {"total_pages": total_pages(html), "sponsored": sponsored_count(html)}
        return parse_directory(html)

    def iter_lawyers(self, practice: str, state: str, city: str, max_pages: int = 1) -> Iterator[dict]:
        seen = set()
        for n in range(1, max_pages + 1):
            try:
                rows = self.page(practice, state, city, n)
            except PageError:
                return
            for row in rows:
                if row["lawyer_id"] in seen:
                    continue
                seen.add(row["lawyer_id"])
                yield row
            total = self.last_page_info.get("total_pages")
            if total is not None and n >= total:
                return

    def lawyers(self, practice: str, state: str, city: str, max_pages: int = 1) -> List[dict]:
        return list(self.iter_lawyers(practice, state, city, max_pages))
