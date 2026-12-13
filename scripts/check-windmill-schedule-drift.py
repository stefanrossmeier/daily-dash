from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from daily_dash.config.loader import load_schedule_registry
from daily_dash.scheduling import windmill_schedule_specs

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "f/daily_dash/"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare configured and live Windmill schedules")
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "schedules.yaml")
    args = parser.parse_args()

    registry = load_schedule_registry(args.config)
    expected = {PREFIX + name for name in windmill_schedule_specs(registry)}
    schedules = json.load(sys.stdin)
    if not isinstance(schedules, list):
        raise ValueError("Windmill schedule list must be a JSON array")

    live: dict[str, bool] = {}
    for schedule in schedules:
        if (
            not isinstance(schedule, dict)
            or not isinstance(schedule.get("path"), str)
            or not isinstance(schedule.get("enabled"), bool)
        ):
            raise ValueError("each Windmill schedule must have a path and boolean enabled status")
        path = schedule["path"]
        if path in live:
            raise ValueError(f"duplicate Windmill schedule path: {path}")
        live[path] = schedule["enabled"]

    actual = {path for path in live if path.startswith(PREFIX)}
    missing = expected - actual
    extra = actual - expected
    disabled = {path for path in expected & actual if not live[path]}
    print(
        f"schedule drift: {len(expected)} expected, {len(actual)} live, "
        f"{len(missing)} missing, {len(extra)} extra, {len(disabled)} disabled"
    )
    for label, paths in (("MISSING", missing), ("EXTRA", extra), ("DISABLED", disabled)):
        if paths:
            print(f"{label}:")
            for path in sorted(paths):
                print(f"  {path}")
    if missing or extra or disabled:
        print("Run ./scripts/sync-windmill-workspace.sh to synchronize schedules.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
