from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest

from daily_dash.config.models import NewsSourceSet, RssSourceConfig
from daily_dash.retrieval import feed_client, rss, smart_news


@pytest.mark.parametrize("smart,failures", [(False, 0), (True, 1), (True, 3)])
def test_feed_defaults_redirects_and_smart_retry_policy(
    monkeypatch: pytest.MonkeyPatch, smart: bool, failures: int
) -> None:
    requests: list[httpx.Request] = []
    sleeps: list[float] = []
    feed = (Path(__file__).parents[1] / "fixtures/news/sample.rss.xml").read_bytes()

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) <= failures:
            return httpx.Response(503)
        if request.url.path == "/feed":
            return httpx.Response(302, headers={"Location": "/redirected"})
        return httpx.Response(200, content=feed)

    client_type = httpx.Client
    transport = httpx.MockTransport(handle)
    monkeypatch.setattr(
        feed_client.httpx, "Client", lambda **kw: client_type(transport=transport, **kw)
    )
    monkeypatch.setattr(smart_news.time, "sleep", sleeps.append)
    sources = NewsSourceSet(
        source_set_id="test",
        sources=[RssSourceConfig(id="test", name="Test", url="https://example.test/feed")],
    )
    options = dict(
        max_items_per_source=20,
        lookback_hours=8,
        retrieved_at=datetime(2026, 8, 27, 10, tzinfo=UTC),
        timeout_seconds=7.0,
    )
    if smart:
        items, diagnostics = smart_news.retrieve_smart_source_set(sources, **options)
    else:
        items, diagnostics = rss.retrieve_source_set(sources, **options)

    assert diagnostics[0].ok is (failures < 3)
    assert len(items) == (1 if failures < 3 else 0)
    assert len(requests) == (failures + 2 if failures < 3 else 3)
    assert sleeps == [0.6 * (n + 1) for n in range(min(failures, 2))]
    for request in requests:
        assert request.headers["User-Agent"].startswith("daily-dash/")
        assert "application/rss+xml" in request.headers["Accept"]
        assert request.extensions["timeout"] == dict.fromkeys(
            ["connect", "read", "write", "pool"], 7.0
        )
