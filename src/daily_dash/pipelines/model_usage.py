from __future__ import annotations

from collections.abc import Sequence

from daily_dash.contracts.news import NewsModelSummary, NewsModelUsage, NewsRankingTrace
from daily_dash.contracts.x_watchlist import XWatchlistModelTrace


def summarize_model_usage(
    traces: Sequence[NewsRankingTrace | XWatchlistModelTrace],
) -> NewsModelSummary:
    if not traces:
        raise ValueError("at least one model trace is required")

    return NewsModelSummary(
        usage=NewsModelUsage(
            input_tokens=(
                sum(
                    trace.usage.input_tokens
                    for trace in traces
                    if trace.usage.input_tokens is not None
                )
                if all(trace.usage.input_tokens is not None for trace in traces)
                else None
            ),
            output_tokens=(
                sum(
                    trace.usage.output_tokens
                    for trace in traces
                    if trace.usage.output_tokens is not None
                )
                if all(trace.usage.output_tokens is not None for trace in traces)
                else None
            ),
            total_tokens=(
                sum(
                    trace.usage.total_tokens
                    for trace in traces
                    if trace.usage.total_tokens is not None
                )
                if all(trace.usage.total_tokens is not None for trace in traces)
                else None
            ),
            cost_usd=(
                sum(trace.usage.cost_usd for trace in traces if trace.usage.cost_usd is not None)
                if all(trace.usage.cost_usd is not None for trace in traces)
                else None
            ),
        ),
        latency_ms=sum(trace.latency_ms for trace in traces),
        calls=len(traces),
        attempts=sum(trace.attempts for trace in traces),
        retries=sum(max(trace.attempts - 1, 0) for trace in traces),
        usage_complete=all(trace.usage_complete for trace in traces),
    )
