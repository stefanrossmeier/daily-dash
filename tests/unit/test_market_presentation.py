from datetime import UTC, datetime

from daily_dash.config import MarketsProfile
from daily_dash.contracts import MarketGroup, MarketReportData, ProcessedMarketAsset
from daily_dash.presentation.markets import _build_table, render_markets_report


def _profile() -> MarketsProfile:
    return MarketsProfile.model_validate(
        {
            "schema_version": 1,
            "profile_id": "markets",
            "pipeline": "markets",
            "source_set": "markets",
            "presentation": {
                "title": "Market Snapshot",
                "timezone": "Europe/Berlin",
                "change_highlight_threshold_pct": 1.0,
                "data_issue_limit": 8,
            },
        }
    )


def test_market_report_preserves_legacy_presentation_elements() -> None:
    report = MarketReportData(
        run_id="run-1",
        profile="markets",
        generated_at=datetime(2026, 8, 26, 18, 0, tzinfo=UTC),
        assets=[
            ProcessedMarketAsset(
                asset_id="eurusd",
                name="EURUSD",
                symbol="EURUSD=X",
                group=MarketGroup.FX,
                price_decimals=4,
                last=1.17234,
                change_pct=1.2,
            ),
            ProcessedMarketAsset(
                asset_id="btc",
                name="BTC",
                symbol="BTC-USD",
                group=MarketGroup.CRYPTO,
                last=99999.0,
                change_pct=-1.5,
                ath_label="Bitcoin",
                ath_symbol="BTC-USD",
                ath_distance_pct=-12.34,
            ),
            ProcessedMarketAsset(
                asset_id="dax",
                name="DAX",
                symbol="^GDAXI",
                group=MarketGroup.INDICES,
                last=100.0,
                change_pct=0.5,
            ),
            ProcessedMarketAsset(
                asset_id="unavailable",
                name="LongName10",
                symbol="MISSING",
                group=MarketGroup.INDICES,
                last=None,
                change_pct=None,
            ),
        ],
        issues=["Example: no prev close"],
    )

    artifact = render_markets_report(report, _profile())

    assert "*Market Snapshot*" in artifact.content
    assert "EURUSD" in artifact.content
    assert "1.1723" in artifact.content
    table_lines = artifact.content.split("```\n", 1)[1].split("\n```", 1)[0].splitlines()
    assert table_lines[0] == "Asset        Last       Δ%"
    assert "vs Close" not in table_lines[0]
    assert table_lines[2].rstrip().endswith("+1.20% 🟢")
    assert "🟢" not in table_lines[2].rsplit(" ", 1)[0]
    assert table_lines[3].rstrip().endswith("-1.50% 🔴")
    assert "🔴" not in table_lines[3].rsplit(" ", 1)[0]
    assert table_lines[4].rstrip().endswith("+0.50%")
    assert not table_lines[4].rstrip().endswith(("🟢", "🔴"))
    assert table_lines[5].rstrip().endswith("—")
    assert not table_lines[5].rstrip().endswith(("🟢", "🔴"))
    assert all(line == line.rstrip() for line in table_lines)
    assert all(_display_width(line) <= 33 for line in table_lines[2:] if line.strip())
    assert "Move circles" not in artifact.content
    assert "\n\n\n" not in artifact.content
    assert not artifact.content.endswith("\n")
    assert "*Distance to ATH*" in artifact.content
    assert "Bitcoin" in artifact.content
    assert "-12.34%" in artifact.content
    assert "⚠️ Data issues" in artifact.content


def test_market_report_keeps_copper_between_silver_and_btc_within_width_budget() -> None:
    report = MarketReportData(
        run_id="run-1",
        profile="markets",
        generated_at=datetime(2026, 8, 26, 18, 0, tzinfo=UTC),
        assets=[
            ProcessedMarketAsset(
                asset_id="silver",
                name="Silver",
                symbol="SI=F",
                group=MarketGroup.COMMODITIES,
                last=68.08,
                change_pct=-1.7,
            ),
            ProcessedMarketAsset(
                asset_id="copper",
                name="Copper",
                symbol="HG=F",
                group=MarketGroup.COMMODITIES,
                last=5.37,
                change_pct=0.25,
            ),
            ProcessedMarketAsset(
                asset_id="btc",
                name="BTC",
                symbol="BTC-USD",
                group=MarketGroup.CRYPTO,
                last=78771.56,
                change_pct=0.31,
            ),
        ],
    )

    artifact = render_markets_report(report, _profile())
    table_lines = artifact.content.split("```\n", 1)[1].split("\n```", 1)[0].splitlines()
    rows = table_lines[2:]

    assert [row.split()[0] for row in rows] == ["Silver", "Copper", "BTC"]
    assert max(_display_width(row) for row in rows) <= 33


def _display_width(line: str) -> int:
    return len(line.replace("🟢", "  ").replace("🔴", "  "))


def test_market_table_worst_case_row_uses_exact_separators() -> None:
    table = _build_table(
        ["Asset", "Last", "Δ%"],
        [["ABCDEFGHIJ", "12345.67", "-10.25%"]],
        ["🔴"],
    )
    row = table.splitlines()[3]
    assert row == "ABCDEFGHIJ   12345.67   -10.25% 🔴"
    assert _display_width(row) == 34
