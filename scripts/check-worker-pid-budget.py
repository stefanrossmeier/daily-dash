#!/usr/bin/env python3
"""Check PID usage and zombie processes inside the Windmill worker."""

import sys
from pathlib import Path


def pid_budget_ok(current: int, maximum: int, zombies: int) -> bool:
    if current < 0 or maximum <= 0 or zombies < 0:
        raise ValueError("invalid PID budget counts")
    return current * 5 <= maximum * 4 and zombies <= 50


def read_pid_budget(cgroup: Path, proc: Path) -> tuple[int, int, int]:
    current = int((cgroup / "pids.current").read_text().strip())
    maximum = int((cgroup / "pids.max").read_text().strip())
    zombies = 0
    for process in proc.iterdir():
        if not process.name.isdecimal():
            continue
        try:
            stat = (process / "stat").read_text()
        except FileNotFoundError:
            continue
        _, separator, fields = stat.rpartition(")")
        if not separator or not fields.split():
            raise ValueError(f"invalid process stat: {process}")
        zombies += fields.split()[0] == "Z"
    return current, maximum, zombies


def main() -> int:
    try:
        current, maximum, zombies = read_pid_budget(Path("/sys/fs/cgroup"), Path("/proc"))
        within_budget = pid_budget_ok(current, maximum, zombies)
    except (OSError, ValueError) as exc:
        print(f"unable to measure PID budget: {exc}", file=sys.stderr)
        return 1
    print(f"{current}/{maximum} PIDs ({current / maximum:.1%}), {zombies} zombies")
    return 0 if within_budget else 1


if __name__ == "__main__":
    sys.exit(main())
