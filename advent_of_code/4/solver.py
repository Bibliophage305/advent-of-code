from advent_of_code import advent


class Solver(advent.Advent):
	tests = {
		1: [("test_data_1", "test_solution_1")],
		2: [("test_data_2", "test_solution_2")],
	}

	def shortest_repeating_cell(self, barcode):
		for cell_length in range(1, len(barcode) + 1):
			candidate = [None] * cell_length
			for barcode_index, char in enumerate(barcode):
				if char != "?":
					if (
						candidate[barcode_index % cell_length] is not None
						and candidate[barcode_index % cell_length] != char
					):
						break
					candidate[barcode_index % cell_length] = char
			else:
				return cell_length

	def part_1(self, data):
		return sum(self.shortest_repeating_cell(barcode) for barcode in data)

	def part_2(self, data):
		return self.shortest_repeating_cell("".join(data))
