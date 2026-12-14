import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HELPER = runpy.run_path(str(ROOT / "scripts/check-worker-pid-budget.py"))
pid_budget_ok = HELPER["pid_budget_ok"]
read_pid_budget = HELPER["read_pid_budget"]


@pytest.mark.parametrize(
    ("current", "maximum", "zombies", "expected"),
    [
        (799, 1000, 0, True),
        (800, 1000, 50, True),
        (801, 1000, 0, False),
        (1, 1000, 51, False),
    ],
)
def test_pid_budget_thresholds(current: int, maximum: int, zombies: int, expected: bool) -> None:
    assert pid_budget_ok(current, maximum, zombies) is expected


@pytest.mark.parametrize(("current", "maximum", "zombies"), [(-1, 100, 0), (0, 0, 0), (0, 1, -1)])
def test_pid_budget_rejects_invalid_counts(current: int, maximum: int, zombies: int) -> None:
    with pytest.raises(ValueError):
        pid_budget_ok(current, maximum, zombies)


def test_read_pid_budget_counts_zombies(tmp_path: Path) -> None:
    cgroup = tmp_path / "cgroup"
    proc = tmp_path / "proc"
    cgroup.mkdir()
    proc.mkdir()
    (cgroup / "pids.current").write_text("61\n")
    (cgroup / "pids.max").write_text("256\n")
    for pid, stat in [("1", "1 (worker) S 0"), ("2", "2 (git) Z 1"), ("3", "3 (a ) name) Z 1")]:
        (proc / pid).mkdir()
        (proc / pid / "stat").write_text(stat)
    (proc / "self").mkdir()

    assert read_pid_budget(cgroup, proc) == (61, 256, 2)
