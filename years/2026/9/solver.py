from collections import deque

from advent_of_code import advent

OPENINGS = {
	"|": {"U", "D"},
	"-": {"L", "R"},
	"F": {"D", "R"},
	"7": {"D", "L"},
	"L": {"U", "R"},
	"J": {"U", "L"},
}
DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
PIPE_FOR = {
	frozenset("UD"): "|",
	frozenset("LR"): "-",
	frozenset("DR"): "F",
	frozenset("DL"): "7",
	frozenset("UR"): "L",
	frozenset("UL"): "J",
}


class Solver(advent.Advent):
	tests = (
		(1, tuple((f"test_data_1_{i}", f"test_solution_1_{i}") for i in range(1, 4))),
		# part 1 has solutions for all 3 test cases, but part 2 is missing the second test case
		(2, tuple((f"test_data_2_{i}", f"test_solution_2_{i}") for i in range(1, 4) if i != 2)),
	)

	def process_data(self, data):
		return [list(line) for line in data]

	def find_final_path_length(self, grid):
		return sum(cell != "#" for row in grid for cell in row)

	def find_unfilled_cells(self, grid):
		return {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "."}

	def find_path_cells(self, grid):
		return {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell != "#"}

	def find_filled_cells(self, grid):
		yield from (
			(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell not in "#."
		)

	def fill_with_certain(self, grid):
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

		for r, row in enumerate(grid):
			for c, cell in enumerate(row):
				score += {
					"|": 2,
					"-": 3,
					"F": 5,
					"7": 7,
					"L": 11,
					"J": 13,
				}.get(cell, 0) * (1 + r + 1000 * c)

		return score

	def build_cycle_graph(self, grid):
		self.cell_ids = {}
		self.cell_list = []
		for r, row in enumerate(grid):
			for c, ch in enumerate(row):
				if ch != "#":
					self.cell_ids[(r, c)] = len(self.cell_list)
					self.cell_list.append((r, c))
		n = self.cell_count = len(self.cell_list)

		self.edge_ends = []
		self.adjacent = [[] for _ in range(n)]
		for i, (r, c) in enumerate(self.cell_list):
			for dr, dc in ((0, 1), (1, 0)):
				j = self.cell_ids.get((r + dr, c + dc))
				if j is not None:
					e = len(self.edge_ends)
					self.edge_ends.append((i, j))
					self.adjacent[i].append((j, e))
					self.adjacent[j].append((i, e))

		self.edge_state = [0] * len(self.edge_ends)
		self.degree = [0] * n
		self.unknown = [len(a) for a in self.adjacent]
		self.far_end = list(range(n))
		self.frag_size = [1] * n
		self.scratch = [0] * n
		self.undo_log = []
		self.recheck = []
		self.closed = False

		self.apply_clues(grid)

	def apply_clues(self, grid):
		for (r, c), i in self.cell_ids.items():
			if grid[r][c] == ".":
				continue
			for d, (dr, dc) in DIRS.items():
				j = self.cell_ids.get((r + dr, c + dc))
				if j is not None:
					e = next(e for m, e in self.adjacent[i] if m == j)
					(self.set_in if d in OPENINGS[grid[r][c]] else self.set_out)(e)

	def set_out(self, e):
		if self.edge_state[e] != 0:
			return self.edge_state[e] == -1
		u, v = self.edge_ends[e]
		self.edge_state[e] = -1
		self.unknown[u] -= 1
		self.unknown[v] -= 1
		self.undo_log.append((e,))
		self.recheck += (u, v)
		return True

	def set_in(self, e):
		if self.edge_state[e] != 0:
			return self.edge_state[e] == 1
		u, v = self.edge_ends[e]
		deg, end, size = self.degree, self.far_end, self.frag_size
		if deg[u] == 2 or deg[v] == 2:
			return False
		a, b = end[u], end[v]
		closing = a == v
		if closing and size[v] != self.cell_count:
			return False
		self.edge_state[e] = 1
		deg[u] += 1
		deg[v] += 1
		self.unknown[u] -= 1
		self.unknown[v] -= 1
		self.undo_log.append((e,))
		self.recheck += (u, v)
		if closing:
			self.closed = True
			return True
		self.undo_log.append((a, end[a], size[a]))
		self.undo_log.append((b, end[b], size[b]))
		end[a], end[b] = b, a
		size[a] = size[b] = size[a] + size[b]
		if size[a] < self.cell_count:
			for m, e2 in self.adjacent[a]:
				if m == b:
					self.set_out(e2)
		return True

	def undo(self, mark):
		while len(self.undo_log) > mark:
			t = self.undo_log.pop()
			if len(t) == 1:
				e = t[0]
				u, v = self.edge_ends[e]
				self.unknown[u] += 1
				self.unknown[v] += 1
				if self.edge_state[e] == 1:
					self.degree[u] -= 1
					self.degree[v] -= 1
				self.edge_state[e] = 0
			else:
				self.far_end[t[0]], self.frag_size[t[0]] = t[1], t[2]
		self.recheck.clear()
		self.closed = False

	def propagate(self):
		q, state, deg, unk, adj = (
			self.recheck,
			self.edge_state,
			self.degree,
			self.unknown,
			self.adjacent,
		)
		while q:
			x = q.pop()
			if deg[x] > 2 or deg[x] + unk[x] < 2:
				q.clear()
				return False
			if deg[x] == 2:
				for _, e in adj[x]:
					self.set_out(e)
			elif deg[x] + unk[x] == 2:
				for _, e in adj[x]:
					if state[e] == 0 and not self.set_in(e):
						q.clear()
						return False
		return True

	def probe(self):
		todo = set(range(self.cell_count))
		while todo:
			for _, e in self.adjacent[todo.pop()]:
				if self.edge_state[e] != 0:
					continue
				mark = len(self.undo_log)
				ok = self.set_in(e) and self.propagate()
				self.undo(mark)
				if not ok:
					self.set_out(e)
					self.propagate()
					todo.update(
						x for t in self.undo_log[mark:] for x in self.edge_ends[t[0]] if len(t) == 1
					)

	def graph_ok(self):
		deg, end, adj, state, rep = (
			self.degree,
			self.far_end,
			self.adjacent,
			self.edge_state,
			self.scratch,
		)
		active = [x for x in range(self.cell_count) if deg[x] < 2]
		for x in active:
			rep[x] = min(x, end[x])
		g = {}
		for x in active:
			g.setdefault(rep[x], []).extend(rep[m] for m, e in adj[x] if state[e] == 0)

		start = rep[active[0]]
		disc = {start: 1}
		low = {start: 1}
		root_children = 0
		stack = [(start, -1, iter(g[start]))]
		while stack:
			x, p, it = stack[-1]
			for m in it:
				if m == p:
					continue
				if m in disc:
					low[x] = min(low[x], disc[m])
				else:
					disc[m] = low[m] = len(disc) + 1
					stack.append((m, x, iter(g[m])))
					break
			else:
				stack.pop()
				if p != -1:
					low[p] = min(low[p], low[x])
					if p == start:
						root_children += 1
					elif low[x] >= disc[p]:
						return False
		return len(disc) == len(g) and root_children < 2

	def pick_edge(self):
		deg, unk, state = self.degree, self.unknown, self.edge_state
		x = min(
			(y for y in range(self.cell_count) if deg[y] < 2),
			key=lambda y: (deg[y] == 0, unk[y]),
		)
		return min((unk[m], e) for m, e in self.adjacent[x] if state[e] == 0)[1]

	def assume(self, setter, e):
		return setter(e) and self.propagate() and (self.closed or self.graph_ok())

	def find_cycle(self, grid):
		self.build_cycle_graph(grid)
		self.propagate()
		self.probe()
		stack = []  # (trail mark, edge, whether 'out' has been tried)
		ok = True
		while not (ok and self.closed):
			if ok:
				e = self.pick_edge()
				stack.append((len(self.undo_log), e, False))
				ok = self.assume(self.set_in, e)
			else:
				while True:
					mark, e, tried_out = stack.pop()
					self.undo(mark)
					if not tried_out:
						break
				stack.append((mark, e, True))
				ok = self.assume(self.set_out, e)
		return self.cycle_pipes()

	def cycle_pipes(self):
		dirs = [set() for _ in range(self.cell_count)]
		for e, st in enumerate(self.edge_state):
			if st == 1:
				u, v = self.edge_ends[e]
				if self.cell_list[u][0] == self.cell_list[v][0]:
					dirs[u].add("R")
					dirs[v].add("L")
				else:
					dirs[u].add("D")
					dirs[v].add("U")
		return {cell: PIPE_FOR[frozenset(d)] for cell, d in zip(self.cell_list, dirs, strict=False)}

	def part_1(self, grid):
		self.fill_with_certain(grid)
		return self.score_grid(grid)

	def part_2(self, grid):
		for (r, c), pipe in self.find_cycle(grid).items():
			grid[r][c] = pipe
		return self.score_grid(grid)
