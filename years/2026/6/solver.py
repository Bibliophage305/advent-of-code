from collections import defaultdict
from math import isqrt

from advent_of_code import advent


class Solver(advent.Advent):
	def process_data(self, data):
		graph = defaultdict(set)
		for line in data:
			fr, to_str = line.split("-")
			to = to_str.split(",")
			for t in to:
				graph[int(fr)].add(int(t))
				graph[int(t)].add(int(fr))
		placed = set()
		square_side = isqrt(len(graph))
		square = [[next(i for i in graph if len(graph[i]) == 2)]]
		placed.add(square[0][0])
		for r_i in range(square_side):
			if r_i > 0:
				square.append([])
			for c_i in range(1 if r_i == 0 else 0, square_side):
				n = (
					next(
						i
						for i in graph[square[0][c_i - 1]]
						if len(graph[i]) < 4 and i not in placed
					)
					if r_i == 0
					else next(i for i in graph[square[r_i - 1][c_i]] if i not in placed)
				)
				square[r_i].append(n)
				placed.add(n)
		return square

	def square_to_locations(self, square):
		return {val: (r_i, c_i) for r_i, row in enumerate(square) for c_i, val in enumerate(row)}

	def part_1(self, square):
		return square[len(square) // 2][len(square) // 2]

	def part_2(self, square):
		candidates = []
		for _ in range(4):
			square = [
				list(row) for row in zip(*square[::-1], strict=False)
			]  # Rotate 90 degrees clockwise
			candidates.append(self.square_to_locations(square))
			candidates.append(self.square_to_locations(square[::-1]))

		target_coordinates = (
			{
				1: (11, 20),
				2: (10, 22),
				3: (12, 20),
			}
			if len(square) == 3
			else {
				1: (47, 30),
				2: (29, 59),
				3: (56, 35),
			}
		)

		light_id = 7 if len(square) == 3 else 2026

		for candidate in candidates:
			v0, v1 = (
				target_coordinates[1][0] - candidate[1][0],
				target_coordinates[1][1] - candidate[1][1],
			)
			if (
				(v0, v1)
				== (
					target_coordinates[2][0] - candidate[2][0],
					target_coordinates[2][1] - candidate[2][1],
				)
				== (
					target_coordinates[3][0] - candidate[3][0],
					target_coordinates[3][1] - candidate[3][1],
				)
			):
				return f"{candidate[light_id][0] + v0},{candidate[light_id][1] + v1}"
		return None
