import inspect
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Any, ClassVar

from advent_of_code.api import AOCClient, AOCError


class Advent:
	"""Base class for an Advent of Code day's solver."""

	parts: ClassVar[int] = 2

	tests: tuple[tuple[int, tuple[tuple[str, str]]]] = (
		(
			1,
			(("test_data", "test_solution_1"),),
		),
		(
			2,
			(("test_data", "test_solution_2"),),
		),
	)

	def __init__(self, year: int, day: int, api: AOCClient):
		self.year = year
		self.day = day
		self.api = api
		self.directory = Path(inspect.getfile(type(self))).parent

	def process_data(self, lines: list[str]) -> Any:
		return lines

	def _text(self, filename: str, fetch: Callable[[], str]) -> str:
		path = self.directory / filename

		if not (path.is_file() and path.stat().st_size):
			path.write_text(fetch(), encoding="utf-8")

		return path.read_text(encoding="utf-8")

	def _lines(self, filename: str, fetch: Callable[[], str]) -> list[str]:
		return self._text(filename, fetch).splitlines()

	def _solve(self, part: int, lines: list[str]) -> Any:
		return getattr(self, f"part_{part}")(self.process_data(lines))

	def _run_tests(self, part: int) -> None:
		for part_num, test_cases in self.tests:
			if part_num != part:
				continue
			for data_file, solution_file in test_cases:
				expected = self._text(
					solution_file,
					lambda: self.api.get_test_solution(self.year, self.day, part),
				).strip()

				lines = self._lines(data_file, lambda: self.api.get_test_data(self.year, self.day))
				actual = self._solve(part, lines)

				if str(actual) != expected:
					raise AOCError(
						f"{self.year} day {self.day} part {part} failed "
						f"{data_file}: expected {expected}, got {actual}.",
					)

	def _check_against_site(self, part: int, answer: Any, *, submit: bool) -> None:
		path = self.directory / f"correct_answer_{part}"

		if not path.is_file() and submit:
			known = self.api.get_answer(self.year, self.day, part)

			if known is None and answer is not None:
				self.api.submit_solution(self.year, self.day, part, answer)
				print("Correct answer!")
				known = str(answer)

			if known is not None:
				path.write_text(known, encoding="utf-8")

		if path.is_file() and (known := path.read_text(encoding="utf-8").strip()) != str(answer):
			print(f"Mismatch: the accepted answer is {known}")

	def run(self, *, submit: bool = True) -> None:
		lines = self._lines("input_data", lambda: self.api.get_input(self.year, self.day))

		for part in range(1, self.parts + 1):
			self._run_tests(part)

			started = perf_counter()
			answer = self._solve(part, lines)

			print(f"Part {part}: {answer} ({perf_counter() - started:.3f}s)")

			self._check_against_site(part, answer, submit=submit)
