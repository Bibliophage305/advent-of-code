from itertools import combinations

from advent_of_code import advent


class Solver(advent.Advent):
	tests = (
		(1, tuple((f"test_data_1_{i}", f"test_solution_1_{i}") for i in range(1, 11))),
		(2, tuple((f"test_data_2_{i}", f"test_solution_2_{i}") for i in range(1, 9))),
	)

	def process_data(self, data):
		return {(r, c) for r, row in enumerate(data) for c, cell in enumerate(row) if cell == "#"}

	def squares_count(self, trees, allow_non_axis_aligned):
		squares = 0
		for (r1, c1), (r2, c2) in combinations(trees, 2):
			if not allow_non_axis_aligned and r1 != r2 and c1 != c2:
				continue
			for py, px in [(c2 - c1, r1 - r2), (c1 - c2, r2 - r1)]:
				squares += (r1 + py, c1 + px) in trees and (r2 + py, c2 + px) in trees
		return squares // 4

	def part_1(self, trees):
		return self.squares_count(trees, allow_non_axis_aligned=False)

	def part_2(self, trees):
		return self.squares_count(trees, allow_non_axis_aligned=True)
