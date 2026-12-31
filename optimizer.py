"""Exact, dependency-free task selection under a time budget."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Task:
    name: str
    minutes: int
    value: int

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Task name must not be empty")
        if type(self.minutes) is not int or self.minutes <= 0:
            raise ValueError("Minutes must be a positive integer")
        if type(self.value) is not int or self.value < 0:
            raise ValueError("Value must be a non-negative integer")


@dataclass(frozen=True)
class Plan:
    tasks: tuple[Task, ...] = ()
    minutes: int = 0
    value: int = 0


def optimize(tasks: list[Task], budget: int) -> Plan:
    """Maximize total value; among equal scores, minimize time used."""
    if type(budget) is not int or budget < 0:
        raise ValueError("Budget must be a non-negative integer")
    names = [task.name for task in tasks]
    if len(set(names)) != len(names):
        raise ValueError("Task names must be unique")

    # dp[t] holds the strongest feasible plan using exactly t minutes.
    dp: list[Plan | None] = [None] * (budget + 1)
    dp[0] = Plan()

    for task in sorted(tasks, key=lambda item: item.name):
        # Descending order is crucial: a task may be selected only once.
        for elapsed in range(budget, task.minutes - 1, -1):
            previous = dp[elapsed - task.minutes]
            if previous is None:
                continue
            score = previous.value + task.value
            current = dp[elapsed]
            if current is None or score > current.value:
                dp[elapsed] = Plan(
                    previous.tasks + (task,), elapsed, score
                )

    return max(
        (plan for plan in dp if plan is not None),
        key=lambda plan: (plan.value, -plan.minutes),
    )


def load_tasks(path: Path) -> list[Task]:
    """Read a CSV with the exact fields name, minutes and value."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["name", "minutes", "value"]:
            raise ValueError("CSV header must be: name,minutes,value")
        tasks = []
        for row in reader:
            try:
                if None in row or any(v is None for v in row.values()):
                    raise ValueError("wrong number of columns")
                tasks.append(Task(
                    row["name"].strip(), int(row["minutes"]), int(row["value"])
                ))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
    return tasks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--budget", type=int, required=True, help="Available minutes")
    args = parser.parse_args()
    try:
        plan = optimize(load_tasks(args.csv_file), args.budget)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    print(f"Optimal value: {plan.value}")
    print(f"Time used: {plan.minutes}/{args.budget} minutes")
    print(f"Time remaining: {args.budget - plan.minutes} minutes")
    for task in plan.tasks:
        print(f"  {task.name}: {task.minutes} min, value {task.value}")


if __name__ == "__main__":
    main()
