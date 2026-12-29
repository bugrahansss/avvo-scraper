"""Read Avvo lawyer directory pages (ratings, review counts, years licensed, practice areas) with Python."""

from .client import AvvoScraper, ScrapeError
from .parser import LAWYER_FIELDS, PageError, directory_url, parse_directory, sponsored_count, total_pages

__version__ = "0.1.0"
__all__ = ["AvvoScraper", "ScrapeError", "PageError", "parse_directory", "directory_url",
           "total_pages", "sponsored_count", "LAWYER_FIELDS"]
