"""
Scraping entry point. Saves raw JSON pages to data/raw/YYYY-MM-DD/.

Usage:
    python scrape.py                        # all pages
    python scrape.py --max-pages 5          # first 5 pages only
    python scrape.py --start-page 10        # resume from page 10
"""
import argparse
import logging

from src.scraper.runner import scrape

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-page", type=int, default=1)
    parser.add_argument("--max-pages", type=int, default=None)
    args = parser.parse_args()
    scrape(start_page=args.start_page, max_pages=args.max_pages)
