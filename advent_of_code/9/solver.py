import advent


class ImpossibleGridException(Exception):
	pass


class Solver(advent.Advent):
	def process_data(self, data):
		return [list(line) for line in data]

	def fill_with_certain(self, grid):
		grid = [line.copy() for line in grid]
		new_added = True
		while new_added:
			new_added = False
			for r_i, row in enumerate(grid):
				for c_i, cell in enumerate(row):
					if cell != ".":
						continue

					needs_up_neighbour = r_i > 0 and grid[r_i - 1][c_i] in "F7|"
					needs_down_neighbour = r_i < len(grid) - 1 and grid[r_i + 1][c_i] in "LJ|"
					needs_left_neighbour = c_i > 0 and grid[r_i][c_i - 1] in "FL-"
					needs_right_neighbour = c_i < len(grid[0]) - 1 and grid[r_i][c_i + 1] in "J7-"

					if (
						needs_up_neighbour
						+ needs_down_neighbour
						+ needs_left_neighbour
						+ needs_right_neighbour
						> 2
					):
						raise ImpossibleGridException

					if (
						needs_up_neighbour
						+ needs_down_neighbour
						+ needs_left_neighbour
						+ needs_right_neighbour
						== 2
					):
						new_added = True
						grid[r_i][c_i] = {
							(True, True, False, False): "|",
							(True, False, True, False): "J",
							(True, False, False, True): "L",
							(False, True, True, False): "7",
							(False, True, False, True): "F",
							(False, False, True, True): "-",
						}[
							(
								needs_up_neighbour,
								needs_down_neighbour,
								needs_left_neighbour,
								needs_right_neighbour,
							)
						]
						continue

					has_up_neighbour = r_i > 0 and grid[r_i - 1][c_i] in ".F7|"
					has_down_neighbour = r_i < len(grid) - 1 and grid[r_i + 1][c_i] in ".LJ|"
					has_left_neighbour = c_i > 0 and grid[r_i][c_i - 1] in ".FL-"
					has_right_neighbour = c_i < len(grid[0]) - 1 and grid[r_i][c_i + 1] in ".J7-"

					if (
						has_up_neighbour
						+ has_down_neighbour
						+ has_left_neighbour
						+ has_right_neighbour
						< 2
					):
						raise ImpossibleGridException

					if (
						has_up_neighbour
						+ has_down_neighbour
						+ has_left_neighbour
						+ has_right_neighbour
						== 2
					):
						new_added = True
						grid[r_i][c_i] = {
							(True, True, False, False): "|",
							(True, False, True, False): "J",
							(True, False, False, True): "L",
							(False, True, True, False): "7",
							(False, True, False, True): "F",
							(False, False, True, True): "-",
						}[
							(
								has_up_neighbour,
								has_down_neighbour,
								has_left_neighbour,
								has_right_neighbour,
							)
						]
		return grid

	def score_grid(self, grid):
		score = 0
		for r_i, row in enumerate(grid):
			for c_i, cell in enumerate(row):
				base_cost = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}.get(cell, 0)
				score += base_cost * (1 + r_i + 1000 * c_i)
		return score

	def legal_guesses(self, grid):
		for r_i, row in enumerate(grid):
			for c_i, cell in enumerate(row):
				if cell == ".":
					guesses = []

					has_up_neighbour = r_i > 0 and grid[r_i - 1][c_i] in ".F7|"
					has_down_neighbour = r_i < len(grid) - 1 and grid[r_i + 1][c_i] in ".LJ|"
					has_left_neighbour = c_i > 0 and grid[r_i][c_i - 1] in ".FL-"
					has_right_neighbour = c_i < len(grid[0]) - 1 and grid[r_i][c_i + 1] in ".J7-"

					if has_up_neighbour and has_down_neighbour:
						guesses.append("|")

					if has_up_neighbour and has_left_neighbour:
						guesses.append("J")

					if has_up_neighbour and has_right_neighbour:
						guesses.append("L")

					if has_down_neighbour and has_left_neighbour:
						guesses.append("7")

					if has_down_neighbour and has_right_neighbour:
						guesses.append("F")

					if has_left_neighbour and has_right_neighbour:
						guesses.append("-")

					for guess in guesses:
						new_grid = [line.copy() for line in grid]
						new_grid[r_i][c_i] = guess
						yield new_grid

	def has_path(self, grid):
		for r_i, row in enumerate(grid):
			for c_i, cell in enumerate(row):
				if cell != "#":
					break
		path = [(r_i, c_i)]
		while True:
			r_i, c_i = path[-1]
			if len(path) > 1 and (r_i, c_i) == path[0]:
				break
			neighbours = {
				"|": [(r_i - 1, c_i), (r_i + 1, c_i)],
				"J": [(r_i - 1, c_i), (r_i, c_i - 1)],
				"L": [(r_i - 1, c_i), (r_i, c_i + 1)],
				"7": [(r_i + 1, c_i), (r_i, c_i - 1)],
				"F": [(r_i + 1, c_i), (r_i, c_i + 1)],
				"-": [(r_i, c_i - 1), (r_i, c_i + 1)],
			}[grid[r_i][c_i]]
			if len(path) == 1:
				path.append(neighbours[0])
				continue
			for neighbour in neighbours:
				if neighbour != path[-2]:
					path.append(neighbour)
					break
		full_path_length = sum(c != "#" for row in grid for c in row)
		return full_path_length == len(path) - 1

	def part_1(self, grid):
		grid = self.fill_with_certain(grid)
		return self.score_grid(grid)

	def part_2(self, grid):
		stack = [grid]
		while True:
			grid = stack.pop()
			try:
				grid = self.fill_with_certain(grid)
			except ImpossibleGridException:
				continue
			if not any("." in row for row in grid) and self.has_path(grid):
				return self.score_grid(grid)
			for new_grid in self.legal_guesses(grid):
				stack.append(new_grid)
