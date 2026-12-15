# Advent of Code 2026

Solutions and tools for [Advent of Code 2026](https://adventofcode.com/2026), including a CLI, helper class, automated testing, and input caching.

## Configuration

On first use, the CLI will prompt for the Advent of Code year and, when required, your session cookie.

Configuration is saved automatically to `.env` in the project directory, so there is no need to create or populate the file manually.

Your session cookie can be found in your browser's cookies for [adventofcode.com](https://adventofcode.com/). Keep it private and do not commit your `.env` file to version control.

A session cookie is required for retrieving puzzle data from Advent of Code and submitting solutions. You can use `--no-submit` to run solutions without authentication when your input and example data are already cached.

## CLI Usage

Run commands with `uv run aoc`.

### Create a solver

```bash
uv run aoc create
uv run aoc create 1
```

Creates a solver for the specified day. If no day is supplied, the CLI defaults to the latest unlocked day.

### Run a solver

```bash
uv run aoc run
uv run aoc run 1
```

Runs the solver for the specified day. If no day is supplied, the CLI defaults to the latest unlocked day.

Solutions are submitted to Advent of Code automatically when possible.

### Run all solvers

```bash
uv run aoc run --all
```

Runs solvers for all available days up to the latest unlocked day.

### Skip solution submission

```bash
uv run aoc run --no-submit
uv run aoc run 1 --no-submit
uv run aoc run --all --no-submit
```

Runs solvers without submitting answers to Advent of Code. This is useful when working offline or when you simply want to test your solutions.

### CLI options

| Command | Argument / flag | Description |
|---|---|---|
| `create` | `[day]` | Create a solver for a specific day, defaulting to the latest unlocked day. |
| `run` | `[day]` | Run a solver for a specific day, defaulting to the latest unlocked day. |
| `run` | `--all` | Run all available solvers up to the latest unlocked day. |
| `run` | `--no-submit` | Do not submit solutions to Advent of Code. |

## Solvers

Each day lives in its own numbered directory and contains a `solver.py` defining a `Solver` class that inherits from `advent.Advent`.

Implement `part_1(data)` and `part_2(data)`, with an optional `process_data(lines)` method to parse the input before it is passed to either part.

```python
from advent_of_code import advent


class Solver(advent.Advent):
	def part_1(self, data): ...

	def part_2(self, data): ...
```

Example data and solutions are fetched on first run and cached alongside the solver. Puzzle input is cached in the same directory.

### Customising tests

Override class attributes when a day needs custom test data, multiple examples, or only one part:

```python
parts = 1  # Single-part day

tests = {
	# part -> [(example data file, expected solution file), ...]
	1: [
		("test_data_1", "test_solution_1"),
		("test_data_2", "test_solution_1b"),
	],
	2: [
		("test_data_2", "test_solution_2"),
	],
}
```

Test files are stored alongside the day's solver. The framework runs the configured tests before displaying and, unless disabled, submitting the solutions.
