import re

from advent_of_code import advent


class Solver(advent.Advent):
	tests = (
		(1, (("test_data_1", "test_solution_1"),)),
		(2, (("test_data_2", "test_solution_2"),)),
	)

	def part_1(self, data):
		total = 0
		for line in data:
			digits = [int(char) for char in line if char.isdigit()]
			total += digits[0] * 10 + digits[-1]
		return total

	def part_2(self, data):
		char_to_int = {
			"one": 1,
			"two": 2,
			"three": 3,
			"four": 4,
			"five": 5,
			"six": 6,
			"seven": 7,
			"eight": 8,
			"nine": 9,
		}
		total = 0
		for line in data:
			digits = [
				int(char_to_int.get(d, d))
				for d in re.findall(r"(?=(one|two|three|four|five|six|seven|eight|nine|\d))", line)
			]
			total += digits[0] * 10 + digits[-1]
		return total
