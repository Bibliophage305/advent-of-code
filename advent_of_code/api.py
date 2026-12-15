from enum import Enum
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from advent_of_code.config import Config


class AOCError(RuntimeError):
	"""Raised when Advent of Code can't be reached, parsed, or rejects an answer."""


class AOCAuthenticationError(AOCError):
	"""Raised when Advent of Code rejects the session cookie."""


class SubmissionResult(Enum):
	CORRECT = "correct"
	ALREADY_SOLVED = "already_solved"


class AOCClient:
	BASE_URL = "https://adventofcode.com"

	def __init__(self, config: Config):
		self.config = config
		self.session = requests.Session()
		self._pages: dict[tuple[int, int], BeautifulSoup] = {}

		if config.token:
			self.session.cookies.set(
				"session",
				config.token,
				domain="adventofcode.com",
				path="/",
			)

	def _fetch(
		self,
		year: int,
		day: int,
		*path: str,
		data: dict[str, int | str] | None = None,
	) -> str:
		if not self.config.token:
			raise AOCAuthenticationError("Missing Advent of Code session token.")

		if not 2015 <= year:
			raise AOCError(f"Invalid Advent of Code year: {year}.")

		max_days = 25 if year < 2025 else 12

		if not 1 <= day <= max_days:
			raise AOCError(f"Invalid day {day} for {year}.")

		url = f"{self.BASE_URL}/{year}/day/{day}"

		if path:
			url += "/" + "/".join(path)

		try:
			response = self.session.request(
				"POST" if data is not None else "GET",
				url,
				data=data,
				timeout=(5, 20),
				allow_redirects=True,
			)
			response.raise_for_status()

		except requests.RequestException as error:
			raise AOCError(f"Could not fetch {url}: {error}") from error

		final_url = urlsplit(response.url)

		if final_url.hostname != "adventofcode.com":
			raise AOCError(f"Unexpected redirect while fetching {url}.")

		if final_url.path.startswith("/auth/"):
			raise AOCAuthenticationError(
				"Advent of Code rejected your session token. "
				"It may have expired; please update TOKEN."
			)

		return response.text

	def _day_page(self, year: int, day: int) -> BeautifulSoup:
		key = (year, day)

		if key not in self._pages:
			html = self._fetch(year, day)
			page = BeautifulSoup(html, "html.parser")

			if not page.find("article"):
				raise AOCError(f"Could not parse puzzle page for {year} day {day}.")

			self._pages[key] = page

		return self._pages[key]

	def get_input(self, year: int, day: int) -> str:
		puzzle_input = self._fetch(year, day, "input").rstrip("\r\n")

		if not puzzle_input:
			raise AOCError(f"{year} day {day} returned empty puzzle input.")

		return puzzle_input

	def get_test_data(self, year: int, day: int) -> str:
		"""Return the largest code block in the first article."""

		article = self._day_page(year, day).find("article")
		blocks = article.select("pre code") if article else []

		if not blocks:
			raise AOCError(f"No example data found for {year} day {day}.")

		return max(blocks, key=lambda block: len(block.get_text())).get_text().strip("\n")

	def get_test_solution(self, year: int, day: int, part: int) -> str:
		"""Return the last emphasised code value in the part's article."""

		if part not in (1, 2):
			raise AOCError(f"Invalid puzzle part: {part}.")

		articles = self._day_page(year, day).find_all("article")

		if part > len(articles):
			raise AOCError(f"{year} day {day} part {part} isn't unlocked yet.")

		emphasised = articles[part - 1].select("code em, em code")

		if not emphasised:
			raise AOCError(f"No example solution found for {year} day {day} part {part}.")

		return emphasised[-1].get_text(strip=True)

	def number_of_parts_solved(self, year: int, day: int) -> int:
		page = self._day_page(year, day)

		form = next(
			(
				form
				for form in page.find_all("form", action=True)
				if urlsplit(form["action"]).path.rstrip("/").endswith(f"{day}/answer")
			),
			None,
		)

		if form is None:
			return 2

		level = form.find("input", {"name": "level"})

		if not level:
			raise AOCError(f"Could not find submission level for {year} day {day}.")

		try:
			return int(level["value"]) - 1
		except (TypeError, ValueError):
			raise AOCError(f"Invalid submission level for {year} day {day}.") from None

	def submit_solution(
		self,
		year: int,
		day: int,
		part: int,
		answer: int | str,
	) -> SubmissionResult:
		if part not in (1, 2):
			raise AOCError(f"Invalid puzzle part: {part}.")

		html = self._fetch(
			year,
			day,
			"answer",
			data={
				"level": part,
				"answer": str(answer),
			},
		)

		self._pages.pop((year, day), None)

		article = BeautifulSoup(html, "html.parser").find("article")
		response = " ".join(article.get_text().split()) if article else "Unexpected response."

		if "That's the right answer" in response:
			return SubmissionResult.CORRECT

		if "right level" in response:
			return SubmissionResult.ALREADY_SOLVED

		raise AOCError(f"{year} day {day} part {part} rejected: {response}")

	def close(self) -> None:
		self.session.close()

	def __enter__(self):
		return self

	def __exit__(self, exc_type, exc_value, traceback):
		self.close()
