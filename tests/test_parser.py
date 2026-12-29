"""Offline tests. Fixtures use fictional data only."""

from pathlib import Path

import pytest

from avvo_scraper import AvvoScraper, PageError, directory_url, parse_directory, sponsored_count, total_pages

FIX = Path(__file__).parent / "fixtures"


def read(name):
    return (FIX / name).read_text(encoding="utf-8")


def test_directory_url():
    assert directory_url("personal injury", "IL", "Chicago") == "https://www.avvo.com/personal-injury-lawyer/il/chicago.html"
    assert directory_url("Divorce lawyer", "ca", "Los Angeles", 2) == "https://www.avvo.com/divorce-lawyer/ca/los_angeles.html?page=2"


def test_cards():
    rows = parse_directory(read("directory_page.html"))
    assert [r["lawyer_id"] for r in rows] == [101, 102]  # both card variants, sponsored skipped
    one, two = rows
    assert one["name"] == "Example Attorney One" and one["city"] == "Example Town" and one["state"] == "EX"
    assert (one["review_score"], one["review_count"], one["avvo_rating"], one["years_licensed"]) == (5.0, 12, 10.0, 17)
    assert one["practice_areas"] == ["Personal Injury", "Workers Compensation"]
    assert one["is_pro"] is True and one["page_practice_area"] == "Personal Injury"
    assert two["avvo_rating"] is None and two["review_count"] == 0 and two["is_pro"] is False
    assert two["practice_areas"] == ["Personal Injury", "Car Accidents"]


def test_left_out_fields():
    row = parse_directory(read("directory_page.html"))[0]
    text = repr(row)
    assert "555" not in text and "Example Street" not in text  # no phone, no street address


def test_page_info():
    page = read("directory_page.html")
    assert total_pages(page) == 7
    assert sponsored_count(page) == 1
    with pytest.raises(PageError):
        parse_directory(read("not_a_page.html"))


class FakeResponse:
    def __init__(self, text, status=200):
        self.text, self.status_code = text, status


class FakeSession:
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def get(self, url, params=None, timeout=None):
        self.calls.append(params["url"])
        return FakeResponse(self.pages.pop(0))


def test_lawyers_dedupes_across_pages(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)
    page = read("directory_page.html")
    session = FakeSession([page, page])
    rows = AvvoScraper(token="x", session=session).lawyers("personal injury", "EX", "Example Town", max_pages=2)
    assert len(rows) == 2
    assert session.calls[1].endswith("example_town.html?page=2")
