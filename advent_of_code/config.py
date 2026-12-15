import os
from dataclasses import dataclass, field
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
	token: str | None = field(default=None, repr=False)


def _save(key: str, value: str) -> None:
	set_key(str(ENV_FILE), key, value)

	if os.name == "posix":
		ENV_FILE.chmod(0o600)


def _configure_token() -> str:
	token = os.getenv("TOKEN", "").strip()

	if token:
		return token

	questionary.print(
		"\nNo Advent of Code session token configured.\n"
		"\nTo find your session token:\n"
		"  1. Sign in at https://adventofcode.com.\n"
		"  2. Open Developer Tools (F12).\n"
		"  3. Navigate to Application > Cookies > https://adventofcode.com.\n"
		"  4. Copy the value of the 'session' cookie.\n"
		"\nYour session cookie grants access to your AoC account.\n",
		style="bold",
	)

	token = questionary.password("Paste your session token:").ask()

	if token is None:
		raise ConfigurationCancelled

	token = token.strip()

	if not token:
		raise ConfigurationError("Session token cannot be empty.")

	_save("TOKEN", token)
	return token


def configure(*, require_token: bool = True) -> Config:
	load_dotenv(ENV_FILE)

	token = _configure_token() if require_token else None

	return Config(token=token)
