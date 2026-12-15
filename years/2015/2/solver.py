from advent_of_code import advent


class Solver(advent.Advent):
	tests = (
		(1, tuple((f"test_data_{i}", f"test_solution_1_{i}") for i in range(1, 3))),
		(2, tuple((f"test_data_{i}", f"test_solution_2_{i}") for i in range(1, 3))),
	)

	def process_data(self, data):
		return [sorted(map(int, line.split("x"))) for line in data]

	def part_1(self, data):
		return sum(
			3 * dims[0] * dims[1] + 2 * dims[0] * dims[2] + 2 * dims[1] * dims[2] for dims in data
		)

	def part_2(self, data):
		return sum(2 * (dims[0] + dims[1]) + dims[0] * dims[1] * dims[2] for dims in data)
