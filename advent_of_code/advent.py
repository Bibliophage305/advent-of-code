from collections.abc import Callable
from pathlib import Path
from typing import Any, ClassVar

from advent_of_code.api import AOCClient, AOCError, SubmissionResult


class Advent:
	"""Base class for an Advent of Code day's solver."""

	parts: ClassVar[int] = 2

	tests: ClassVar[dict[int, list[tuple[str, str]]]] = {
		1: [("test_data", "test_solution_1")],
		2: [("test_data", "test_solution_2")],
	}

	def __init__(self, year: int, day: int, api: AOCClient):
		self.year = year
		self.day = day
		self.api = api
		self.directory = Path(__file__).resolve().parent.parent / "years" / str(year) / str(day)

	def process_data(self, lines: list[str]) -> Any:
		return lines

	def _text(self, filename: str, fetch: Callable[[], str]) -> str:
		path = self.directory / filename

		if path.is_file() and path.stat().st_size:
			return path.read_text(encoding="utf-8")

		text = fetch()

		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_text(text, encoding="utf-8")

		return text

	def _lines(self, filename: str, fetch: Callable[[], str]) -> list[str]:
		return self._text(filename, fetch).splitlines()

	def _solve(self, part: int, lines: list[str]) -> Any:
		solver = getattr(self, f"part_{part}", None)

		if not callable(solver):
			raise AOCError(f"Part {part} is not implemented for {self.year} day {self.day}.")

		return solver(self.process_data(lines))

	def _run_tests(self, part: int) -> None:
		for data_file, solution_file in self.tests.get(part, []):
			expected = self._text(
				solution_file,
				lambda: self.api.get_test_solution(self.year, self.day, part),
			).strip()

			lines = self._lines(
				data_file,
				lambda: self.api.get_test_data(self.year, self.day),
			)

			actual = self._solve(part, lines)

			if str(actual) != expected:
				raise AOCError(
					f"{self.year} day {self.day} part {part} failed "
					f"{data_file}: expected {expected}, got {actual}."
				)

	def run(self, *, submit: bool = True) -> None:
		if not 1 <= self.parts <= 2:
			raise AOCError(f"Invalid number of parts configured for {self.year} day {self.day}.")

		can_submit = submit

		if can_submit:
			try:
				solved = self.api.number_of_parts_solved(self.year, self.day)
			except AOCError as error:
				print(f"Submission unavailable: {error}")
				can_submit = False
				solved = self.parts
		else:
			solved = self.parts

		lines = self._lines(
			"input_data",
			lambda: self.api.get_input(self.year, self.day),
		)

		for part in range(1, self.parts + 1):
			self._run_tests(part)
			answer = self._solve(part, lines)

			print(f"Part {part}: {answer}")

			if not can_submit or part <= solved or answer is None:
				continue

			result = self.api.submit_solution(
				self.year,
				self.day,
				part,
				answer,
			)

			if result is SubmissionResult.CORRECT:
				print("Correct answer!")
			elif result is SubmissionResult.ALREADY_SOLVED:
				print(f"Part {part} was already solved.")
