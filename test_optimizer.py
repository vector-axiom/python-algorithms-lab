"""Unit tests and independent exhaustive-search oracle."""
import itertools
import random
import unittest

from optimizer import Task, optimize


class OptimizerTests(unittest.TestCase):
    def test_greedy_can_fail(self):
        tasks = [Task("quick", 2, 5), Task("medium", 3, 7),
                 Task("large", 4, 9)]
        plan = optimize(tasks, 7)
        self.assertEqual((plan.value, plan.minutes), (16, 7))

    def test_task_cannot_be_chosen_twice(self):
        self.assertEqual(optimize([Task("one", 2, 5)], 6).value, 5)

    def test_tie_prefers_shorter_plan(self):
        tasks = [Task("long", 6, 10), Task("short", 4, 10)]
        self.assertEqual(optimize(tasks, 6).minutes, 4)

    def test_no_tasks_fit(self):
        self.assertEqual(optimize([Task("big", 10, 5)], 9).tasks, ())

    def test_empty_and_zero_budget(self):
        self.assertEqual(optimize([], 0).value, 0)
        self.assertEqual(optimize([Task("one", 1, 1)], 0).value, 0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            Task("bad", 0, 1)
        with self.assertRaises(ValueError):
            Task("bad", 1, -1)
        with self.assertRaises(ValueError):
            optimize([], -1)
        with self.assertRaises(ValueError):
            optimize([Task("same", 1, 1), Task("same", 2, 3)], 3)

    def test_against_exhaustive_search(self):
        rng = random.Random(42)
        for _ in range(150):
            tasks = [Task(str(i), rng.randint(1, 12), rng.randint(0, 20))
                     for i in range(rng.randint(0, 9))]
            budget = rng.randint(0, 35)
            possible = []
            for size in range(len(tasks) + 1):
                for subset in itertools.combinations(tasks, size):
                    time = sum(task.minutes for task in subset)
                    if time <= budget:
                        possible.append((sum(task.value for task in subset), -time))
            plan = optimize(tasks, budget)
            self.assertEqual((plan.value, -plan.minutes), max(possible))
            self.assertEqual(plan.minutes, sum(t.minutes for t in plan.tasks))
            self.assertEqual(plan.value, sum(t.value for t in plan.tasks))
            self.assertEqual(len(plan.tasks), len(set(plan.tasks)))


if __name__ == "__main__":
    unittest.main()
