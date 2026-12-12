import heapq

import advent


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

	def find_distances(self, graph, start_cells, end_cells):
		distances = {}
		for start_cell in start_cells:
			visited = {start_cell: 0}
			queue = [start_cell]
			while queue:
				current = queue.pop(0)
				for neighbour in graph[current]:
					if neighbour not in visited:
						visited[neighbour] = visited[current] + 1
						queue.append(neighbour)

			for end_cell in end_cells:
				if end_cell in visited:
					distances[start_cell] = visited[end_cell]

		return distances

	def part_1(self, regions):
		product = 1
		for graph, start_cells, end_cells in regions:
			distances = self.find_distances(graph, start_cells, end_cells)
			product *= sum(distances.values())
		return product

	def part_2(self, regions):
		product = 1
		for graph, start_cells, end_cells in regions:
			seen, to_visit = (
				set(),
				[
					(
						max(self.find_distances(graph, start_cells, end_cells).values()),
						0,
						start_cells,
					)
				],
			)
			while True:
				min_steps_to_take, steps_taken, curr = heapq.heappop(to_visit)
				if curr in seen:
					continue
				seen.add(curr)
				print(min_steps_to_take, steps_taken, curr, end_cells)
				if curr == end_cells:
					product *= steps_taken
					break
				for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
					next_cells = []
					for r, c in curr:
						nr, nc = r + dr, c + dc
						if (nr, nc) in graph[(r, c)]:
							next_cells.append((nr, nc))
						else:
							next_cells.append((r, c))
					heapq.heappush(
						to_visit,
						(
							max(self.find_distances(graph, next_cells, end_cells).values())
							+ steps_taken
							+ 1,
							steps_taken + 1,
							tuple(sorted(next_cells)),
						),
					)
		return product
