from math import ceil

from advent_of_code import advent


class Solver(advent.Advent):
	def process_data(self, data):
		lines = [line.split(": ")[1] for line in data]
		return [lines[0], int(lines[1]) - 1, int(lines[2])]

	def char_at(self, seed, index):
		starting_seed_length = len(seed)
		if index < starting_seed_length:
			return seed[index]
		normalised_index = index - starting_seed_length
		triangle_index = ceil(((8 * normalised_index + 2) ** 0.5 - 1) / 2)
		next_triangle_number = triangle_index * (triangle_index + 1) // 2
		return self.char_at(seed, triangle_index + next_triangle_number - normalised_index - 2)

	def part_1(self, data):
		seed, password_start, password_length = data
		return "".join(
			self.char_at(seed, i) for i in range(password_start, password_start + password_length)
		)

	def part_2(self, data):
		seed, password_start, password_length = data
		password_start += 100000000000000
		return "".join(
			self.char_at(seed, i) for i in range(password_start, password_start + password_length)
		)
