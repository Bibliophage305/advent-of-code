from functools import cache

import requests
from bs4 import BeautifulSoup

from advent_of_code.config import Config


class AOCError(RuntimeError):
	"""Raised when Advent of Code can't be reached, parsed, or rejects an answer."""


def _fetch(config: Config, day: int, *path: str, data: dict[str, int | str] | None = None) -> str:
	if not config.token:
		raise AOCError("Missing TOKEN environment variable (session cookie).")
	url = "/".join((f"https://adventofcode.com/{config.year}/day/{day}", *path))
	try:
		response = requests.request(
			"POST" if data else "GET", url, cookies={"session": config.token}, data=data, timeout=10
		)
		response.raise_for_status()
	except requests.RequestException as error:
		raise AOCError(f"Could not fetch {url}: {error}") from error
	return response.text


@cache
def _day_page(config: Config, day: int) -> BeautifulSoup:
	return BeautifulSoup(_fetch(config, day), "html.parser")


def get_input(config: Config, day: int) -> str:
	puzzle_input = _fetch(config, day, "input").strip("\n")
	if not puzzle_input:
		raise AOCError(f"Day {day} returned empty puzzle input.")
	return puzzle_input


def get_test_data(config: Config, day: int) -> str:
	"""Largest code block in the first article."""
	article = _day_page(config, day).find("article")
	code_blocks = article.find_all("code") if article else []
	if not code_blocks:
		raise AOCError(f"No example data found for day {day}.")
	return max(code_blocks, key=lambda block: len(block.get_text())).get_text().strip("\n")


def get_test_solution(config: Config, day: int, part: int) -> str:
	"""Last emphasised code in the part's article, e.g. <code><em>42</em></code>."""
	articles = _day_page(config, day).find_all("article")
	if part > len(articles):
		raise AOCError(f"Day {day} part {part} isn't unlocked yet.")
	emphasised = articles[part - 1].select("code em, em code")
	if not emphasised:
		raise AOCError(f"No example solution found for day {day} part {part}.")
	return emphasised[-1].get_text(strip=True)


def number_of_parts_solved(config: Config, day: int) -> int:
	form = _day_page(config, day).find("form", action=f"{day}/answer")
	if not form:
		return 2
	level = form.find("input", {"name": "level"})
	if not level:
		raise AOCError(f"Could not find submission level for day {day}.")
	return int(level["value"]) - 1


def submit_solution(config: Config, day: int, part: int, answer: int | str) -> None:
	html = _fetch(config, day, "answer", data={"level": part, "answer": answer})
	_day_page.cache_clear()
	article = BeautifulSoup(html, "html.parser").find("article")
	response = " ".join(article.get_text().split()) if article else "Unexpected response."

	if "That's the right answer" in response:
		print("Correct answer!")
	elif "right level" in response:
		print(f"Part {part} was already solved.")
	else:
		raise AOCError(f"Part {part} rejected: {response}")
