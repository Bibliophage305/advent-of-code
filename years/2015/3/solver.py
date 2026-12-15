from advent_of_code import advent


class Solver(advent.Advent):
	tests = (
		(1, tuple((f"test_data_1_{i}", f"test_solution_1_{i}") for i in range(1, 4))),
		(2, tuple((f"test_data_2_{i}", f"test_solution_2_{i}") for i in range(1, 4))),
	)

	def process_data(self, data):
		return data[0]

	def part_1(self, data):
		x, y = 0, 0
		seen = {(x, y)}
		for move in data:
			if move == "^":
				y += 1
			elif move == "v":
				y -= 1
			elif move == ">":
				x += 1
			elif move == "<":
				x -= 1
			seen.add((x, y))

		return len(seen)

	def part_2(self, data):
		x, y = 0, 0
		seen = {(x, y)}
		robo_x, robo_y = 0, 0
		for i, move in enumerate(data):
			if i % 2 == 0:
				if move == "^":
					y += 1
				elif move == "v":
					y -= 1
				elif move == ">":
					x += 1
				elif move == "<":
					x -= 1
				seen.add((x, y))
			else:
				if move == "^":
					robo_y += 1
				elif move == "v":
					robo_y -= 1
				elif move == ">":
					robo_x += 1
				elif move == "<":
					robo_x -= 1
				seen.add((robo_x, robo_y))

		return len(seen)
