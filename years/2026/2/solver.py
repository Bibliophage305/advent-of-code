from itertools import pairwise

from advent_of_code import advent


class Solver(advent.Advent):
	tests = (
		(1, tuple((f"test_data_1_{i}", f"test_solution_1_{i}") for i in range(1, 5))),
		(2, tuple((f"test_data_2_{i}", f"test_solution_2_{i}") for i in range(1, 5))),
	)

	def process_data(self, data):
		return map("roygbv".index, data[0])

	def distance(self, program):
		return sum((c2 - c1 - 1) % 6 + 1 for c1, c2 in pairwise([0, *program]))

	def part_1(self, program):
		return self.distance(program)

	def part_2(self, program):
		return self.distance(sorted(program, key=lambda c: -c % 6))
