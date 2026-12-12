import advent


class Solver(advent.Advent):
    def process_data(self, data):
        return data

    def part_1(self, data):
        instructions = []
        for line in data:
            if "if" in line:
                line += " else acc"
            instructions.append(eval("lambda acc: " + " ".join(line.split()[2:])))
        x = 2026
        for instr in instructions:
            x = instr(x)
        return x

    def part_2(self, data):
        pass
