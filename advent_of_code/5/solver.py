import advent


class Solver(advent.Advent):
    def button_to_function(self, button):
        if button == "bksp":
            return lambda val: val // 10

        if button == "oct":
            return lambda val: int(oct(val)[2:])

        if "->" in button:
            fr, to = button.split("->")
            return lambda val: int(str(val).replace(fr, to))

        if "/" in button:
            return lambda val: val // int(button[1:])

        if "*" in button:
            return lambda val: val * int(button[1:])

        return lambda val: val * 10 + int(button)

    def process_data(self, data):
        return [self.button_to_function(button[1:-1]) for button in data[0].split()]

    def part_1(self, data):
        seen, stack = set(), [(0, 0)]
        while stack:
            val, presses = stack.pop()
            seen.add(val)
            if presses >= 3:
                continue
            for func in data:
                stack.append((func(val), presses + 1))
        return sum(seen)

    def part_2(self, data):
        seen, stack = set(), [0]
        while stack:
            val = stack.pop()
            if val in seen or val > 9999:
                continue
            seen.add(val)
            for func in data:
                stack.append(func(val))
        return sum(seen)
