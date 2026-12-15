import argparse
import importlib
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from advent_of_code.api import AOCError
from advent_of_code.config import Config, configure

ROOT = Path(__file__).parent


def unlock_time(config: Config, day: int) -> datetime:
	return datetime(config.year, 12, day, tzinfo=ZoneInfo("America/New_York"))


def latest_unlocked_day(config: Config) -> int:
	unlocked = [
		day
		for day in range(1, config.max_days + 1)
		if datetime.now(UTC) >= unlock_time(config, day)
	]
	if not unlocked:
		raise AOCError(f"Day 1 unlocks {unlock_time(config, 1).astimezone():%a %d %b %H:%M}.")
	return unlocked[-1]


def create(config: Config, day: int) -> None:
	solver_path = ROOT / str(day) / "solver.py"
	if datetime.now(UTC) < unlock_time(config, day):
		raise AOCError(f"Day {day} unlocks {unlock_time(config, day).astimezone():%a %d %b %H:%M}.")
	if solver_path.exists():
		raise AOCError(f"{solver_path} already exists.")
	solver_path.parent.mkdir(exist_ok=True)
	shutil.copy(ROOT / "solver_template.py", solver_path)
	print(f"Created {solver_path}")


def run(config: Config, day: int) -> None:
	if not (ROOT / str(day) / "solver.py").exists():
		raise AOCError(f"Day {day} hasn't been created yet.")
	importlib.import_module(f"advent_of_code.{day}.solver").Solver(day).run(config)


def run_all(config: Config) -> None:
	for day in range(1, config.max_days + 1):
		if (ROOT / str(day) / "solver.py").exists():
			print(f"Day {day}")
			try:
				run(config, day)
			except AOCError as error:
				print(error)
			print()


def main() -> None:
	config = configure()

	parser = argparse.ArgumentParser(prog="aoc")
	commands = parser.add_subparsers(dest="command", required=True)
	days = range(1, config.max_days + 1)
	for name in ("create", "run"):
		command = commands.add_parser(name)
		command.add_argument("day", nargs="?", type=int, choices=days, metavar="day")
	commands.choices["run"].add_argument("--all", action="store_true")

	args = parser.parse_args()
	try:
		if args.command == "run" and args.all:
			run_all(config)
		else:
			{"create": create, "run": run}[args.command](
				config, args.day or latest_unlocked_day(config)
			)
	except AOCError as error:
		sys.exit(error)
