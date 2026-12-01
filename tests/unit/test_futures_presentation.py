from datetime import UTC, datetime
from pathlib import Path

from daily_dash.config import FuturesProfile
from daily_dash.config.loader import load_futures_profile
from daily_dash.contracts.futures import FuturesQuote, FuturesReportData
from daily_dash.presentation.futures import _build_table, render_futures_report


def test_futures_presentation_matches_legacy_snapshot_shape() -> None:
    profile = FuturesProfile.model_validate(
        {
            "profile_id": "futures",
            "pipeline": "futures",
            "source_set": "futures",
            "presentation": {},
        }
    )
    report = FuturesReportData(
        run_id="run-1",
        profile="futures",
        generated_at=datetime(2026, 8, 28, 21, 15, tzinfo=UTC),
        quotes=[
            FuturesQuote(
                asset_id="sp500",
                name="S&P",
                instrument="ES",
                last=6500.25,
                previous_value=6467.91,
                change_pct=0.5,
                change_basis="previous_close",
                source="TradingView",
                source_ref="CME_MINI:ES1!",
                data_type="tradingview_1h",
                status="ok",
            ),
            FuturesQuote(
                asset_id="brent",
                name="Brent",
                instrument="Brent",
                source="TradingView",
                source_ref="NYMEX:BZ1!",
                status="unavailable",
            ),
            FuturesQuote(
                asset_id="nasdaq",
                name="Nasdaq",
                instrument="NQ",
                last=27043.5,
                change_pct=1.04,
                change_basis="previous_close",
                source="TradingView",
                source_ref="CME_MINI:NQ1!",
                data_type="tradingview_1h",
                status="ok",
            ),
            FuturesQuote(
                asset_id="nikkei",
                name="Nikkei",
                instrument="NKD",
                last=60010.0,
                change_pct=-1.5,
                change_basis="previous_close",
                source="TradingView",
                source_ref="OSE:NK2251!",
                data_type="tradingview_1h",
                status="ok",
            ),
        ],
        issues=["Brent (NYMEX:BZ1!): no last price"],
    )
    artifact = render_futures_report(report, profile)
    assert "*Futures Snapshot*  _(2026-08-28 23:15 Berlin)_" in artifact.content
    assert "S&P" in artifact.content
    assert "6500.25" in artifact.content
    assert "+0.50%" in artifact.content
    table_lines = artifact.content.split("```\n", 1)[1].split("\n```", 1)[0].splitlines()
    assert table_lines[0] == "Asset        Last       Δ%"
    assert table_lines[2].rstrip().endswith("+0.50%")
    assert not table_lines[2].rstrip().endswith(("🟢", "🔴"))
    assert table_lines[3].rstrip().endswith("—")
    assert not table_lines[3].rstrip().endswith(("🟢", "🔴"))
    assert table_lines[4].rstrip().endswith("+1.04% 🟢")
    assert "🟢" not in table_lines[4].rsplit(" ", 1)[0]
    assert table_lines[5].rstrip().endswith("-1.50% 🔴")
    assert "🔴" not in table_lines[5].rsplit(" ", 1)[0]
    assert all(line == line.rstrip() for line in table_lines)
    assert all(_display_width(line) <= 33 for line in table_lines[2:] if line.strip())
    assert "Brent" in artifact.content
    assert "—" in artifact.content
    assert "_TradingView 1h bars. Δ% vs prior daily close._" in artifact.content
    assert "Move circles" not in artifact.content
    assert "\n\n\n" not in artifact.content
    assert not artifact.content.endswith("\n")
    assert "_⚠️ Data issues:_" in artifact.content
    assert "Brent (NYMEX:BZ1!): no last price" in artifact.content
    assert artifact.metadata["source"] == "TradingView via tvDatafeed"


def _display_width(line: str) -> int:
    return len(line.replace("🟢", "  ").replace("🔴", "  "))


def test_futures_table_worst_case_row_uses_exact_separators() -> None:
    table = _build_table(
        ["Asset", "Last", "Δ%"],
        [["ABCDEFGHIJ", "12345.67", "-10.25%"]],
        ["🔴"],
    )
    row = table.splitlines()[3]
    assert row == "ABCDEFGHIJ   12345.67   -10.25% 🔴"
    assert _display_width(row) == 34


def test_futures_presentation_threshold_is_loaded_from_profile() -> None:
    root = Path(__file__).resolve().parents[2]
    profile = load_futures_profile(root / "config/profiles/futures.yaml")
    assert profile.presentation.change_highlight_threshold_pct == 1.0
