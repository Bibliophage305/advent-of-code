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

	def part_1(self, data):
		x = 2026
		for line in data:
			x = self.line_to_function(line)(x)
		return x

	def part_2(self, data):
		x = {2026}
		for i, line in enumerate(reversed(data)):
			print(f"{i}/{len(data)}, {len(x)}")
			if "if" not in line:
				x = set(map(self.line_to_function(self.line_inverse(line)), x))
			else:
				new_values = set()
				equation, condition_str = line.split(" if ")
				condition = self.condition_to_function(condition_str)
				inverse_function = self.line_to_function(self.line_inverse(equation))
				for a in x:
					inverse_if_condition = inverse_function(a)
					if condition(inverse_if_condition):
						new_values.add(inverse_if_condition)
					if not condition(a):
						new_values.add(a)
				x = new_values
		return len(x)
