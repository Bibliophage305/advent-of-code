import heapq
import math

from advent_of_code import advent


class Solver(advent.Advent):
	parts = 1

	def process_data(self, data):
		recursive, mundane = {}, {}
		for line in [line.split("\n\n") for line in "\n".join(data).split("\n\n\n")]:
			key, recursive_room, mundane_room = [token.split("\n") for token in line]
			key = key[0][6:-2]
			recursive[key] = recursive_room
			mundane[key] = mundane_room
		return recursive, mundane

	def distances(self, starts, neighbours):
		best = dict.fromkeys(starts, 0)
		queue = [(0, node) for node in starts]
		while queue:
			distance, node = heapq.heappop(queue)
			if distance > best[node]:
				continue
			for neighbour, cost in neighbours(node):
				if distance + cost < best.get(neighbour, math.inf):
					best[neighbour] = distance + cost
					heapq.heappush(queue, (distance + cost, neighbour))
		return best

	def edges(self, size, indices):
		return {
			"left": [(i, 0) for i in indices],
			"right": [(i, size - 1) for i in indices],
			"top": [(0, i) for i in indices],
			"bottom": [(size - 1, i) for i in indices],
		}

	def side_distances(self, edges, neighbours):
		crossings = {}
		for start_side, starts in edges.items():
			best = self.distances(starts, neighbours)
			for end_side, ends in edges.items():
				crossings[start_side, end_side] = min(best.get(end, math.inf) for end in ends)
		return crossings

	def mundane_crossings(self, maze):
		size = len(maze)

		def open_neighbours(cell):
			row, col = cell
			for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
				if 0 <= r < size and 0 <= c < size and maze[r][c] == ".":
					yield (r, c), 1

		return self.side_distances(self.edges(size, [size // 2]), open_neighbours)

	def recursive_crossings(self, template, room_crossings):
		size = len(template)

		def door_neighbours(door):
			row, col, side = door
			for other_side in ("left", "right", "top", "bottom"):
				yield (row, col, other_side), room_crossings[template[row][col]][side, other_side]
			row_step, col_step, arrival_side = {
				"left": (0, -1, "right"),
				"right": (0, 1, "left"),
				"top": (-1, 0, "bottom"),
				"bottom": (1, 0, "top"),
			}[side]
			if 0 <= row + row_step < size and 0 <= col + col_step < size:
				yield (row + row_step, col + col_step, arrival_side), 1

		doors = {
			side: [(row, col, side) for row, col in cells]
			for side, cells in self.edges(size, range(size)).items()
		}
		return self.side_distances(doors, door_neighbours)

	def part_1(self, data):
		recursive, mundane = data
		room_crossings = {room: self.mundane_crossings(maze) for room, maze in mundane.items()}
		# the first pass deploys T's own template, then one pass per expansion
		EXPANSIONS = 8
		for _ in range(EXPANSIONS + 1):
			room_crossings = {
				room: self.recursive_crossings(template, room_crossings)
				for room, template in recursive.items()
			}
		return room_crossings["T"]["left", "right"]

	def part_2(self, data):
		pass
