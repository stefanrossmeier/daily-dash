from __future__ import annotations

import httpx

DEFAULT_HEADERS = {
    "User-Agent": "daily-dash/1.0 (+https://github.com/stefanrossmeier/daily-dash)",
    "Accept": (
        "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.1"
    ),
}


def make_feed_client(timeout_seconds: float) -> httpx.Client:
    """Use the same request defaults for all RSS and Smart News feeds."""
    return httpx.Client(
        timeout=timeout_seconds,
        headers=DEFAULT_HEADERS,
        follow_redirects=True,
    )
