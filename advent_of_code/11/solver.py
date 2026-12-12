import advent


class Solver(advent.Advent):
	def process_data(self, data):
		return data

	def part_1(self, data):
		x = 2026
		for line in data:
			x = eval(
				"lambda acc: " + " ".join(line.split()[2:]) + (" else acc" if "if" in line else "")
			)(x)
		return x

	def part_2(self, data):
		pass
