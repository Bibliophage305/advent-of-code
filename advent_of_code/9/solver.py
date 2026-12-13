import sys
from collections import deque

import advent


class ImpossibleGridException(Exception):
	pass


class Solver(advent.Advent):
	def process_data(self, data):
		return [list(line) for line in data]

	def find_final_path_length(self, grid):
		final_path_length = 0
		for row in grid:
			for cell in row:
				if cell != "#":
					final_path_length += 1
		return final_path_length

	def find_unfilled_cells(self, grid):
		unfilled_cells = set()
		for r_i, row in enumerate(grid):
			for c_i, cell in enumerate(row):
				if cell == ".":
					unfilled_cells.add((r_i, c_i))
		return unfilled_cells

	def find_filled_cells(self, grid):
		for r_i, row in enumerate(grid):
			for c_i, cell in enumerate(row):
				if cell not in "#.":
					yield (r_i, c_i)

	def fill_with_certain(self, grid, unfilled_cells=None):
		if unfilled_cells is None:
			unfilled_cells = self.find_unfilled_cells(grid)
		to_explore = deque(unfilled_cells)
		while to_explore:
			r_i, c_i = to_explore.popleft()
			if (r_i, c_i) not in unfilled_cells:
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
				unfilled_cells.discard((r_i, c_i))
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
				if r_i > 0 and (r_i - 1, c_i) in unfilled_cells:
					to_explore.append((r_i - 1, c_i))
				if r_i < len(grid) - 1 and (r_i + 1, c_i) in unfilled_cells:
					to_explore.append((r_i + 1, c_i))
				if c_i > 0 and (r_i, c_i - 1) in unfilled_cells:
					to_explore.append((r_i, c_i - 1))
				if c_i < len(grid[0]) - 1 and (r_i, c_i + 1) in unfilled_cells:
					to_explore.append((r_i, c_i + 1))
				continue

			has_up_neighbour = r_i > 0 and grid[r_i - 1][c_i] in ".F7|"
			has_down_neighbour = r_i < len(grid) - 1 and grid[r_i + 1][c_i] in ".LJ|"
			has_left_neighbour = c_i > 0 and grid[r_i][c_i - 1] in ".FL-"
			has_right_neighbour = c_i < len(grid[0]) - 1 and grid[r_i][c_i + 1] in ".J7-"

			if has_up_neighbour + has_down_neighbour + has_left_neighbour + has_right_neighbour < 2:
				raise ImpossibleGridException

			if (
				has_up_neighbour + has_down_neighbour + has_left_neighbour + has_right_neighbour
				== 2
			):
				unfilled_cells.discard((r_i, c_i))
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
				if r_i > 0 and (r_i - 1, c_i) in unfilled_cells:
					to_explore.append((r_i - 1, c_i))
				if r_i < len(grid) - 1 and (r_i + 1, c_i) in unfilled_cells:
					to_explore.append((r_i + 1, c_i))
				if c_i > 0 and (r_i, c_i - 1) in unfilled_cells:
					to_explore.append((r_i, c_i - 1))
				if c_i < len(grid[0]) - 1 and (r_i, c_i + 1) in unfilled_cells:
					to_explore.append((r_i, c_i + 1))

	def score_grid(self, grid):
		score = 0
		for r_i, row in enumerate(grid):
			for c_i, cell in enumerate(row):
				base_cost = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}.get(cell, 0)
				score += base_cost * (1 + r_i + 1000 * c_i)
		return score

	def find_hamiltonian_cycle(self, grid, final_path_length, path, unfilled_cells=None):
		print(f"{len(path)} of {final_path_length}")
		if unfilled_cells is None:
			unfilled_cells = self.find_unfilled_cells(grid)
		unfilled_at_start = unfilled_cells.copy()
		if len(path) > 1 and path[0] == path[-1]:
			if len(path) == final_path_length + 1:
				return path
			raise ImpossibleGridException()
		r_i, c_i = path[-1]
		can_go_up = r_i > 0 and grid[r_i][c_i] in "J|L" and grid[r_i - 1][c_i] in ".F7|"
		can_go_down = (
			r_i < len(grid) - 1 and grid[r_i][c_i] in "F|7" and grid[r_i + 1][c_i] in ".LJ|"
		)
		can_go_left = c_i > 0 and grid[r_i][c_i] in "J-7" and grid[r_i][c_i - 1] in ".FL-"
		can_go_right = (
			c_i < len(grid[0]) - 1 and grid[r_i][c_i] in "L-F" and grid[r_i][c_i + 1] in ".J7-"
		)
		if can_go_up and (len(path) == 1 or (r_i - 1, c_i) != path[-2]):
			path.append((r_i - 1, c_i))
			if grid[r_i - 1][c_i] != ".":
				try:
					return self.find_hamiltonian_cycle(
						grid,
						final_path_length,
						path,
						unfilled_cells=unfilled_cells,
					)
				except ImpossibleGridException:
					pass
			else:
				for char in "F|7":
					new_grid = [line.copy() for line in grid]
					new_grid[r_i - 1][c_i] = char
					try:
						new_unfilled_cells = unfilled_cells - {(r_i - 1, c_i)}
						self.fill_with_certain(new_grid, unfilled_cells=new_unfilled_cells)
						return self.find_hamiltonian_cycle(
							new_grid,
							final_path_length,
							path,
							unfilled_cells=new_unfilled_cells,
						)
					except ImpossibleGridException:
						pass
						# for cell_to_unfill in unfilled_at_start - new_unfilled_cells:
						# 	new_grid[cell_to_unfill[0]][cell_to_unfill[1]] = "."
			path.pop()

		if can_go_down and (len(path) == 1 or (r_i + 1, c_i) != path[-2]):
			path.append((r_i + 1, c_i))
			if grid[r_i + 1][c_i] != ".":
				try:
					return self.find_hamiltonian_cycle(
						grid,
						final_path_length,
						path,
						unfilled_cells=unfilled_cells,
					)
				except ImpossibleGridException:
					pass
			else:
				for char in "L|J":
					new_grid = [line.copy() for line in grid]
					new_grid[r_i + 1][c_i] = char
					try:
						new_unfilled_cells = unfilled_cells - {(r_i + 1, c_i)}
						self.fill_with_certain(new_grid, unfilled_cells=new_unfilled_cells)
						return self.find_hamiltonian_cycle(
							new_grid,
							final_path_length,
							path,
							unfilled_cells=new_unfilled_cells,
						)
					except ImpossibleGridException:
						pass
			path.pop()

		if can_go_left and (len(path) == 1 or (r_i, c_i - 1) != path[-2]):
			path.append((r_i, c_i - 1))
			if grid[r_i][c_i - 1] != ".":
				try:
					return self.find_hamiltonian_cycle(
						grid,
						final_path_length,
						path,
						unfilled_cells=unfilled_cells,
					)
				except ImpossibleGridException:
					pass
			else:
				for char in "F-L":
					new_grid = [line.copy() for line in grid]
					new_grid[r_i][c_i - 1] = char
					try:
						new_unfilled_cells = unfilled_cells - {(r_i, c_i - 1)}
						self.fill_with_certain(new_grid, unfilled_cells=new_unfilled_cells)
						return self.find_hamiltonian_cycle(
							new_grid,
							final_path_length,
							path,
							unfilled_cells=new_unfilled_cells,
						)
					except ImpossibleGridException:
						pass
			path.pop()

		if can_go_right and (len(path) == 1 or (r_i, c_i + 1) != path[-2]):
			path.append((r_i, c_i + 1))
			if grid[r_i][c_i + 1] != ".":
				try:
					return self.find_hamiltonian_cycle(
						grid,
						final_path_length,
						path,
						unfilled_cells=unfilled_cells,
					)
				except ImpossibleGridException:
					pass
			else:
				for char in "J7-":
					new_grid = [line.copy() for line in grid]
					new_grid[r_i][c_i + 1] = char
					try:
						new_unfilled_cells = unfilled_cells - {(r_i, c_i + 1)}
						self.fill_with_certain(new_grid, unfilled_cells=new_unfilled_cells)
						return self.find_hamiltonian_cycle(
							new_grid,
							final_path_length,
							path,
							unfilled_cells=new_unfilled_cells,
						)
					except ImpossibleGridException:
						pass
			path.pop()

		raise ImpossibleGridException()

	def part_1(self, grid):
		self.fill_with_certain(grid)
		print(*map("".join, grid), sep="\n")
		return self.score_grid(grid)

	def part_2(self, grid):
		self.fill_with_certain(grid)
		start = min(self.find_filled_cells(grid))
		sys.setrecursionlimit(len(grid) * len(grid[0]) + 10)

		path = self.find_hamiltonian_cycle(grid, self.find_final_path_length(grid), [start])
		path += [path[1]]

		for (prev_r, prev_c), (r, c), (next_r, next_c) in zip(path, path[1:], path[2:]):
			dirs = [
				{(1, 0): "down", (-1, 0): "up", (0, 1): "right", (0, -1): "left"}[vector]
				for vector in [(prev_r - r, prev_c - c), (next_r - r, next_c - c)]
			]

			grid[r][c] = {
				("down", "up"): "|",
				("left", "right"): "-",
				("right", "up"): "L",
				("left", "up"): "J",
				("down", "right"): "F",
				("down", "left"): "7",
			}[tuple(sorted(dirs))]

		return self.score_grid(grid)
