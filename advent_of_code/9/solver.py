import sys
from collections import deque

import advent


class ImpossibleGridException(Exception):
	pass


OPENINGS = {
	"|": {"U", "D"},
	"-": {"L", "R"},
	"F": {"D", "R"},
	"7": {"D", "L"},
	"L": {"U", "R"},
	"J": {"U", "L"},
}

PIPE_FOR_DIRECTIONS = {
	(True, True, False, False): "|",
	(True, False, True, False): "J",
	(True, False, False, True): "L",
	(False, True, True, False): "7",
	(False, True, False, True): "F",
	(False, False, True, True): "-",
}


class Solver(advent.Advent):
	def process_data(self, data):
		return [list(line) for line in data]

	def find_final_path_length(self, grid):
		return sum(cell != "#" for row in grid for cell in row)

	def find_unfilled_cells(self, grid):
		return {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "."}

	def find_path_cells(self, grid):
		return {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell != "#"}

	def find_filled_cells(self, grid):
		yield from (
			(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell not in "#."
		)

	def set_cell(self, grid, r, c, value, trail):
		old_value = grid[r][c]

		if old_value != value:
			trail.append((r, c, old_value))
			grid[r][c] = value

	def remove_unfilled(self, unfilled_cells, cell, unfilled_trail):
		if cell in unfilled_cells:
			unfilled_trail.append(cell)
			unfilled_cells.remove(cell)

	def rollback(
		self,
		grid,
		unfilled_cells,
		trail,
		unfilled_trail,
		grid_mark,
		unfilled_mark,
	):
		while len(trail) > grid_mark:
			r, c, old_value = trail.pop()
			grid[r][c] = old_value

		while len(unfilled_trail) > unfilled_mark:
			unfilled_cells.add(unfilled_trail.pop())

	def path_exists_to_every_unvisited_cell(self, grid, path, final_path_cells):
		cells_to_check = final_path_cells - set(path)
		cells_to_check.add(path[-1])
		seen = set()
		stack = [path[-1]]
		while stack:
			r, c = stack.pop()
			if (r, c) in seen:
				continue
			seen.add((r, c))

			connected = []

			if r > 0 and grid[r][c] in "L|J." and grid[r - 1][c] in "F7|.":
				connected.append((r - 1, c))

			if r < len(grid) - 1 and grid[r][c] in "F7|." and grid[r + 1][c] in "LJ|.":
				connected.append((r + 1, c))

			if c > 0 and grid[r][c] in "J-7." and grid[r][c - 1] in "FL-.":
				connected.append((r, c - 1))

			if c < len(grid[0]) - 1 and grid[r][c] in "FL-." and grid[r][c + 1] in "J7-.":
				connected.append((r, c + 1))

			for cell in connected:
				if cell in cells_to_check and cell not in seen:
					stack.append(cell)

		return seen == cells_to_check

	def fill_with_certain(
		self,
		grid,
		unfilled_cells=None,
		trail=None,
		unfilled_trail=None,
		initial_cells=None,
	):
		if unfilled_cells is None:
			unfilled_cells = self.find_unfilled_cells(grid)

		if trail is None:
			trail = []

		if unfilled_trail is None:
			unfilled_trail = []

		rows = len(grid)
		cols = len(grid[0])

		if initial_cells is None:
			initial_cells = unfilled_cells

		to_explore = deque()
		queued = set()

		def enqueue(r, c):
			cell = (r, c)

			if cell in unfilled_cells and cell not in queued:
				queued.add(cell)
				to_explore.append(cell)

		for r, c in initial_cells:
			enqueue(r, c)

		while to_explore:
			r, c = to_explore.popleft()
			queued.discard((r, c))

			if (r, c) not in unfilled_cells:
				continue

			needs_up = r > 0 and grid[r - 1][c] in "F7|"
			needs_down = r < rows - 1 and grid[r + 1][c] in "LJ|"
			needs_left = c > 0 and grid[r][c - 1] in "FL-"
			needs_right = c < cols - 1 and grid[r][c + 1] in "J7-"

			needs = (
				needs_up,
				needs_down,
				needs_left,
				needs_right,
			)

			needs_count = sum(needs)

			if needs_count > 2:
				raise ImpossibleGridException

			if needs_count == 2:
				pipe = PIPE_FOR_DIRECTIONS[needs]

				self.remove_unfilled(unfilled_cells, (r, c), unfilled_trail)
				self.set_cell(grid, r, c, pipe, trail)

				enqueue(r - 1, c) if r > 0 else None
				enqueue(r + 1, c) if r < rows - 1 else None
				enqueue(r, c - 1) if c > 0 else None
				enqueue(r, c + 1) if c < cols - 1 else None

				continue

			has_up = r > 0 and grid[r - 1][c] in ".F7|"
			has_down = r < rows - 1 and grid[r + 1][c] in ".LJ|"
			has_left = c > 0 and grid[r][c - 1] in ".FL-"
			has_right = c < cols - 1 and grid[r][c + 1] in ".J7-"

			has = (
				has_up,
				has_down,
				has_left,
				has_right,
			)

			has_count = sum(has)

			if has_count < 2:
				raise ImpossibleGridException

			if has_count == 2:
				pipe = PIPE_FOR_DIRECTIONS[has]

				self.remove_unfilled(unfilled_cells, (r, c), unfilled_trail)
				self.set_cell(grid, r, c, pipe, trail)

				enqueue(r - 1, c) if r > 0 else None
				enqueue(r + 1, c) if r < rows - 1 else None
				enqueue(r, c - 1) if c > 0 else None
				enqueue(r, c + 1) if c < cols - 1 else None

	def score_grid(self, grid):
		score = 0

		for r, row in enumerate(grid):
			for c, cell in enumerate(row):
				score += {
					"|": 2,
					"-": 3,
					"F": 5,
					"7": 7,
					"L": 11,
					"J": 13,
				}.get(cell, 0) * (1 + r + 1000 * c)

		return score

	def find_hamiltonian_cycle(
		self,
		grid,
		final_path_length,
		path,
		final_path_cells,
		unfilled_cells=None,
		trail=None,
		unfilled_trail=None,
		path_cells=None,
	):
		if unfilled_cells is None:
			unfilled_cells = self.find_unfilled_cells(grid)

		if trail is None:
			trail = []

		if unfilled_trail is None:
			unfilled_trail = []

		if path_cells is None:
			path_cells = set(path)

		if not self.path_exists_to_every_unvisited_cell(grid, path, final_path_cells):
			raise ImpossibleGridException

		if len(path) > 1 and path[0] == path[-1]:
			if len(path) == final_path_length + 1:
				return path

			raise ImpossibleGridException

		r, c = path[-1]
		current_pipe = grid[r][c]

		rows = len(grid)
		cols = len(grid[0])

		for nr, nc, direction, opposite, candidates in (
			(r - 1, c, "U", "D", "F|7"),
			(r + 1, c, "D", "U", "L|J"),
			(r, c - 1, "L", "R", "F-L"),
			(r, c + 1, "R", "L", "J7-"),
		):
			if not (0 <= nr < rows and 0 <= nc < cols):
				continue

			if direction not in OPENINGS[current_pipe]:
				continue

			next_cell = (nr, nc)
			next_pipe = grid[nr][nc]

			if next_cell in path_cells and next_cell != path[0]:
				continue

			if next_pipe != ".":
				if opposite not in OPENINGS.get(next_pipe, ()):
					continue

				path.append(next_cell)

				if next_cell != path[0]:
					path_cells.add(next_cell)

				try:
					return self.find_hamiltonian_cycle(
						grid,
						final_path_length,
						path,
						final_path_cells,
						unfilled_cells,
						trail,
						unfilled_trail,
						path_cells,
					)
				except ImpossibleGridException:
					path.pop()

					if next_cell != path[0]:
						path_cells.remove(next_cell)

				continue

			for char in candidates:
				grid_mark = len(trail)
				unfilled_mark = len(unfilled_trail)

				path.append(next_cell)
				path_cells.add(next_cell)

				try:
					self.set_cell(grid, nr, nc, char, trail)

					self.remove_unfilled(
						unfilled_cells,
						next_cell,
						unfilled_trail,
					)

					affected_cells = (
						(nr - 1, nc),
						(nr + 1, nc),
						(nr, nc - 1),
						(nr, nc + 1),
					)

					self.fill_with_certain(
						grid,
						unfilled_cells,
						trail,
						unfilled_trail,
						initial_cells=affected_cells,
					)

					return self.find_hamiltonian_cycle(
						grid,
						final_path_length,
						path,
						final_path_cells,
						unfilled_cells,
						trail,
						unfilled_trail,
						path_cells,
					)

				except ImpossibleGridException:
					path.pop()
					path_cells.remove(next_cell)

					self.rollback(
						grid,
						unfilled_cells,
						trail,
						unfilled_trail,
						grid_mark,
						unfilled_mark,
					)

		raise ImpossibleGridException

	def part_1(self, grid):
		self.fill_with_certain(grid)
		return self.score_grid(grid)

	def part_2(self, grid):
		self.fill_with_certain(grid)
		start = min(self.find_filled_cells(grid))

		sys.setrecursionlimit(len(grid) * len(grid[0]) + 100)

		path = self.find_hamiltonian_cycle(
			grid,
			self.find_final_path_length(grid),
			[start],
			self.find_path_cells(grid)
		)

		path.append(path[1])

		for (pr, pc), (r, c), (nr, nc) in zip(path, path[1:], path[2:]):
			pipe = {
				frozenset({(-1, 0), (1, 0)}): "|",
				frozenset({(0, -1), (0, 1)}): "-",
				frozenset({(-1, 0), (0, 1)}): "L",
				frozenset({(-1, 0), (0, -1)}): "J",
				frozenset({(1, 0), (0, 1)}): "F",
				frozenset({(1, 0), (0, -1)}): "7",
			}[frozenset({(pr - r, pc - c), (nr - r, nc - c)})]

			grid[r][c] = pipe

		return self.score_grid(grid)
