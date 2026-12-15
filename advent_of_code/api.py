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
		self._pages: dict[int, BeautifulSoup] = {}

		if config.token:
			self.session.cookies.set(
				"session",
				config.token,
				domain="adventofcode.com",
				path="/",
			)

	def _fetch(
		self,
		day: int,
		*path: str,
		data: dict[str, int | str] | None = None,
	) -> str:
		if not self.config.token:
			raise AOCAuthenticationError("Missing Advent of Code session token.")

		if not 1 <= day <= self.config.max_days:
			raise AOCError(f"Invalid day: {day}.")

		url = f"{self.BASE_URL}/{self.config.year}/day/{day}"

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

	def _day_page(self, day: int) -> BeautifulSoup:
		if day not in self._pages:
			html = self._fetch(day)
			page = BeautifulSoup(html, "html.parser")

			if not page.find("article"):
				raise AOCError(f"Could not parse puzzle page for day {day}.")

			self._pages[day] = page

		return self._pages[day]

	def get_input(self, day: int) -> str:
		puzzle_input = self._fetch(day, "input").rstrip("\r\n")

		if not puzzle_input:
			raise AOCError(f"Day {day} returned empty puzzle input.")

		return puzzle_input

	def get_test_data(self, day: int) -> str:
		"""Return the largest code block in the first article."""

		article = self._day_page(day).find("article")
		blocks = article.select("pre code") if article else []

		if not blocks:
			raise AOCError(f"No example data found for day {day}.")

		return (
			max(
				blocks,
				key=lambda block: len(block.get_text()),
			)
			.get_text()
			.strip("\n")
		)

	def get_test_solution(self, day: int, part: int) -> str:
		"""Return the last emphasised code value in the part's article."""

		if part not in (1, 2):
			raise AOCError(f"Invalid puzzle part: {part}.")

		articles = self._day_page(day).find_all("article")

		if part > len(articles):
			raise AOCError(f"Day {day} part {part} isn't unlocked yet.")

		emphasised = articles[part - 1].select("code em, em code")

		if not emphasised:
			raise AOCError(f"No example solution found for day {day} part {part}.")

		return emphasised[-1].get_text(strip=True)

	def number_of_parts_solved(self, day: int) -> int:
		"""Return the number of parts already solved."""

		page = self._day_page(day)

		form = next(
			(
				form
				for form in page.find_all("form", action=True)
				if urlsplit(form["action"]).path.rstrip("/").endswith(f"/day/{day}/answer")
			),
			None,
		)

		if form is None:
			return 2

		level = form.find("input", {"name": "level"})

		if not level:
			raise AOCError(f"Could not find submission level for day {day}.")

		try:
			return int(level["value"]) - 1
		except (TypeError, ValueError):
			raise AOCError(f"Invalid submission level for day {day}.") from None

	def submit_solution(
		self,
		day: int,
		part: int,
		answer: int | str,
	) -> SubmissionResult:
		if part not in (1, 2):
			raise AOCError(f"Invalid puzzle part: {part}.")

		html = self._fetch(
			day,
			"answer",
			data={
				"level": part,
				"answer": str(answer),
			},
		)

		# Submission may have changed the puzzle page.
		self._pages.pop(day, None)

		article = BeautifulSoup(html, "html.parser").find("article")
		response = " ".join(article.get_text().split()) if article else "Unexpected response."

		if "That's the right answer" in response:
			return SubmissionResult.CORRECT

		if "right level" in response:
			return SubmissionResult.ALREADY_SOLVED

		raise AOCError(f"Part {part} rejected: {response}")

	def close(self) -> None:
		self.session.close()

	def __enter__(self):
		return self

	def __exit__(self, exc_type, exc_value, traceback):
		self.close()
