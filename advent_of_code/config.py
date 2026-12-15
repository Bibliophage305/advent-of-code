import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import questionary
from dotenv import load_dotenv, set_key

ENV_FILE = Path.cwd() / ".env"


@dataclass(frozen=True)
class Config:
	year: int
	token: str

	@property
	def max_days(self) -> int:
		return 25 if self.year < 2025 else 12


def configure() -> Config:
	load_dotenv(ENV_FILE)

	year = os.getenv("YEAR")
	if not year:
		current_year = datetime.now().year

		use_current_year = questionary.confirm(
			f"No year configured. Use the current year ({current_year})?",
			default=True,
		).ask()

		if use_current_year is None:
			raise KeyboardInterrupt

		if use_current_year:
			year = str(current_year)
		else:
			year = questionary.text(
				"Which Advent of Code year?",
				validate=lambda value: value.isdigit() and 2015 <= int(value) <= current_year,
			).ask()

		if year is None:
			raise KeyboardInterrupt

		set_key(str(ENV_FILE), "YEAR", year)

	token = os.getenv("TOKEN")
	if not token:
		questionary.print(
			"\nNo session token configured.\n"
			"To find your session token:\n"
			"  1. Open https://adventofcode.com and sign in.\n"
			"  2. Open Developer Tools (F12).\n"
			"  3. Navigate to Application > Cookies > https://adventofcode.com.\n"
			"  4. Copy the value of the 'session' cookie.\n",
			style="bold",
		)

		token = questionary.password("Paste your session token:").ask()

		if not token:
			raise KeyboardInterrupt

		set_key(str(ENV_FILE), "TOKEN", token)

	return Config(year=int(year), token=token)
