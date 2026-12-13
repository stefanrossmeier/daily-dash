import json
import subprocess
import sys
from pathlib import Path

import yaml

from daily_dash.config.loader import load_schedule_registry
from daily_dash.scheduling import render_windmill_schedule_files

ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "scripts" / "check-windmill-schedule-drift.py"
PREFIX = "f/daily_dash/"


def check(config: Path, schedules: list[dict[str, object]]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HELPER), "--config", str(config)],
        input=json.dumps(schedules),
        capture_output=True,
        text=True,
        check=False,
    )


def test_drift_reports_missing_extra_and_disabled(tmp_path: Path) -> None:
    config = tmp_path / "schedules.yaml"
    config.write_text(
        yaml.safe_dump(
            {
                "schedules": {
                    "test-report": {
                        "schedule_id": "test-report",
                        "flow_path": "f/daily_dash/test_report",
                        "days": ["MON"],
                        "slots_local": ["08:30", "11:30", "14:30"],
                    },
                    "inactive": {
                        "schedule_id": "inactive",
                        "enabled": False,
                        "flow_path": "f/daily_dash/inactive",
                        "days": ["MON"],
                        "slots_local": ["09:00"],
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    result = check(
        config,
        [
            {"path": PREFIX + "test_report_1130", "enabled": False},
            {"path": PREFIX + "test_report_1430", "enabled": True},
            {"path": PREFIX + "old_0900", "enabled": True},
            {"path": "f/other/ignored", "enabled": False},
        ],
    )
    assert result.returncode == 1
    assert "3 expected, 3 live, 1 missing, 1 extra, 1 disabled" in result.stdout
    assert "MISSING:\n  f/daily_dash/test_report_0830" in result.stdout
    assert "EXTRA:\n  f/daily_dash/old_0900" in result.stdout
    assert "DISABLED:\n  f/daily_dash/test_report_1130" in result.stdout
    assert "./scripts/sync-windmill-workspace.sh" in result.stdout


def test_real_config_matches_rendered_schedule_paths(tmp_path: Path) -> None:
    config = ROOT / "config" / "schedules.yaml"
    rendered = render_windmill_schedule_files(load_schedule_registry(config), tmp_path)
    schedules = [
        {"path": PREFIX + path.name.removesuffix(".schedule.yaml"), "enabled": True}
        for path in rendered
    ]
    result = check(config, schedules)
    assert result.returncode == 0, result.stderr + result.stdout
    assert f"{len(rendered)} expected, {len(rendered)} live, 0 missing, 0 extra, 0 disabled" in (
        result.stdout
    )


def test_invalid_workspace_data_fails(tmp_path: Path) -> None:
    result = check(ROOT / "config" / "schedules.yaml", [{"path": PREFIX + "bad"}])
    assert result.returncode != 0
    assert "boolean enabled status" in result.stderr
