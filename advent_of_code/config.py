import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import questionary
from dotenv import load_dotenv, set_key

ENV_FILE = Path.cwd() / ".env"


class ConfigurationError(RuntimeError):
	"""Raised when configuration is missing or invalid."""


class ConfigurationCancelled(Exception):
	"""Raised when the user cancels interactive configuration."""


@dataclass(frozen=True, slots=True)
class Config:
	year: int
	token: str | None = field(default=None, repr=False)

	@property
	def max_days(self) -> int:
		return 25 if self.year < 2025 else 12


def validate_year(value: str) -> bool:
	try:
		year = int(value)
	except (TypeError, ValueError):
		return False

	return 2015 <= year <= datetime.now().year


def _save(key: str, value: str) -> None:
	set_key(str(ENV_FILE), key, value)

	# Restrict access to credentials on POSIX systems.
	if os.name == "posix":
		ENV_FILE.chmod(0o600)


def _configure_year() -> int:
	year = os.getenv("YEAR", "").strip()

	if year:
		if not validate_year(year):
			raise ConfigurationError(f"Invalid YEAR in environment: {year!r}.")
		return int(year)

	current_year = datetime.now().year

	use_current_year = questionary.confirm(
		f"No year configured. Use the current year ({current_year})?",
		default=True,
	).ask()

	if use_current_year is None:
		raise ConfigurationCancelled

	if use_current_year:
		year = str(current_year)
	else:
		year = questionary.text(
			"Which Advent of Code year?",
			validate=lambda value: (
				True if validate_year(value) else f"Enter a year between 2015 and {current_year}."
			),
		).ask()

		if year is None:
			raise ConfigurationCancelled

	_save("YEAR", year)
	return int(year)


def _configure_token() -> str:
	token = os.getenv("TOKEN", "").strip()

	if token:
		return token

	questionary.print(
		"\nNo Advent of Code session token configured.\n"
		"\nTo find your session token:\n"
		"  1. Open https://adventofcode.com and sign in.\n"
		"  2. Open Developer Tools (F12).\n"
		"  3. Navigate to Application > Cookies > https://adventofcode.com.\n"
		"  4. Copy the value of the 'session' cookie.\n"
		"\nYour session cookie grants access to your AoC account.\n",
		style="bold",
	)

	token = questionary.password(
		"Paste your session token:",
	).ask()

	if token is None:
		raise ConfigurationCancelled

	token = token.strip()

	if not token:
		raise ConfigurationError("Session token cannot be empty.")

	_save("TOKEN", token)
	return token


def configure(*, require_token: bool = True) -> Config:
	load_dotenv(ENV_FILE)

	year = _configure_year()
	token = _configure_token() if require_token else None

	return Config(year=year, token=token)
