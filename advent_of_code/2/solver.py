from itertools import pairwise

from advent_of_code import advent


class Solver(advent.Advent):
	tests = {
		1: [("test_data_1", "test_solution_1")],
		2: [("test_data_2", "test_solution_2")],
	}

	def process_data(self, data):
		return map("roygbv".index, data[0])

	def distance(self, program):
		return sum((c2 - c1 - 1) % 6 + 1 for c1, c2 in pairwise([0, *program]))

	def part_1(self, program):
		return self.distance(program)

	def part_2(self, program):
		return self.distance(sorted(program, key=lambda c: -c % 6))
