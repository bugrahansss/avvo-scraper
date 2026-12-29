"""Command line entry point.

    avvo-scraper lawyers "personal injury" IL Chicago --pages 3 -f csv -o chicago_pi.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from . import __version__
from .client import TOKEN_ENV, AvvoScraper, ScrapeError
from .parser import LAWYER_FIELDS, PageError


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="avvo-scraper",
                                description="Read Avvo lawyer directory pages into JSON or CSV.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    l = sub.add_parser("lawyers", help="Lawyers listed for a practice area in a city")
    l.add_argument("practice", help='Practice area, for example "personal injury" or divorce')
    l.add_argument("state", help="Two-letter state code, for example IL")
    l.add_argument("city", help='City, for example Chicago or "Los Angeles"')
    l.add_argument("--pages", type=int, default=1, help="Directory pages to read (20 lawyers each)")
    l.add_argument("-t", "--token", help=f"Scrape.do API token (default: ${TOKEN_ENV})")
    l.add_argument("--delay", type=float, default=2.0, help="Seconds between requests (min 1)")
    l.add_argument("-f", "--format", choices=("json", "csv"), default="json")
    l.add_argument("-o", "--output")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rows = AvvoScraper(token=args.token, delay=args.delay).lawyers(args.practice, args.state, args.city, args.pages)
    except (ValueError, ScrapeError, PageError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    out = open(args.output, "w", encoding="utf-8", newline="") if args.output else sys.stdout
    try:
        if args.format == "json":
            json.dump(rows, out, ensure_ascii=False, indent=2)
            out.write("\n")
        else:
            w = csv.DictWriter(out, fieldnames=LAWYER_FIELDS)
            w.writeheader()
            for r in rows:
                w.writerow({**r, "practice_areas": "; ".join(r["practice_areas"])})
    finally:
        if args.output:
            out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
