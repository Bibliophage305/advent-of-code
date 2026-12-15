# Advent of Code 2026

Solutions and tools for [Advent of Code 2026](https://adventofcode.com/2026), including a CLI, helper class, and automated testing.

## Usage

To use automated data retrieval and solution submission, populate `.env` with your session cookie from Advent of Code (see `_env.example`).

Commands default to the latest unlocked day:
```bash
uv run aoc create [day]
uv run aoc run [day]
uv run aoc run --all
```

```
Part 1: 1234
Part 2: 5678
```

## Solvers

Each day is a `Solver(advent.Advent)` implementing `part_1(data)` and `part_2(data)`, with an optional `process_data(lines)` to parse input. Example data and solutions are fetched on first run and cached next to the solver.

Override on the class when a day needs it:
```python
parts = 1  # single-part day
tests = {  # part -> [(example data file, expected solution file), ...]
	1: [("test_data_1", "test_solution_1"), ("test_data_2", "test_solution_1b")],
	2: [("test_data_2", "test_solution_2")],
}
```
