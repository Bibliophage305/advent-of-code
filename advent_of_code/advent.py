from collections.abc import Callable
from pathlib import Path

from advent_of_code import api
from advent_of_code.api import AOCError


class Advent:
	"""
	Base class for a day's solver. Implement part_1(data) and part_2(data), and optionally
	process_data(lines) to parse the input. Override `parts` for single-part days and `tests`
	(part -> [(test data file, expected solution file), ...]) for non-default test files.
	"""

	parts = 2
	tests: dict[int, list[tuple[str, str]]] = {
		1: [("test_data", "test_solution_1")],
		2: [("test_data", "test_solution_2")],
	}

	def __init__(self, day: int):
		self.day = day
		self.directory = Path(__file__).parent / str(day)

	def process_data(self, lines: list[str]):
		return lines

	def _lines(self, filename: str, fetch_if_missing: Callable[[], str]) -> list[str]:
		path = self.directory / filename
		if not path.exists() or not path.stat().st_size:
			path.write_text(fetch_if_missing())
		return path.read_text().splitlines()

	def _solve(self, part: int, lines: list[str]):
		return getattr(self, f"part_{part}")(self.process_data(lines))

	def _run_tests(self, config, part: int) -> None:
		for data_file, solution_file in self.tests[part]:
			expected = self._lines(
				solution_file, lambda: api.get_test_solution(config, self.day, part)
			)[0]
			actual = self._solve(
				part, self._lines(data_file, lambda: api.get_test_data(config, self.day))
			)
			if str(actual) != expected.strip():
				raise AOCError(f"Part {part} failed {data_file}: expected {expected}, got {actual}")

	def run(self, config) -> None:
		try:
			already_solved = api.number_of_parts_solved(config, self.day)
		except AOCError as error:
			print(f"Not submitting: {error}")
			already_solved = self.parts

		for part in range(1, self.parts + 1):
			self._run_tests(config, part)
			lines = self._lines("input_data", lambda: api.get_input(config, self.day))
			answer = self._solve(part, lines)
			print(f"Part {part}: {answer}")
			if part > already_solved:
				api.submit_solution(config, self.day, part, answer)
