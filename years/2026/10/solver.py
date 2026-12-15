import heapq
import math
from collections import deque

from advent_of_code import advent


class Solver(advent.Advent):
	def process_data(self, data):
		regions = []

		raw_regions = [rows.split("\n") for rows in "\n".join(data).split("\n\n")]

		for raw_puzzle in raw_regions:
			graph = {}
			start_cells, end_cells = set(), set()
			for r_i, row in enumerate(raw_puzzle):
				for c_i, cell in enumerate(row):
					if cell == "S":
						end_cells.add((r_i, c_i))
					if cell == "@":
						start_cells.add((r_i, c_i))
					if cell != "#":
						graph[(r_i, c_i)] = set()
						for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
							nr, nc = r_i + dr, c_i + dc
							if (
								0 <= nr < len(raw_puzzle)
								and 0 <= nc < len(row)
								and raw_puzzle[nr][nc] != "#"
							):
								graph[(r_i, c_i)].add((nr, nc))
			regions.append((graph, tuple(sorted(start_cells)), tuple(sorted(end_cells))))
		return regions

	def find_distances(self, graph, end_cells):
		distances = dict.fromkeys(end_cells, 0)
		queue = deque(end_cells)
		while queue:
			current = queue.popleft()
			for neighbour in graph[current]:
				if neighbour not in distances:
					distances[neighbour] = distances[current] + 1
					queue.append(neighbour)
		return distances

	def part_1(self, regions):
		product = 1
		for graph, start_cells, end_cells in regions:
			distances = self.find_distances(graph, end_cells)
			product *= sum(distances[cell] for cell in start_cells)
		return product

	def part_2(self, regions):
		product = 1
		for graph, start_cells, end_cells in regions:
			distances = self.find_distances(graph, end_cells)
			moves = [
				{
					cell: (cell[0] + dr, cell[1] + dc)
					if (cell[0] + dr, cell[1] + dc) in graph[cell]
					else cell
					for cell in graph
				}
				for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]
			]
			fewest_steps = {start_cells: 0}
			to_visit = [(max(distances[cell] for cell in start_cells), 0, start_cells)]
			while True:
				_, steps_taken, curr = heapq.heappop(to_visit)
				if curr == end_cells:
					product *= steps_taken
					break
				if steps_taken > fewest_steps[curr]:
					continue
				for move in moves:
					next_cells = tuple(sorted(move[cell] for cell in curr))
					if (
						len(set(next_cells)) < len(next_cells)
						or fewest_steps.get(next_cells, math.inf) <= steps_taken + 1
					):
						continue
					fewest_steps[next_cells] = steps_taken + 1
					heapq.heappush(
						to_visit,
						(
							max(distances[cell] for cell in next_cells) + steps_taken + 1,
							steps_taken + 1,
							next_cells,
						),
					)
		return product
