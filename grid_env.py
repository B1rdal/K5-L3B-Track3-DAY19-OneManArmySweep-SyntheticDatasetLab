"""Seeded grid navigation environment and deterministic path verifier."""
from collections import deque
from dataclasses import dataclass
import random

MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


@dataclass(frozen=True)
class Task:
    seed: int
    grid: tuple[str, ...]
    max_steps: int

    def locate(self, symbol):
        return next((r, c) for r, row in enumerate(self.grid)
                    for c, value in enumerate(row) if value == symbol)

    def neighbors(self, position):
        for action, (dr, dc) in MOVES.items():
            r, c = position[0] + dr, position[1] + dc
            if 0 <= r < len(self.grid) and 0 <= c < len(self.grid[0]) and self.grid[r][c] != "#":
                yield action, (r, c)


def shortest_distance(task):
    start, goal = task.locate("S"), task.locate("G")
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        position, distance = queue.popleft()
        if position == goal:
            return distance
        for _, neighbor in task.neighbors(position):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, distance + 1))
    return None


def make_task(seed, difficulty="standard"):
    rng = random.Random(seed)
    if difficulty == "standard":
        size, density, min_distance, max_distance, extra_steps = 7, .25, 6, 16, 2
    elif difficulty == "medium":
        size, density, min_distance, max_distance, extra_steps = 10, .30, 14, 25, 2
    elif difficulty == "hard":
        size, density, min_distance, max_distance, extra_steps = 15, .35, 26, 50, 0
    else:
        raise ValueError(f"Unknown difficulty: {difficulty}")
    while True:
        grid = [["#" if rng.random() < density else "." for _ in range(size)] for _ in range(size)]
        start, goal = rng.sample(range(size * size), 2)
        grid[start // size][start % size] = "S"
        grid[goal // size][goal % size] = "G"
        rows = tuple("".join(row) for row in grid)
        task = Task(seed, rows, 0)
        distance = shortest_distance(task)
        if distance is not None and min_distance <= distance <= max_distance:
            return Task(seed, rows, distance + extra_steps)


class Environment:
    def __init__(self, task):
        self.task = task
        self.reset()

    def reset(self):
        self.position = self.task.locate("S")
        self.steps = 0
        return self.position

    def step(self, action):
        if action not in MOVES:
            raise ValueError("invalid_action")
        dr, dc = MOVES[action]
        r, c = self.position[0] + dr, self.position[1] + dc
        if not (0 <= r < len(self.task.grid) and 0 <= c < len(self.task.grid[0])):
            raise ValueError("out_of_bounds")
        if self.task.grid[r][c] == "#":
            raise ValueError("obstacle_collision")
        self.position = (r, c)
        self.steps += 1
        return self.position


def verify(task, answer):
    """Replay the entire candidate from the original start; never trust claimed state."""
    if not isinstance(answer, str) or any(action not in MOVES for action in answer):
        return False, "invalid_action"
    if len(answer) > task.max_steps:
        return False, "step_limit_exceeded"
    env = Environment(task)
    for action in answer:
        try:
            env.step(action)
        except ValueError as error:
            return False, str(error)
    if env.position != task.locate("G"):
        return False, "goal_not_reached"
    return True, "goal_reached"
