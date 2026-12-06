from collections import defaultdict

import advent


class Solver(advent.Advent):
	def process_data(self, data):
		graph = defaultdict(set)
		for line in data:
			fr, to_str = line.split("-")
			to = to_str.split(",")
			for t in to:
				graph[int(fr)].add(int(t))
				graph[int(t)].add(int(fr))
		corners = {node for node, neighbors in graph.items() if len(neighbors) == 2}
		edges = {node for node, neighbors in graph.items() if len(neighbors) == 3}
		placed = set()
		square_side = int(len(graph) ** 0.5)
		square = [[None for _ in range(square_side)] for _ in range(square_side)]
		square[0][0] = corners.pop()
		placed.add(square[0][0])
		for c_i in range(1, square_side):
			for n in graph[square[0][c_i - 1]]:
				if n in edges | corners and n not in placed:
					square[0][c_i] = n
					placed.add(n)
					break
		for r_i in range(1, square_side):
			for c_i in range(square_side):
				for n in graph[square[r_i - 1][c_i]]:
					if n not in placed:
						square[r_i][c_i] = n
						placed.add(n)
						break
		return square

	def square_to_locations(self, square):
		locations = {}
		for r_i, row in enumerate(square):
			for c_i, val in enumerate(row):
				locations[val] = (r_i, c_i)
		return locations

	def part_1(self, square):
		return square[len(square) // 2][len(square) // 2]

	def part_2(self, square):
		candidates = []
		for _ in range(4):
			square = [list(row) for row in zip(*square[::-1])]  # Rotate 90 degrees clockwise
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
