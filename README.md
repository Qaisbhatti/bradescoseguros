# Bradesco Seguros

Brazilian insurance product catalogue.

## What this is

Python scraper that collects structured data from **Bradesco Seguros**. Pages are fetched, parsed, and written to a JSON/CSV dataset.

## Script

- `playwright_v4.py` — entry point.

Run:

```bash
python playwright_v4.py
```

You may need to `pip install` the libraries the script imports (requests / httpx / playwright / selenium / pandas / beautifulsoup4 — see the top of the script).

## Data

- `Interna_o Hospitalar.json` — scraped output (~0.2 MB).

## Status

Personal scraping project. Code is provided as-is.

## Notes

- This project was written for educational purposes.
- Respect the target site's `robots.txt` and terms of service before re-running.
