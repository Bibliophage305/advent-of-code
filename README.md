# Advent of Code solutions

Solutions and tools for [Advent of Code](https://adventofcode.com/), including a CLI, helper class, automated testing, and input caching.

## Project structure

The repository supports multiple Advent of Code years, with each year's solutions and cached data kept separate.

```text
.
├── advent_of_code/
│   ├── advent.py
│   ├── api.py
│   ├── cli.py
│   ├── config.py
│   └── solver_template.py
├── years/
│   ├── 2015/
│   │   ├── 1/
│   │   │   ├── solver.py
│   │   │   ├── input_data
│   │   │   ├── test_data
│   │   │   └── test_solution_1
│   │   └── 2/
│   │       └── solver.py
│   ├── 2025/
│   │   └── ...
│   └── 2026/
│       └── ...
└── .env
```

Each day has its own directory containing its solver and any cached puzzle or test data.

## Configuration

On first use, the CLI will prompt for your Advent of Code session cookie when authentication is required.

The token is saved automatically to `.env` in the project directory, so there is no need to create or populate the file manually.

Your session cookie can be found in your browser's cookies for [adventofcode.com](https://adventofcode.com/). Keep it private and do not commit your `.env` file to version control.

A session cookie is required for retrieving puzzle data and submitting solutions. You can use `--no-submit` to run solutions without authentication when the required input and example data are already cached.

The Advent of Code year is specified through the CLI, rather than being stored in `.env`. If no year is specified, commands default to the current calendar year.

## CLI Usage

Run commands with `uv run aoc`.

### Create a solver

```bash
# Create a solver for the latest unlocked day this year
uv run aoc create

# Create a solver for a specific day this year
uv run aoc create 1

# Create a solver for a specific day in a historical year
uv run aoc create 1 --year 2015
```

Creates a solver using the project template. If no day is supplied, the CLI defaults to the latest unlocked day for the selected year.

### Run a solver

```bash
# Run the latest unlocked day this year
uv run aoc run

# Run a specific day this year
uv run aoc run 1

# Run a specific day in another year
uv run aoc run 1 --year 2015
```

Runs the solver for the specified year and day. If no day is supplied, the CLI defaults to the latest unlocked day for the selected year.

Solutions are submitted to Advent of Code automatically when possible.

### Run all solvers

```bash
# Run every created, unlocked day this year
uv run aoc run --all

# Run every created, unlocked day in a specific year
uv run aoc run --all --year 2015

# Run every created, unlocked day across all years
uv run aoc run --all
```

When `--year` is omitted, `--all` discovers and runs solvers across every year directory.

Only days containing a `solver.py` are run. Missing days are skipped.

### Skip solution submission

```bash
# Run the latest unlocked day without submitting
uv run aoc run --no-submit

# Run a specific day without submitting
uv run aoc run 1 --no-submit

# Run every day in a specific year without submitting
uv run aoc run --all --year 2015 --no-submit

# Run every day across all years without submitting
uv run aoc run --all --no-submit
```

Runs solutions without submitting answers to Advent of Code. This is useful when working offline or when you simply want to test your solutions.

When using `--no-submit`, puzzle input and example data must already be cached locally.

### CLI options

| Command | Argument / flag | Description |
|---|---|---|
| `create` | `[day]` | Create a solver for a specific day, defaulting to the latest unlocked day. |
| `create` | `--year YEAR` | Select the Advent of Code year. Defaults to the current year. |
| `run` | `[day]` | Run a solver for a specific day, defaulting to the latest unlocked day. |
| `run` | `--year YEAR` | Select the Advent of Code year. Defaults to the current year. |
| `run` | `--all` | Run all created solvers in the selected year, or across all years if no year is specified. |
| `run` | `--no-submit` | Do not submit solutions to Advent of Code. |

Historical years are treated as fully unlocked. For the current year, the CLI respects the Advent of Code unlock schedule.

## Solvers

Each day lives in `years/{year}/{day}/` and contains a `solver.py` defining a `Solver` class that inherits from `advent.Advent`.

The solver receives the year, day, and API client through its constructor.

Implement `part_1(data)` and `part_2(data)`, with an optional `process_data(lines)` method to parse the input before it is passed to either part.

```python
from advent_of_code import advent


class Solver(advent.Advent):
	def part_1(self, data): ...

	def part_2(self, data): ...
```

The framework handles the constructor automatically; there is no need to define one unless you have a specific reason to override it.

Example data, expected solutions, and puzzle input are fetched on first run and cached alongside the solver. Caches are isolated by year and day.

### Customising tests

Override class attributes when a day needs custom test data, multiple examples, or only one part:

```python
parts = 1  # Single-part day

tests: ClassVar[dict] = {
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