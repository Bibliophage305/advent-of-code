from advent_of_code import advent


class Solver(advent.Advent):
	tests = (
		(1, tuple((f"test_data_1_{i}", f"test_solution_1_{i}") for i in range(1, 10))),
		(2, tuple((f"test_data_2_{i}", f"test_solution_2_{i}") for i in range(1, 3))),
	)

	def process_data(self, data):
		return data[0]

	def part_1(self, data):
		return sum(1 if c == "(" else -1 for c in data)

	def part_2(self, data):
		total = 0
		for i, c in enumerate(data, start=1):
			total += 1 if c == "(" else -1
			if total < 0:
				return i
		return None
