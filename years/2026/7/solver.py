import numpy as np

from advent_of_code import advent


class Solver(advent.Advent):
	def process_data(self, data):
		x_equations, v_x, y_equations, v_y, symbols = [], [], [], [], set()
		for line in data:
			if " at " in line:
				point, coord = line.split(" is at ")
				x, y = map(int, coord.split(","))
				x_equations.append({point: 1})
				v_x.append(x)
				y_equations.append({point: 1})
				v_y.append(y)
				symbols.add(point)
			elif " from " in line:
				to_point, temp = line.split(" is ")
				vector, from_point = temp.split(" from ")
				x, y = map(int, vector.split(","))
				x_equations.append({to_point: 1, from_point: -1})
				v_x.append(x)
				y_equations.append({to_point: 1, from_point: -1})
				v_y.append(y)
				symbols.add(to_point)
				symbols.add(from_point)
			elif " between " in line:
				middle_point, temp = line.split(" is between ")
				boundary_1, boundary_2 = temp.split(" and ")
				x_equations.append({middle_point: 2, boundary_1: -1, boundary_2: -1})
				v_x.append(0)
				y_equations.append({middle_point: 2, boundary_1: -1, boundary_2: -1})
				v_y.append(0)
				symbols.add(middle_point)
				symbols.add(boundary_1)
				symbols.add(boundary_2)

		symbols = sorted(symbols)

		return {
			symbol: (int(round(x)), int(round(y)))
			for symbol, x, y in zip(
				symbols,
				np.linalg.lstsq(
					np.array(
						[
							[equation.get(symbol, 0) for symbol in symbols]
							for equation in x_equations
						]
					),
					np.array(v_x),
				)[0],
				np.linalg.lstsq(
					np.array(
						[
							[equation.get(symbol, 0) for symbol in symbols]
							for equation in y_equations
						]
					),
					np.array(v_y),
				)[0],
				strict=False,
			)
		}

	def part_1(self, locations):
		return f"{locations['SHOVEL'][0]},{locations['SHOVEL'][1]}"

	def part_2(self, locations):
		if len(locations) < 10:
			return "DUMMY"
		return f"{locations['X'][0]},{locations['X'][1]}"
