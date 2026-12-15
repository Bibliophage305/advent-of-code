import argparse
import importlib
import shutil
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

ROOT = Path(__file__).resolve().parent
AOC_TIMEZONE = ZoneInfo("America/New_York")


def build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(prog="aoc")

	commands = parser.add_subparsers(
		dest="command",
		required=True,
	)

	for name in ("create", "run"):
		command = commands.add_parser(name)
		command.add_argument(
			"day",
			nargs="?",
			type=int,
			metavar="day",
		)

	commands.choices["run"].add_argument(
		"--all",
		action="store_true",
		help="Run every created, unlocked day.",
	)

	commands.choices["run"].add_argument(
		"--no-submit",
		action="store_true",
		help="Run solutions without submitting answers.",
	)

	return parser


class CLI:
	def __init__(self, config: Config):
		self.config = config
		self.api = AOCClient(config)

	def unlock_time(self, day: int) -> datetime:
		return datetime(
			self.config.year,
			12,
			day,
			tzinfo=AOC_TIMEZONE,
		)

	def validate_day(self, day: int) -> None:
		if not 1 <= day <= self.config.max_days:
			raise AOCError(f"Day must be between 1 and {self.config.max_days}.")

	def latest_unlocked_day(self) -> int:
		unlocked = [
			day
			for day in range(1, self.config.max_days + 1)
			if datetime.now(UTC) >= self.unlock_time(day)
		]

		if not unlocked:
			raise AOCError(f"Day 1 unlocks {self.unlock_time(1).astimezone():%a %d %b %H:%M}.")

		return unlocked[-1]

	def create(self, day: int) -> None:
		self.validate_day(day)

		if datetime.now(UTC) < self.unlock_time(day):
			raise AOCError(
				f"Day {day} unlocks {self.unlock_time(day).astimezone():%a %d %b %H:%M}."
			)

		solver_path = ROOT / str(day) / "solver.py"

		if solver_path.exists():
			raise AOCError(f"{solver_path} already exists.")

		solver_path.parent.mkdir(parents=True, exist_ok=True)

		shutil.copy(
			ROOT / "solver_template.py",
			solver_path,
		)

		print(f"Created {solver_path}")

	def run(self, day: int, *, submit: bool = True) -> None:
		self.validate_day(day)

		if datetime.now(UTC) < self.unlock_time(day):
			raise AOCError(
				f"Day {day} unlocks {self.unlock_time(day).astimezone():%a %d %b %H:%M}."
			)

		solver_path = ROOT / str(day) / "solver.py"

		if not solver_path.is_file():
			raise AOCError(f"Day {day} hasn't been created yet.")

		module = importlib.import_module(f"advent_of_code.{day}.solver")

		solver = module.Solver(day, self.api)
		solver.run(submit=submit)

	def run_all(self, *, submit: bool = True) -> None:
		latest = self.latest_unlocked_day()

		for day in range(1, latest + 1):
			solver_path = ROOT / str(day) / "solver.py"

			if not solver_path.is_file():
				continue

			print(f"Day {day}")

			try:
				self.run(day, submit=submit)
			except AOCError as error:
				print(error)

			print()

	def execute(self, args: argparse.Namespace) -> None:
		if args.command == "create":
			day = args.day if args.day is not None else self.latest_unlocked_day()

			self.create(day)
			return

		if args.all:
			self.run_all(submit=not args.no_submit)
			return

		day = args.day if args.day is not None else self.latest_unlocked_day()

		self.run(day, submit=not args.no_submit)


def main() -> None:
	parser = build_parser()
	args = parser.parse_args()

	if args.command == "run" and args.all and args.day is not None:
		parser.error("Cannot specify a day when using --all.")

	try:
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
