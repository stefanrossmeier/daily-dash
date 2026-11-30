from __future__ import annotations

from zoneinfo import ZoneInfo

from daily_dash.config import MarketsProfile
from daily_dash.contracts import ArtifactFormat, ReportArtifact
from daily_dash.contracts.market import MarketReportData, ProcessedMarketAsset
from daily_dash.presentation.indicator import format_move_indicator, format_move_value


def _format_number(value: float | None, decimals: int = 2, suffix: str = "") -> str:
    if value is None:
        return "—"
    return f"{value:.{decimals}f}{suffix}"


def _build_table(
    headers: list[str],
    rows: list[list[str]],
    indicators: list[str] | None = None,
) -> str:
    widths = [10, 8, 6] if indicators is not None else [len(header) for header in headers]
    widths = [max(width, len(header)) for width, header in zip(widths, headers, strict=True)]
    for row in rows:
        for index, column in enumerate(row):
            widths[index] = max(widths[index], len(column))

    head = "   ".join(headers[index].ljust(widths[index]) for index in range(len(headers))).rstrip()
    separator = "   ".join("-" * widths[index] for index in range(len(headers)))

    output = ["```\n" + head, separator]
    row_indicators = (
        zip(rows, indicators, strict=True)
        if indicators is not None
        else ((row, "") for row in rows)
    )
    for row, indicator in row_indicators:
        aligned: list[str] = []
        for index, column in enumerate(row):
            if index == 1:
                aligned.append(column.rjust(widths[index]))
            else:
                aligned.append(column.ljust(widths[index]))
        line = "   ".join(aligned)
        if indicator:
            line += f" {indicator}"
        output.append(line.rstrip())
    output.append("```")
    return "\n".join(output)


def _ath_rows(assets: list[ProcessedMarketAsset]) -> list[list[str]]:
    rows: list[list[str]] = []
    for asset in assets:
        if asset.ath_symbol is None:
            continue
        rows.append(
            [
                asset.ath_label or asset.name,
                _format_number(asset.ath_distance_pct, 2, "%"),
            ]
        )
    return rows


def render_markets_report(report: MarketReportData, profile: MarketsProfile) -> ReportArtifact:
    presentation = profile.presentation
    # generated_at is stored in UTC; display the profile's local time so the
    # header matches when the report actually arrives (e.g. 22:00 CET, not 21:00).
    local_time = report.generated_at.astimezone(ZoneInfo(presentation.timezone))
    timestamp = local_time.strftime("%Y-%m-%d %H:%M")

    lines = [f"*{presentation.title}*  _({timestamp})_", ""]

    market_rows = [
        [
            asset.name,
            _format_number(asset.last, asset.price_decimals),
            format_move_value(asset.change_pct),
        ]
        for asset in report.assets
    ]
    indicators = [
        format_move_indicator(asset.change_pct, presentation.change_highlight_threshold_pct)
        for asset in report.assets
    ]
    lines.append(_build_table(["Asset", "Last", "Δ%"], market_rows, indicators))
    lines.extend(
        [
            "",
            (
                f"_Move circles: green = up {presentation.change_highlight_threshold_pct}% "
                f"or more, red = down {presentation.change_highlight_threshold_pct}% or more._"
            ),
        ]
    )

    ath_rows = _ath_rows(report.assets)
    if ath_rows:
        lines.extend(["", "*Distance to ATH*", _build_table(["Asset", "Dist"], ath_rows)])

    if report.issues and presentation.data_issue_limit > 0:
        displayed = report.issues[: presentation.data_issue_limit]
        lines.extend(["", "_⚠️ Data issues:_", "```", *displayed])
        remaining = len(report.issues) - len(displayed)
        if remaining > 0:
            lines.append(f"... +{remaining} more")
        lines.append("```")

    return ReportArtifact(
        run_id=report.run_id,
        profile=report.profile,
        format=ArtifactFormat.MARKDOWN,
        content="\n".join(lines),
        created_at=report.generated_at,
        metadata={"asset_count": len(report.assets), "issue_count": len(report.issues)},
    )
