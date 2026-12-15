import os
from pathlib import Path
from urllib.parse import urlsplit

import questionary
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv, set_key, unset_key

BASE_URL = "https://adventofcode.com"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
TOKEN_KEY = "AOC_SESSION"
USER_AGENT = "github.com/YOUR_NAME/advent-of-code (YOUR_EMAIL)"


class AOCError(RuntimeError):
	"""Raised when Advent of Code can't be reached, parsed, or rejects an answer."""


class AOCAuthenticationError(AOCError):
	"""Raised when the session cookie is missing, empty, or rejected."""


class AOCClient:
	def __init__(self):
		load_dotenv(ENV_FILE)
		self.session = requests.Session()
		self.session.headers["User-Agent"] = USER_AGENT
		self._pages: dict[tuple[int, int], BeautifulSoup] = {}

	def _authenticate(self) -> None:
		if "session" in self.session.cookies:
			return

		token = os.getenv(TOKEN_KEY, "").strip() or self._ask_for_token()
		self.session.cookies.set("session", token, domain="adventofcode.com", path="/")

	@staticmethod
	def _ask_for_token() -> str:
		questionary.print(
			"\nNo Advent of Code session cookie configured. To find it:\n"
			"  sign in at https://adventofcode.com, open Developer Tools (F12),\n"
			"  go to Application > Cookies and copy the value of 'session'.\n"
			"It grants access to your account, so keep it private.\n",
			style="bold",
		)
		token = questionary.password("Paste your session cookie:").unsafe_ask().strip()

		if not token:
			raise AOCAuthenticationError("Session cookie cannot be empty.")

		set_key(ENV_FILE, TOKEN_KEY, token)
		ENV_FILE.chmod(0o600)
		return token

	def _reject_token(self) -> None:
		unset_key(ENV_FILE, TOKEN_KEY)
		self.session.cookies.clear()
		raise AOCAuthenticationError(
			"Advent of Code rejected the session cookie. It has been cleared; "
			"you'll be asked for a new one on the next run.",
		)

	def _fetch(
		self,
		year: int,
		day: int,
		*path: str,
		data: dict[str, int | str] | None = None,
	) -> str:
		self._authenticate()

		url = "/".join((BASE_URL, str(year), "day", str(day), *path))

		try:
			response = self.session.request(
				"POST" if data is not None else "GET",
				url,
				data=data,
				timeout=(5, 20),
			)
			response.raise_for_status()
		except requests.RequestException as error:
			raise AOCError(f"Could not fetch {url}: {error}") from error

		if urlsplit(response.url).path.startswith("/auth/"):
			self._reject_token()

		return response.text

	def _day_page(self, year: int, day: int) -> BeautifulSoup:
		if (year, day) not in self._pages:
			page = BeautifulSoup(self._fetch(year, day), "html.parser")

			if page.find("a", href="/auth/login"):
				self._reject_token()

			if not page.find("article"):
				raise AOCError(f"Could not parse puzzle page for {year} day {day}.")

			self._pages[year, day] = page

		return self._pages[year, day]

	def get_input(self, year: int, day: int) -> str:
		puzzle_input = self._fetch(year, day, "input").rstrip("\r\n")

		if not puzzle_input:
			raise AOCError(f"{year} day {day} returned empty puzzle input.")

		return puzzle_input

	def get_test_data(self, year: int, day: int) -> str:
		"""Return the largest code block in the first article."""

		blocks = self._day_page(year, day).find("article").select("pre code")

		if not blocks:
			raise AOCError(f"No example data found for {year} day {day}.")

		return max(blocks, key=lambda block: len(block.get_text())).get_text().strip("\n")

	def get_test_solution(self, year: int, day: int, part: int) -> str:
		"""Return the last emphasised code value in the part's article."""

		articles = self._day_page(year, day).find_all("article")

		if part > len(articles):
			raise AOCError(f"{year} day {day} part {part} isn't unlocked yet.")

		emphasised = articles[part - 1].select("code em, em code")

		if not emphasised:
			raise AOCError(f"No example solution found for {year} day {day} part {part}.")

		return emphasised[-1].get_text(strip=True)

	def get_answer(self, year: int, day: int, part: int) -> str | None:
		"""Return the accepted answer for a part, or None if it isn't solved yet."""

		articles = self._day_page(year, day).find_all("article")
		paragraph = articles[part - 1].find_next_sibling("p") if part <= len(articles) else None

		if paragraph and paragraph.code and paragraph.get_text().startswith("Your puzzle answer"):
			return paragraph.code.get_text()

		return None

	def submit_solution(self, year: int, day: int, part: int, answer: int | str) -> None:
		html = self._fetch(year, day, "answer", data={"level": part, "answer": str(answer)})

		self._pages.pop((year, day), None)

		article = BeautifulSoup(html, "html.parser").find("article")
		response = " ".join(article.get_text().split()) if article else "Unexpected response."

		if "That's the right answer" not in response:
			raise AOCError(f"{year} day {day} part {part} rejected: {response}")

	def close(self) -> None:
		self.session.close()

	def __enter__(self):
		return self

	def __exit__(self, *_):
		self.close()
