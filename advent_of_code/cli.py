import argparse
import importlib.util
import shutil
import sys
import traceback
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from advent_of_code.api import AOCAuthenticationError, AOCClient, AOCError

PACKAGE_ROOT = Path(__file__).resolve().parent
ROOT = PACKAGE_ROOT.parent
YEARS_ROOT = ROOT / "years"
TEMPLATE = PACKAGE_ROOT / "solver_template.py"

AOC_TIMEZONE = ZoneInfo("America/New_York")
FIRST_YEAR = 2015


def max_days(year: int) -> int:
	return 25 if year < 2025 else 12


def latest_year() -> int:
	"""The most recent year whose puzzles have started (last year, until December)."""

	today = datetime.now(AOC_TIMEZONE)
	return today.year if today.month == 12 else today.year - 1


def unlocked_days(year: int) -> int:
	since_first_unlock = datetime.now(AOC_TIMEZONE) - datetime(year, 12, 1, tzinfo=AOC_TIMEZONE)
	return min(max_days(year), since_first_unlock.days + 1)


def solver_path(year: int, day: int) -> Path:
	return YEARS_ROOT / str(year) / str(day) / "solver.py"


def resolve_day(year: int, day: int | None) -> int:
	unlocked = unlocked_days(year)
	day = unlocked if day is None else day

	if not 1 <= day <= unlocked:
		raise AOCError(f"{year} day {day} isn't available; days 1-{unlocked} are unlocked.")

	return day


def create(year: int, day: int) -> None:
	path = solver_path(year, day)

	if path.exists():
		raise AOCError(f"{path} already exists.")

	path.parent.mkdir(parents=True, exist_ok=True)
	shutil.copy(TEMPLATE, path)

	print(f"Created {path.relative_to(ROOT)}")


def run_day(api: AOCClient, year: int, day: int, *, submit: bool) -> None:
	path = solver_path(year, day)

	if not path.is_file():
		raise AOCError(f"{year} day {day} hasn't been created yet.")

	module_name = f"aoc_solver_{year}_{day}"
	spec = importlib.util.spec_from_file_location(module_name, path)
	module = importlib.util.module_from_spec(spec)
	sys.modules[module_name] = module

	try:
		spec.loader.exec_module(module)
		module.Solver(year, day, api).run(submit=submit)
	finally:
		sys.modules.pop(module_name, None)


def years_with_solvers() -> list[int]:
	return sorted(
		int(path.name)
		for path in YEARS_ROOT.glob("*")
		if path.name.isdigit() and FIRST_YEAR <= int(path.name) <= latest_year()
	)


def days_with_solvers(year: int) -> list[int]:
	return sorted(
		int(path.parent.name)
		for path in (YEARS_ROOT / str(year)).glob("*/solver.py")
		if path.parent.name.isdigit() and int(path.parent.name) <= unlocked_days(year)
	)


def run_all(api: AOCClient, years: list[int], *, submit: bool) -> None:
	for year in years:
		for day in days_with_solvers(year):
			print(f"\n{year} day {day}")

			try:
				run_day(api, year, day, submit=submit)
			except AOCAuthenticationError:
				raise
			except AOCError as error:
				print(f"Error: {error}")
			except Exception:
				traceback.print_exc()


def build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(prog="aoc")
	commands = parser.add_subparsers(dest="command", required=True)

	for name in ("create", "run"):
		command = commands.add_parser(name)
		command.add_argument("day", nargs="?", type=int)
		command.add_argument("--year", type=int, help="Advent of Code year (default: latest).")

	run_command = commands.choices["run"]
	run_command.add_argument("--all", action="store_true", help="Run every created day.")
	run_command.add_argument("--no-submit", action="store_true", help="Don't submit answers.")

	return parser


def execute(api: AOCClient, args: argparse.Namespace) -> None:
	year = latest_year() if args.year is None else args.year

	if not FIRST_YEAR <= year <= latest_year():
		raise AOCError(f"Year must be between {FIRST_YEAR} and {latest_year()}.")

	if args.command == "run" and args.all:
		years = [year] if args.year is not None else years_with_solvers()
		run_all(api, years, submit=not args.no_submit)
		return

	day = resolve_day(year, args.day)

	if args.command == "create":
		create(year, day)
	else:
		run_day(api, year, day, submit=not args.no_submit)


def main() -> None:
	parser = build_parser()
	args = parser.parse_args()

	if args.command == "run" and args.all and args.day is not None:
		parser.error("Cannot specify a day when using --all.")

	try:
		with AOCClient() as api:
			execute(api, args)
	except AOCError as error:
		parser.exit(1, f"aoc: error: {error}\n")
	except KeyboardInterrupt:
		raise SystemExit(130) from None
