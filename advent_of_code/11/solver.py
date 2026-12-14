import math

import advent


class Solver(advent.Advent):
	def process_data(self, data):
		return data

	def condition_to_function(self, condition_str):
		def f(x):
			_, op, r = condition_str.split()
			if op == "<" and x >= int(r):
				return False
			elif op == ">" and x <= int(r):
				return False
			return True

		return f

	def condition_to_intervals(self, condition_str):
		_, op, r = condition_str.split()
		r = int(r)
		if op == "<":
			return (-math.inf, r - 1), (r, math.inf)
		return (r + 1, math.inf), (-math.inf, r)

	def line_to_function(self, line):
		def f(x):
			_, _, left_operand, op, right_operand = line.split()[:5]
			if "if" in line:
				condition = self.condition_to_function(line.split(" if ")[1])
				if not condition(x):
					return x
			if left_operand == "acc":
				left_operand, right_operand = x, int(right_operand)
			elif right_operand == "acc":
				left_operand, right_operand = int(left_operand), x
			return left_operand + right_operand if op == "+" else left_operand - right_operand

		return f

	def line_inverse(self, line):
		left_operand, op, right_operand = line.split()[2:5]
		return (
			f"acc = acc {op} {-int(right_operand)}"
			if left_operand == "acc"
			else f"acc = {left_operand} {op} acc"
		)

	def merge(self, intervals):
		intervals.sort()
		result = []

		for lo, hi in intervals:
			if result and lo <= result[-1][1] + 1:
				result[-1] = (result[-1][0], max(result[-1][1], hi))
			else:
				result.append((lo, hi))

		return result

	def map_interval(self, f, lo, hi):
		a, b = f(lo), f(hi)
		return (a, b) if a <= b else (b, a)

	def intersect(self, a, b):
		lo, hi = max(a[0], b[0]), min(a[1], b[1])
		return (lo, hi) if lo <= hi else None

	def find_new_intervals(self, intervals, line):
		equation, condition_str = line.split(" if ")
		true_range, false_range = self.condition_to_intervals(condition_str)
		inverse_function = self.line_to_function(self.line_inverse(equation))
		new_intervals = []
		for lo, hi in intervals:
			pre = self.map_interval(inverse_function, lo, hi)
			piece = self.intersect(pre, true_range)
			if piece:
				new_intervals.append(piece)
			piece = self.intersect((lo, hi), false_range)
			if piece:
				new_intervals.append(piece)
		return self.merge(new_intervals)

	def part_1(self, data):
		x = 2026
		for line in data:
			x = self.line_to_function(line)(x)
		return x

	def part_2(self, data):
		intervals = [(2026, 2026)]
		for i, line in enumerate(reversed(data)):
			if "if" not in line:
				f = self.line_to_function(self.line_inverse(line))
				intervals = self.merge(
					[self.map_interval(f, lo, hi) for lo, hi in intervals]
				)
			else:
				intervals = self.find_new_intervals(intervals, line)
		return sum(hi - lo + 1 for lo, hi in intervals)