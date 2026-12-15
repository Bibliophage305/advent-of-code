import math

from advent_of_code import advent


def merge_ranges(ranges):
	merged = []
	for start, stop in sorted(ranges):
		if merged and start <= merged[-1][1]:
			merged[-1] = (merged[-1][0], max(merged[-1][1], stop))
		else:
			merged.append((start, stop))
	return merged


class Solver(advent.Advent):
	def process_data(self, data):
		steps = []
		for line in data:
			expression, _, condition = line[6:].partition(" if ")
			f = eval(f"lambda acc: {expression}")

			# f(acc) = parity*acc + constant, with parity = +/-1
			constant = f(0)
			parity = f(1) - constant

			applies_from, applies_until = -math.inf, math.inf
			if condition:
				_, op, limit = condition.split()
				if op == "<":
					applies_until = int(limit)
				else:
					applies_from = int(limit) + 1
			steps.append((parity, constant, applies_from, applies_until))
		return steps

	def part_1(self, steps):
		acc = 2026
		for parity, constant, applies_from, applies_until in steps:
			if applies_from <= acc < applies_until:
				acc = parity * acc + constant
		return acc

	def part_2(self, steps):
		ranges = [(2026, 2027)]
		for parity, constant, applies_from, applies_until in reversed(steps):
			candidates = []
			for start, stop in ranges:
				first_before, last_before = sorted(
					(parity * (start - constant), parity * (stop - constant - 1)),
				)
				candidates += [
					(start, min(stop, applies_from)),
					(max(first_before, applies_from), min(last_before + 1, applies_until)),
					(max(start, applies_until), stop),
				]
			ranges = merge_ranges(c for c in candidates if c[0] < c[1])
		return sum(stop - start for start, stop in ranges)
