"""Build the fictional fixtures (Example Law Group, Example Town, example.com data only)."""
import json
from pathlib import Path

FIX = Path(__file__).parent / "fixtures"


def card(pid, name, pro, score, reviews, rating, years, areas, precached=True):
    ld = {"@context": "http://schema.org", "@type": "Person",
          "@id": f"https://www.avvo.com/attorneys/00000-ex-{pid}.html", "name": name,
          "url": f"https://www.avvo.com/attorneys/00000-ex-{pid}.html",
          "worksFor": {"@type": "LocalBusiness", "address": {"addressLocality": "Example Town", "addressRegion": "EX",
                                                             "streetAddress": "1 Example Street"}}}
    rating_html = f'<div class="avvo-rating">Rating: <strong>{rating}</strong><span data-rating="{rating}"></span></div>' if rating else ""
    review_html = (f'<span class="review-score">{score}</span><span class="text-nowrap review-count">{reviews} reviews</span>'
                   if reviews else "")
    return f'''<div class="{'precached ' if precached else ''}serp-card organic-card gtm-tracking-container" data-professional-id="{pid}" data-is-pro="{'true' if pro else 'false'}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<h3 class="profile-name"><a href="#">{name}</a></h3><div class="rating-row">{review_html}</div>
<div class="address">Example Law Group<br/>1 Example Street, Example Town, EX</div>
<div class="license">Personal Injury Lawyer Licensed for {years} years</div>
<div class="practice"><span>Practice Areas:&nbsp;{areas}</span></div>
<span class="tagline-label">Call (555) 010-0000 today</span>
{rating_html}
</div>
'''


page = ('<html><head><title>Top Rated Example Town Personal Injury Lawyers</title></head><body>'
        '<div data-gtm-tracking="{&quot;practice&quot;:{&quot;id&quot;:104,&quot;name&quot;:&quot;Personal Injury&quot;}}"></div>'
        '<div class="serp-card sl-card js-zws">sponsored</div>'
        + card(101, "Example Attorney One", True, "5.0", 12, "10.0", 17, "Personal Injury, Workers Compensation")
        + card(102, "Example Attorney Two", False, None, 0, None, 9, "Personal Injury, Car Accidents and more", precached=False)
        + '<a href="/personal-injury-lawyer/ex/example_town.html?page=2">2</a>'
        '<a href="/personal-injury-lawyer/ex/example_town.html?page=7">7</a></body></html>')
FIX.mkdir(exist_ok=True)
(FIX / "directory_page.html").write_text(page, encoding="utf-8")
(FIX / "not_a_page.html").write_text("<html><title>Just a moment...</title></html>", encoding="utf-8")
