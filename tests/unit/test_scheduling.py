from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from daily_dash.config.loader import load_schedule_registry
from daily_dash.scheduling import (
    resolve_schedule_window,
    scheduled_slots_before_or_at,
    windmill_schedule_specs,
)

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = load_schedule_registry(ROOT / "config" / "schedules.yaml")
BERLIN = ZoneInfo("Europe/Berlin")


def test_top_news_window_uses_previous_slot_plus_one_hour_grace() -> None:
    window = resolve_schedule_window(
        REGISTRY,
        "news-top",
        datetime(2026, 8, 28, 12, 3, tzinfo=BERLIN),
    )

    assert window.source == "schedule"
    assert window.scheduled_for == datetime(2026, 8, 28, 10, 0, tzinfo=UTC)
    assert window.previous_scheduled_for == datetime(2026, 8, 28, 4, 0, tzinfo=UTC)
    assert window.window_start == datetime(2026, 8, 28, 3, 0, tzinfo=UTC)
    assert window.window_end == datetime(2026, 8, 28, 10, 0, tzinfo=UTC)
    assert window.grace_minutes == 60


def test_explicit_window_override_is_reproducible() -> None:
    start = datetime(2026, 8, 28, 4, 0, tzinfo=UTC)
    end = datetime(2026, 8, 28, 8, 0, tzinfo=UTC)
    window = resolve_schedule_window(
        REGISTRY,
        "news-top",
        datetime(2026, 8, 28, 9, 0, tzinfo=UTC),
        explicit_start=start,
        explicit_end=end,
    )

    assert window.source == "explicit"
    assert window.window_start == start
    assert window.window_end == end
    assert window.scheduled_for is None
    assert window.grace_minutes == 0


def test_weekday_market_schedule_skips_weekend() -> None:
    schedule = REGISTRY.schedules["markets"]
    assert schedule.slots_local == [
        "08:05",
        "09:30",
        "11:20",
        "14:30",
        "15:40",
        "17:30",
        "19:00",
        "22:00",
    ]
    current, previous = scheduled_slots_before_or_at(
        schedule,
        datetime(2026, 8, 31, 8, 6, tzinfo=BERLIN),
    )

    assert current == datetime(2026, 8, 31, 8, 5, tzinfo=BERLIN)
    assert previous == datetime(2026, 8, 28, 22, 0, tzinfo=BERLIN)


def test_weekend_market_schedule_contains_only_weekend_slots() -> None:
    schedule = REGISTRY.schedules["markets-weekend"]
    assert schedule.days == ["SAT", "SUN"]
    assert schedule.slots_local == ["08:30", "11:30", "14:30", "17:30", "20:30"]
    current, previous = scheduled_slots_before_or_at(
        schedule,
        datetime(2026, 8, 30, 20, 31, tzinfo=BERLIN),
    )

    assert current == datetime(2026, 8, 30, 20, 30, tzinfo=BERLIN)
    assert previous == datetime(2026, 8, 30, 17, 30, tzinfo=BERLIN)


def test_windmill_specs_come_from_registry() -> None:
    specs = windmill_schedule_specs(REGISTRY)

    assert specs["news_top_0600"]["schedule"] == "0 0 6 * * *"
    assert specs["markets_0805"]["schedule"] == "0 5 8 * * MON,TUE,WED,THU,FRI"
    assert specs["markets_0805"]["script_path"] == "f/daily_dash/markets"
    weekend_specs = {
        "markets_weekend_0830": "0 30 8 * * SAT,SUN",
        "markets_weekend_1130": "0 30 11 * * SAT,SUN",
        "markets_weekend_1430": "0 30 14 * * SAT,SUN",
        "markets_weekend_1730": "0 30 17 * * SAT,SUN",
        "markets_weekend_2030": "0 30 20 * * SAT,SUN",
    }
    assert {name: specs[name]["schedule"] for name in weekend_specs} == weekend_specs
    assert all(
        specs[name]["script_path"] == "f/daily_dash/markets_weekend" for name in weekend_specs
    )
    assert specs["yields_1003"]["schedule"] == "0 3 10 * * MON,TUE,WED,THU,FRI"
    assert specs["yields_1803"]["script_path"] == "f/daily_dash/yields"
