"""Compare PRO share and ratings between the first and a deep directory page."""
from avvo_scraper import AvvoScraper

scraper = AvvoScraper()
for page in (1, 60):
    rows = scraper.page("personal injury", "IL", "Chicago", page)
    pro = sum(r["is_pro"] for r in rows)
    unrated = sum(r["avvo_rating"] is None for r in rows)
    print(f"page {page}: {len(rows)} lawyers, {pro} PRO, {unrated} without an Avvo Rating")
