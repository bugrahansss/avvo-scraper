# avvo-scraper

Read [Avvo](https://www.avvo.com/) lawyer directory pages with Python: for a practice area in a city, get each listed lawyer's Avvo Rating, review score and review count, years licensed, practice areas and PRO status, 20 lawyers per page.

Requests go through [Scrape.do](https://scrape.do/?utm_source=github&utm_medium=readme&utm_campaign=avvo-scraper). Avvo sits behind Cloudflare; through Scrape.do each directory page comes back as full server-rendered HTML for 1 credit.

```bash
pip install avvo-scraper
export SCRAPEDO_TOKEN=your_token

avvo-scraper lawyers "personal injury" IL Chicago --pages 3 -f csv -o chicago_pi.csv
avvo-scraper lawyers divorce CA "Los Angeles" --pages 2 -f json
```

```python
from avvo_scraper import AvvoScraper

scraper = AvvoScraper()                      # reads SCRAPEDO_TOKEN
rows = scraper.lawyers("immigration", "TX", "Houston", max_pages=2)
rated = [r for r in rows if r["avvo_rating"] is not None]
print(len(rows), sum(r["avvo_rating"] == 10.0 for r in rated), scraper.last_page_info)
```

## Fields

`lawyer_id, name, city, state, page_practice_area, review_score, review_count, avvo_rating, years_licensed, practice_areas, is_pro, profile_url`

The page also shows phone numbers, street addresses, marketing taglines, headshots and review snippets. The parser leaves all of them out on purpose.

## Where the data is

Directory pages live at `/<practice>-lawyer/<state>/<city>.html` with `?page=N` pagination. Each organic card carries `data-professional-id` and `data-is-pro`, a `schema.org/Person` JSON-LD block (name, profile URL, office city and state), the combined Avvo and Lawyers.com review score and count, "Licensed for N years", the practice areas, and the Avvo Rating in `data-rating`.

## Things that will trip you up

- **Two card variants.** Cards near the top are marked `precached serp-card organic-card`; deeper cards drop `precached`. Matching only the first variant returned 5 of 20 lawyers on page 60.
- **The order is not neutral.** On Chicago personal injury page 1, all 20 lawyers were PRO subscribers and 14 had a 10.0 rating; on page 60 none were PRO, 16 had no Avvo Rating and none had a review. Sample across pages before you compare.
- **No rating is not a zero.** `avvo_rating` is `None` when the card shows no rating.
- **City pages are not city-only.** On that same page 1, 7 of 20 lawyers had their office outside Chicago and 2 outside Illinois.
- **Sponsored cards are separate.** 0 to 3 per page, with their own markup; they are skipped and counted in `last_page_info["sponsored"]`.

## Responsible use

robots.txt allows directory pages and their pagination; it disallows search, reviews pages, contact pages and messaging, which this package never requests. The client waits 2 seconds between requests by default. These are listings of real professionals: keep to professional directory data, do not collect phone numbers or reviews, do not use the data for unsolicited marketing that breaks local law, and read Avvo's terms before commercial or large-scale use. This is not legal advice.

## Development

```bash
pip install -e . pytest
pytest            # offline, fictional fixtures
```

MIT licence.
