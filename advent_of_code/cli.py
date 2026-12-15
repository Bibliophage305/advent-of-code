import argparse
import importlib.util
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from advent_of_code.api import AOCClient, AOCError
from advent_of_code.config import (
	Config,
	ConfigurationCancelled,
	ConfigurationError,
	configure,
)

PACKAGE_ROOT = Path(__file__).resolve().parent
ROOT = PACKAGE_ROOT.parent
YEARS_ROOT = ROOT / "years"
TEMPLATE = PACKAGE_ROOT / "solver_template.py"

AOC_TIMEZONE = ZoneInfo("America/New_York")


def max_days(year: int) -> int:
	return 25 if year < 2025 else 12


def build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(prog="aoc")
	commands = parser.add_subparsers(dest="command", required=True)

	for name in ("create", "run"):
		command = commands.add_parser(name)
		command.add_argument(
			"day",
			nargs="?",
			type=int,
			metavar="day",
		)
		command.add_argument(
			"--year",
			type=int,
			help="Advent of Code year (defaults to the current year).",
		)

	run_command = commands.choices["run"]
	run_command.add_argument(
		"--all",
		action="store_true",
		help="Run every created day, optionally limited to one year.",
	)
	run_command.add_argument(
		"--no-submit",
		action="store_true",
		help="Run solutions without submitting answers.",
	)

	return parser


class CLI:
	def __init__(self, config: Config):
		self.config = config
		self.api = AOCClient(config)

	@staticmethod
	def current_year() -> int:
		return datetime.now(AOC_TIMEZONE).year

	def resolve_year(self, year: int | None) -> int:
		year = year if year is not None else self.current_year()

		if not 2015 <= year <= self.current_year():
			raise AOCError(f"Year must be between 2015 and {self.current_year()}.")

		return year

	def validate_day(self, year: int, day: int) -> None:
		if not 1 <= day <= max_days(year):
			raise AOCError(f"Day for {year} must be between 1 and {max_days(year)}.")

	def unlock_time(self, year: int, day: int) -> datetime:
		return datetime(year, 12, day, tzinfo=AOC_TIMEZONE)

	def latest_unlocked_day(self, year: int) -> int:
		if year < self.current_year():
			return max_days(year)

		now = datetime.now(UTC)

		unlocked = [
			day for day in range(1, max_days(year) + 1) if now >= self.unlock_time(year, day)
		]

		if not unlocked:
			unlock = self.unlock_time(year, 1).astimezone()
			raise AOCError(f"Day 1 unlocks {unlock:%a %d %b %H:%M}.")

		return unlocked[-1]

	def validate_unlocked(self, year: int, day: int) -> None:
		self.validate_day(year, day)

		if year == self.current_year() and datetime.now(UTC) < self.unlock_time(year, day):
			unlock = self.unlock_time(year, day).astimezone()
			raise AOCError(f"{year} day {day} unlocks {unlock:%a %d %b %H:%M}.")

	@staticmethod
	def solver_path(year: int, day: int) -> Path:
		return YEARS_ROOT / str(year) / str(day) / "solver.py"

	def create(self, year: int, day: int) -> None:
		self.validate_unlocked(year, day)

		solver_path = self.solver_path(year, day)

		if solver_path.exists():
			raise AOCError(f"{solver_path} already exists.")

		solver_path.parent.mkdir(parents=True, exist_ok=True)
		shutil.copy(TEMPLATE, solver_path)

		print(f"Created {solver_path.relative_to(ROOT)}")

	def run(self, year: int, day: int, *, submit: bool = True) -> None:
		self.validate_unlocked(year, day)

		solver_path = self.solver_path(year, day)

		if not solver_path.is_file():
			raise AOCError(f"{year} day {day} hasn't been created yet.")

		module_name = f"aoc_solver_{year}_{day}"
		spec = importlib.util.spec_from_file_location(module_name, solver_path)

		if spec is None or spec.loader is None:
			raise AOCError(f"Could not load solver: {solver_path}")

		module = importlib.util.module_from_spec(spec)
		sys.modules[module_name] = module

		try:
			spec.loader.exec_module(module)
			solver = module.Solver(year, day, self.api)
			solver.run(submit=submit)
		finally:
			sys.modules.pop(module_name, None)

	def available_years(self) -> list[int]:
		if not YEARS_ROOT.is_dir():
			return []

		return sorted(
			(
				int(path.name)
				for path in YEARS_ROOT.iterdir()
				if path.is_dir()
				and path.name.isdigit()
				and 2015 <= int(path.name) <= self.current_year()
			),
			reverse=True,
		)

	def available_days(self, year: int) -> list[int]:
		year_path = YEARS_ROOT / str(year)

		if not year_path.is_dir():
			return []

		latest = self.latest_unlocked_day(year)

		return sorted(
			int(path.name)
			for path in year_path.iterdir()
			if path.is_dir()
			and path.name.isdigit()
			and 1 <= int(path.name) <= latest
			and (path / "solver.py").is_file()
		)

	def run_year(self, year: int, *, submit: bool = True) -> None:
		days = self.available_days(year)

		if not days:
			print(f"No solvers found for {year}.")
			return

		for day in days:
			print(f"{year} Day {day}")

			try:
				self.run(year, day, submit=submit)
			except AOCError as error:
				print(f"Error: {error}")

			print()

	def run_all(self, *, year: int | None = None, submit: bool = True) -> None:
		years = [year] if year is not None else self.available_years()

		if not years:
			print("No years containing solvers were found.")
			return

		for selected_year in sorted(years):
			print(f"=== {selected_year} ===")
			self.run_year(selected_year, submit=submit)

	def execute(self, args: argparse.Namespace) -> None:
		year = self.resolve_year(args.year)

		if args.command == "create":
			day = args.day if args.day is not None else self.latest_unlocked_day(year)
			self.create(year, day)
			return

		if args.all:
			self.run_all(year=year if args.year is not None else None, submit=not args.no_submit)
			return

		day = args.day if args.day is not None else self.latest_unlocked_day(year)

		self.run(year, day, submit=not args.no_submit)


def main() -> None:
	parser = build_parser()
	args = parser.parse_args()

	if args.command == "run" and args.all and args.day is not None:
		parser.error("Cannot specify a day when using --all.")

	try:
		year = args.year if args.year is not None else CLI.current_year()

		if not 2015 <= year <= CLI.current_year():
			parser.error(f"Year must be between 2015 and {CLI.current_year()}.")

		config = configure(
			require_token=(args.command == "run" and not getattr(args, "no_submit", False)),
		)

		app = CLI(config)

		try:
			app.execute(args)
		finally:
			app.api.close()

	except ConfigurationCancelled:
		raise SystemExit(130) from None

	except (ConfigurationError, AOCError) as error:
		parser.exit(1, f"aoc: error: {error}\n")

	except KeyboardInterrupt:
		raise SystemExit(130) from None
