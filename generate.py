"""Generate reproducible candidate paths using a stochastic navigation policy."""
import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
import random

from grid_env import make_task, verify


def sample_path(task, seed):
    """A small probabilistic decision model with Manhattan-distance features."""
    rng = random.Random(seed)
    position = task.locate("S")
    goal = task.locate("G")
    visited = Counter({position: 1})
    actions = []
    for _ in range(task.max_steps):
        if position == goal:
            break
        options = list(task.neighbors(position))
        if not options:
            break
        weights = []
        for _, cell in options:
            distance = abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])
            weights.append(4.0 ** (-distance) / (1 + 3 * visited[cell]))
        action, position = rng.choices(options, weights=weights)[0]
        visited[position] += 1
        actions.append(action)
    return "".join(actions)


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--difficulty", choices=("standard", "medium", "hard"), default="standard")
    parser.add_argument("--tasks", type=int, default=30)
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--output", type=Path, default=Path("dataset"))
    parser.add_argument("--candidates", type=Path, help="Optional JSONL model responses with seed, trial, answer")
    args = parser.parse_args()
    if args.tasks <= 0 or args.trials <= 0:
        parser.error("tasks and trials must be positive")
    rows = []
    if args.candidates:
        candidates = [json.loads(line) for line in args.candidates.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        source = "chatgpt_batch"
    else:
        candidates = [{"seed": seed, "trial": trial, "answer": sample_path(make_task(seed, args.difficulty), seed * 1000 + trial)}
                      for seed in range(args.seed, args.seed + args.tasks) for trial in range(args.trials)]
        source = "stochastic_heuristic_policy"
    for candidate in candidates:
        task = make_task(candidate["seed"], args.difficulty)
        passed, reason = verify(task, candidate["answer"])
        rows.append({**asdict(task), "trial": candidate["trial"], "answer": candidate["answer"],
                     "difficulty": args.difficulty, "source": source, "passed": passed, "reason": reason})
    accepted = [row for row in rows if row["passed"]]
    rejected = [row for row in rows if not row["passed"]]
    grouped = {}
    for row in rows:
        grouped.setdefault(row["seed"], set()).add(row["passed"])
    summary = {"source": source, "difficulty": args.difficulty, "generated": len(rows), "accepted": len(accepted), "rejected": len(rejected),
               "pass_rate": len(accepted) / len(rows) if rows else 0,
               "unique_tasks": len(grouped), "mixed_result_tasks": sum(len(values) == 2 for values in grouped.values()),
               "unique_accepted_task_paths": len({(row["seed"], row["answer"]) for row in accepted}),
               "rejection_reasons": dict(Counter(row["reason"] for row in rejected))}
    args.output.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.output / "accepted.jsonl", accepted)
    write_jsonl(args.output / "rejected.jsonl", rejected)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
