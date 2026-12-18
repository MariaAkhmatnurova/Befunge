import random
import sys


class Befunge93:
    WIDTH = 80
    HEIGHT = 25

    def __init__(self, code, stdin, stdout, input_callback=None):
        self.stdin = stdin if stdin is not None else sys.stdin
        self.stdout = stdout if stdout is not None else sys.stdout
        self.input_callback = input_callback
        self.rng = random.Random()

        self.grid = [[ord(" ") for _ in range(self.WIDTH)] for _ in range(self.HEIGHT)]
        self.stack = []
        self.x = 0
        self.y = 0
        self.dx = 1
        self.dy = 0
        self.string_mode = False
        self.halted = False
        self.steps = 0

        if code:
            self.load(code)

    def load(self, code):
        self.grid = [[ord(" ") for _ in range(self.WIDTH)] for _ in range(self.HEIGHT)]
        lines = code.splitlines()
        for y, line in enumerate(lines[: self.HEIGHT]):
            for x, ch in enumerate(line[: self.WIDTH]):
                self.grid[y][x] = ord(ch)

        self.stack.clear()
        self.x = 0
        self.y = 0
        self.dx = 1
        self.dy = 0
        self.string_mode = False
        self.halted = False
        self.steps = 0

    def pop(self):
        return self.stack.pop() if self.stack else 0

    def push(self, value):
        self.stack.append(int(value))

    def advance(self):
        self.x = (self.x + self.dx) % self.WIDTH
        self.y = (self.y + self.dy) % self.HEIGHT

    def read_int(self):
        if self.input_callback:
            self.input_callback()

        chars = []
        while True:
            ch = self.stdin.read(1)
            if not ch:
                break
            if ch.isspace():
                if chars:
                    break
                continue
            if ch in "+-" and not chars:
                chars.append(ch)
            elif ch.isdigit():
                chars.append(ch)
            else:
                if chars:
                    break
                raise ValueError(f"Ожидалось целое число во вводе, получено: {ch!r}")

        if not chars or chars == ["+"] or chars == ["-"]:
            return 0
        return int("".join(chars))

    def read_char(self):
        if self.input_callback:
            self.input_callback()

        ch = self.stdin.read(1)
        return ord(ch) if ch else -1

    def step(self):
        if self.halted:
            return False

        self.steps += 1
        opcode_val = self.grid[self.y][self.x]
        ch = chr(opcode_val) if 0 <= opcode_val <= 0x10FFFF else ""

        if self.string_mode:
            if ch == '"':
                self.string_mode = False
            else:
                self.push(opcode_val)
            self.advance()
            return True

        # Цифры 0-9
        if "0" <= ch <= "9":
            self.push(ord(ch) - ord("0"))

        # Арифметика
        elif ch == "+":
            a, b = self.pop(), self.pop()
            self.push(b + a)
        elif ch == "-":
            a, b = self.pop(), self.pop()
            self.push(b - a)
        elif ch == "*":
            a, b = self.pop(), self.pop()
            self.push(b * a)
        elif ch == "/":
            a, b = self.pop(), self.pop()
            if a == 0:
                self.push(0)
            else:
                self.push(int(b / a))
        elif ch == "%":
            a, b = self.pop(), self.pop()
            if a == 0:
                self.push(0)
            else:
                self.push(b - int(b / a) * a)

        # Логика
        elif ch == "!":
            val = self.pop()
            self.push(1 if val == 0 else 0)
        elif ch == "`":
            a, b = self.pop(), self.pop()
            self.push(1 if b > a else 0)

        # Управление потоком
        elif ch == ">":
            self.dx, self.dy = 1, 0
        elif ch == "<":
            self.dx, self.dy = -1, 0
        elif ch == "^":
            self.dx, self.dy = 0, -1
        elif ch == "v":
            self.dx, self.dy = 0, 1
        elif ch == "?":
            self.dx, self.dy = self.rng.choice([(1, 0), (-1, 0), (0, -1), (0, 1)])

        # Условные ветвления
        elif ch == "_":
            val = self.pop()
            self.dx, self.dy = (1, 0) if val == 0 else (-1, 0)
        elif ch == "|":
            val = self.pop()
            self.dx, self.dy = (0, 1) if val == 0 else (0, -1)

        # Строковый режим
        elif ch == '"':
            self.string_mode = True

        # Действия со стеком
        elif ch == ":":
            val = self.pop()
            self.push(val)
            self.push(val)
        elif ch == "\\":
            a, b = self.pop(), self.pop()
            self.push(a)
            self.push(b)
        elif ch == "$":
            self.pop()

        # Вывод
        elif ch == ".":
            val = self.pop()
            self.stdout.write(f"{val} ")
            self.stdout.flush()
        elif ch == ",":
            val = self.pop()
            self.stdout.write(chr(val & 0xFF))
            self.stdout.flush()

        # Пропуск следующей ячейки
        elif ch == "#":
            self.advance()

        # Модификация поля
        elif ch == "p":
            y, x, v = self.pop(), self.pop(), self.pop()
            if 0 <= x < self.WIDTH and 0 <= y < self.HEIGHT:
                self.grid[y][x] = v
            else:
                raise IndexError(f"Выход за границы поля в инструкции 'p': ({x}, {y})")
        elif ch == "g":
            y, x = self.pop(), self.pop()
            if 0 <= x < self.WIDTH and 0 <= y < self.HEIGHT:
                self.push(self.grid[y][x])
            else:
                self.push(0)

        # Ввод
        elif ch == "&":
            self.push(self.read_int())
        elif ch == "~":
            self.push(self.read_char())

        # Завершение программы
        elif ch == "@":
            self.halted = True
            return False

        self.advance()
        return True

    def run(self, max_steps):
        while not self.halted:
            if max_steps is not None and self.steps >= max_steps:
                raise RuntimeError(f"Выполнение прервано: превышен лимит в {max_steps} шагов")
            self.step()
