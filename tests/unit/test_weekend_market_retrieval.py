from datetime import UTC, datetime
from pathlib import Path

from daily_dash.config import WeekendMarketSourceSet, load_weekend_market_source_set
from daily_dash.contracts import MarketGroup, RawMarketAsset, RawMarketSnapshot
from daily_dash.retrieval.weekend_markets import (
    IgWeekendMarketRetriever,
    MixedWeekendMarketRetriever,
    parse_ig_weekend_quote,
)

ROOT = Path(__file__).resolve().parents[2]


def test_visible_ig_weekend_quote_parser() -> None:
    html = "<div>Verkauf 26361.9 Kauf 26396.9 61.9(0.24%) Hoch 26409.9</div>"
    assert parse_ig_weekend_quote(html) == (26361.9, 26396.9, 0.24)


def test_ig_weekend_retriever_preserves_partial_failures() -> None:
    source_set = WeekendMarketSourceSet.model_validate(
        {
            "pipeline": "markets-weekend",
            "source_set_id": "markets-weekend",
            "provider": "ig-weekend",
            "quotes": [
                {
                    "id": "dax",
                    "name": "Germany 40",
                    "url": "https://example.test/dax",
                    "price_decimals": 1,
                },
                {
                    "id": "gold",
                    "name": "Gold",
                    "url": "https://example.test/gold",
                    "price_decimals": 1,
                },
            ],
        }
    )

    pages = {
        "https://example.test/dax": "Verkauf 100.0 Kauf 101.0 2.0(2.02%)",
        "https://example.test/gold": "temporarily unavailable",
    }
    retriever = IgWeekendMarketRetriever(fetcher=lambda url: pages[url])
    snapshot = retriever.retrieve(
        source_set,
        run_id="run-1",
        retrieved_at=datetime(2026, 8, 29, 8, 30, tzinfo=UTC),
    )

    assert snapshot.quotes[0].bid == 100.0
    assert snapshot.quotes[0].ask == 101.0
    assert snapshot.quotes[0].change_pct == 2.02
    assert snapshot.quotes[0].error is None
    assert snapshot.quotes[1].error == "missing bid, ask, change"


def test_weekend_source_set_uses_provider_overrides_without_changing_ig_pages() -> None:
    source_set = load_weekend_market_source_set(
        ROOT / "config" / "sources" / "markets-weekend.yaml"
    )
    quotes = {quote.id: quote for quote in source_set.quotes}

    assert set(quotes) == {
        "oil-us-crude",
        "germany-40",
        "us-tech-100",
        "gold",
        "wall-street",
        "eurusd",
        "btc",
        "eth",
    }
    assert {
        quote_id: (
            quotes[quote_id].name,
            str(quotes[quote_id].url),
            quotes[quote_id].price_decimals,
            source_set.provider_for(quotes[quote_id]),
        )
        for quote_id in (
            "oil-us-crude",
            "germany-40",
            "us-tech-100",
            "gold",
            "wall-street",
            "eurusd",
        )
    } == {
        "oil-us-crude": (
            "Oil (US Crude)",
            "https://www.ig.com/de/indizes/maerkte-indizes/weekend-oil---us-crude",
            1,
            "ig-weekend",
        ),
        "germany-40": (
            "Germany 40 (DAX)",
            "https://www.ig.com/de/indizes/maerkte-indizes/weekend-germany-40",
            1,
            "ig-weekend",
        ),
        "us-tech-100": (
            "US Tech 100",
            "https://www.ig.com/de/indizes/maerkte-indizes/weekend-us-tech-100-e1",
            1,
            "ig-weekend",
        ),
        "gold": (
            "Gold",
            "https://www.ig.com/de/indizes/maerkte-indizes/weekend-gold",
            1,
            "ig-weekend",
        ),
        "wall-street": (
            "Wall Street",
            "https://www.ig.com/de/indizes/maerkte-indizes/weekend-wall-street",
            1,
            "ig-weekend",
        ),
        "eurusd": (
            "EUR/USD",
            "https://www.ig.com/de/indizes/markets-indizes/wochenend-eurusd",
            5,
            "ig-weekend",
        ),
    }
    assert [source_set.provider_for(quotes[quote_id]) for quote_id in quotes] == [
        "ig-weekend",
        "ig-weekend",
        "ig-weekend",
        "ig-weekend",
        "ig-weekend",
        "ig-weekend",
        "yfinance",
        "yfinance",
    ]
    assert quotes["btc"].symbol == "BTC-USD"
    assert quotes["btc"].group is MarketGroup.CRYPTO
    assert quotes["btc"].ath is not None
    assert quotes["btc"].ath.symbol == "BTC-USD"
    assert quotes["btc"].ath.period == "max"
    assert quotes["eth"].symbol == "ETH-USD"
    assert quotes["eth"].group is MarketGroup.CRYPTO


def test_mixed_retriever_dispatches_yfinance_and_keeps_source_order() -> None:
    source_set = load_weekend_market_source_set(
        ROOT / "config" / "sources" / "markets-weekend.yaml"
    )

    class FakeYahooRetriever:
        def retrieve(self, market_sources, *, run_id, retrieved_at):
            assert [asset.symbol for asset in market_sources.assets] == ["BTC-USD", "ETH-USD"]
            return RawMarketSnapshot(
                run_id=run_id,
                source_set=market_sources.source_set_id,
                retrieved_at=retrieved_at,
                assets=[
                    RawMarketAsset(
                        asset_id="btc",
                        name="BTC",
                        symbol="BTC-USD",
                        group=MarketGroup.CRYPTO,
                        last=60_000,
                        previous_close=50_000,
                        ath_label="Bitcoin",
                        ath_symbol="BTC-USD",
                        ath_last=60_000,
                        ath_high=70_000,
                    ),
                    RawMarketAsset(
                        asset_id="eth",
                        name="ETH",
                        symbol="ETH-USD",
                        group=MarketGroup.CRYPTO,
                        last=3_000,
                        previous_close=3_100,
                    ),
                ],
            )

    ig_retriever = IgWeekendMarketRetriever(fetcher=lambda _: "Verkauf 100 Kauf 101 1(1.0%)")
    snapshot = MixedWeekendMarketRetriever(ig_retriever, FakeYahooRetriever()).retrieve(
        source_set,
        run_id="run-mixed",
        retrieved_at=datetime(2026, 8, 29, 8, 30, tzinfo=UTC),
    )

    assert [quote.quote_id for quote in snapshot.quotes] == [
        quote.id for quote in source_set.quotes
    ]
    btc, eth = snapshot.quotes[-2:]
    assert btc.last == 60_000
    assert btc.previous_close == 50_000
    assert btc.ath_label == "Bitcoin"
    assert btc.ath_high == 70_000
    assert btc.url == "https://finance.yahoo.com/quote/BTC-USD"
    assert eth.last == 3_000
    assert eth.previous_close == 3_100
