"""Parse Avvo lawyer directory pages (/<practice>-lawyer/<state>/<city>.html).

Each page lists up to 20 organic lawyer cards (``div.serp-card.organic-card``)
plus a few sponsored cards. Every organic card carries:

* ``data-professional-id`` and ``data-is-pro`` on the card itself;
* a ``schema.org/Person`` JSON-LD block (name, profile URL, office city);
* the review score and review count (Avvo and Lawyers.com reviews combined);
* "Licensed for N years" and the practice areas;
* the Avvo Rating (``data-rating``, 1.0 to 10.0).

Phone numbers, street addresses, taglines, headshots and review snippets are
on the page too. This parser deliberately leaves them out.
"""

from __future__ import annotations

import html as _html
import json
import re
from typing import Dict, List, Optional

BASE = "https://www.avvo.com"

LAWYER_FIELDS = [
    "lawyer_id", "name", "city", "state", "page_practice_area", "review_score",
    "review_count", "avvo_rating", "years_licensed", "practice_areas", "is_pro", "profile_url",
]

_CARD_SPLIT = re.compile(r'<div class="(?:precached )?serp-card organic-card')
_SPONSORED = re.compile(r'<div class="serp-card sl-card')


class PageError(ValueError):
    """Raised when a page is not an Avvo directory page we can read."""


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_")


def directory_url(practice: str, state: str, city: str, page: int = 1) -> str:
    """'personal injury', 'IL', 'Chicago' -> .../personal-injury-lawyer/il/chicago.html"""
    p = re.sub(r"[^a-z0-9]+", "-", practice.strip().lower()).strip("-")
    if p.endswith("-lawyer"):
        p = p[: -len("-lawyer")]
    url = f"{BASE}/{p}-lawyer/{state.strip().lower()}/{_slug(city)}.html"
    return url if page <= 1 else f"{url}?page={page}"


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def _num(pattern: str, text: str, cast=float):
    m = re.search(pattern, text, re.S)
    return cast(m.group(1).replace(",", "")) if m else None


def total_pages(page: str) -> Optional[int]:
    pages = [int(p) for p in re.findall(r'\.html\?page=(\d+)"', page)]
    return max(pages) if pages else (1 if _CARD_SPLIT.search(page) else None)


def sponsored_count(page: str) -> int:
    return len(_SPONSORED.findall(page))


def parse_directory(page: str) -> List[Dict]:
    """The organic lawyer cards of one directory page (sponsored cards skipped)."""
    parts = _CARD_SPLIT.split(page)
    if len(parts) < 2:
        raise PageError("No lawyer cards in this page")
    m = re.search(r'&quot;practice&quot;:\{&quot;id&quot;:\d+,&quot;name&quot;:&quot;([^&]+)&quot;', page)
    page_practice = _html.unescape(m.group(1)) if m else None
    rows = []
    for card in parts[1:]:
        card = re.split(r'<div class="(?:precached )?serp-card', card)[0]
        ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', card, re.S)
        person = json.loads(ld.group(1)) if ld else {}
        addr = (person.get("worksFor") or {}).get("address") or {}
        lic = re.search(r'<div class="license">(.*?)</div>', card, re.S)
        lic_text = _text(lic.group(1)) if lic else ""
        prac = re.search(r'<div class="practice">(.*?)</div>', card, re.S)
        areas = _text(prac.group(1)).replace("Practice Areas:", "").strip() if prac else ""
        rows.append({
            "lawyer_id": _num(r'data-professional-id="(\d+)"', card, int),
            "name": person.get("name"),
            "city": addr.get("addressLocality"),
            "state": addr.get("addressRegion"),
            "page_practice_area": page_practice,
            "review_score": _num(r'<span class="review-score">([\d.]+)</span>', card),
            "review_count": _num(r'class="text-nowrap review-count">\s*([\d,]+) reviews?', card, int) or 0,
            "avvo_rating": _num(r'data-rating="([\d.]+)"', card),
            "years_licensed": _num(r"Licensed for (\d+) years?", lic_text, int),
            "practice_areas": [a.strip() for a in re.split(r",| and more", areas) if a.strip()],
            "is_pro": 'data-is-pro="true"' in card[:400],
            "profile_url": (person.get("url") or "").split("?")[0] or None,
        })
    return rows
