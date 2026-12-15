from collections import Counter

from advent_of_code import advent


class Solver(advent.Advent):
	def process_data(self, data):
		return [int(i[0]) for i in Counter(data).most_common()]

	def part_1(self, data):
		return data[0] * data[1] * data[2]

	def part_2(self, data):
		return data[-3] * data[-2] * data[-1]
