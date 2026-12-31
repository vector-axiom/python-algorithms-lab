# Python Algorithms Lab

A personal learning repository for mathematical problem solving and practical
software engineering. Developed with AI assistance; the goal is to understand,
test and independently explain each algorithm.

## 01 - Exact project planner

Given a list of tasks, estimates in minutes, and integer priority values,
select the combination that maximizes total priority without exceeding a
time budget. Useful for comparing candidate tasks in a study or project session.
This is a local learning prototype, not a paid assignment.

### Run locally

Requires Python 3.10+; no third-party packages.

    python optimizer.py example_tasks.csv --budget 180

Run the tests:

    python -m unittest -v

### How it works

The problem is the 0/1 knapsack problem. Each task can be selected once.
For each exact amount of elapsed time, the dynamic programming table stores
the best feasible plan for that time. The descending loop ensures a task
cannot be reused during the same iteration. The highest-value plan wins;
ties prefer the plan taking less time.

The algorithm performs O(n * B) state transitions for n tasks and a budget B
in whole minutes. This teaching implementation copies selected task tuples,
so the worst-case time is O(n^2 * B) and space is O(n * B).
A predecessor representation is a useful next optimization.

### Verification

The unit tests cover edge cases, duplicate tasks, ties and a counterexample
to greedy selection. An independent exhaustive-search reference validates
150 seeded small random instances against the dynamic programming result.

### Learning challenge

1. Explain why iterating through time in ascending order would allow duplicates.
2. Add a task to example_tasks.csv and predict the result before running it.
3. Implement a greedy baseline, compare it with the exact optimizer, and measure
   runtime on reproducible datasets.
4. Replace tuple copying with predecessor reconstruction and verify the tests.
