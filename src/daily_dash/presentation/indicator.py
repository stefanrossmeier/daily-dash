from __future__ import annotations


def format_move_value(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:+.2f}%"


def format_move_indicator(value: float | None, threshold: float) -> str:
    if value is None:
        return ""
    if value >= threshold:
        return "🟢"
    if value <= -threshold:
        return "🔴"
    return ""
