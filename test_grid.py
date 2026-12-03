"""Verifier boundary and consistency checks."""
import unittest

from grid_env import Environment, Task, make_task, shortest_distance, verify


class VerifierTests(unittest.TestCase):
    task = Task(0, ("S.G", ".#.", "..."), 4)

    def test_valid(self):
        self.assertEqual(verify(self.task, "RR"), (True, "goal_reached"))
        self.assertEqual(verify(self.task, "DRUR"), (False, "obstacle_collision"))

    def test_invalid_claims(self):
        cases = [("PASS", "invalid_action"), ({"passed": True}, "invalid_action"),
                 ("", "goal_not_reached"), ("R", "goal_not_reached"),
                 ("URR", "out_of_bounds"), ("DRUR", "obstacle_collision"),
                 ("RRLRR", "step_limit_exceeded"), ("RRL", "goal_not_reached"),
                 ("RRD", "goal_not_reached")]
        for answer, reason in cases:
            with self.subTest(answer=answer):
                self.assertEqual(verify(self.task, answer), (False, reason))

    def test_reset_and_seed(self):
        env = Environment(self.task)
        env.step("R")
        self.assertEqual(env.reset(), (0, 0))
        self.assertEqual(env.steps, 0)
        for seed in range(19, 49):
            task = make_task(seed)
            self.assertEqual(task, make_task(seed))
            self.assertEqual(shortest_distance(task) + 2, task.max_steps)

    def test_difficulty_levels(self):
        for difficulty, size, minimum, maximum, slack in (
            ("medium", 10, 14, 25, 2), ("hard", 15, 26, 50, 0)
        ):
            for seed in range(101, 107):
                task = make_task(seed, difficulty)
                distance = shortest_distance(task)
                self.assertEqual(task, make_task(seed, difficulty))
                self.assertEqual(len(task.grid), size)
                self.assertTrue(all(len(row) == size for row in task.grid))
                self.assertTrue(minimum <= distance <= maximum)
                self.assertEqual(task.max_steps, distance + slack)


if __name__ == "__main__":
    unittest.main()
