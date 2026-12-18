import io
import sys


HELP = """Команды:
  s [n]      выполнить n шагов (по умолчанию 1), пустая строка = s
  c          продолжить до брейкпоинта или завершения
  b [x y]    поставить брейкпоинт, без аргументов - список брейкпоинтов
  d x y      удалить брейкпоинт
  st         показать стек
  g x y      показать значение ячейки поля
  grid       показать поле с указателем
  h          справка
  q          выход"""


class Debugger:
    def __init__(self, vm, max_steps=None, ui_in=None, ui_out=None):
        self.vm = vm
        self.max_steps = max_steps
        self.ui_in = ui_in if ui_in is not None else sys.stdin
        self.ui_out = ui_out if ui_out is not None else sys.stderr
        self.breakpoints = set()

        if self.vm.stdin is self.ui_in:
            self.vm.input_callback = lambda: self.say(
                "Программа ждёт ввод, введите значение:"
            )

        self.original_stdout = vm.stdout
        self.capture = io.StringIO()
        self.output_was_written = False
        vm.stdout = self.capture

    def flush_output(self):
        output = self.capture.getvalue()
        if output:
            self.original_stdout.write(output)
            self.original_stdout.flush()
            self.capture.seek(0)
            self.capture.truncate(0)
            self.output_was_written = True

    def say(self, text=""):
        if self.output_was_written:
            print(file=self.ui_out)
            self.output_was_written = False

        print(text, file=self.ui_out)
        self.ui_out.flush()

    def show(self, value):
        return chr(value) if 32 <= value < 127 else "?"

    def describe(self):
        vm = self.vm
        cell = vm.grid[vm.y][vm.x]
        mode = " [строковый режим]" if vm.string_mode else ""
        return (f"шаг {vm.steps}: ({vm.x},{vm.y}) '{self.show(cell)}' "
                f"направление=({vm.dx},{vm.dy}) стек={vm.stack}{mode}")

    def do_step(self):
        if self.max_steps is not None and self.vm.steps >= self.max_steps:
            raise RuntimeError(f"Выполнение прервано: превышен лимит в {self.max_steps} шагов")
        self.vm.step()
        self.flush_output()

    def run_stepwise(self):
        vm = self.vm
        while not vm.halted:
            self.say(self.describe())
            self.ui_out.write(
                "Нажмите Enter для следующего шага (q — выход): "
            )
            self.ui_out.flush()

            line = self.ui_in.readline()
            if not line or line.strip().lower() in ("q", "quit"):
                return
            self.do_step()
        self.say("Программа завершена")

    def coords(self, args):
        x, y = int(args[0]), int(args[1])
        if not (0 <= x < self.vm.WIDTH and 0 <= y < self.vm.HEIGHT):
            raise ValueError("координаты вне поля")
        return x, y

    def grid(self):
        vm = self.vm
        for y, row in enumerate(vm.grid):
            text = "".join(self.show(v) for v in row).rstrip()
            if text or y == vm.y:
                self.say(f"{y:2} " + text)
            if y == vm.y:
                self.say("   " + " " * vm.x + "^")

    def continue_flow(self):
        vm = self.vm
        while not vm.halted:
            self.do_step()
            if (vm.x, vm.y) in self.breakpoints:
                self.say(f"Брейкпоинт ({vm.x},{vm.y})")
                return

    def run_debugger(self):
        vm = self.vm
        self.say("Отладчик Befunge (h - справка)")
        while True:
            if vm.halted:
                self.say("Программа завершена")
                return

            self.say(self.describe())
            self.ui_out.write("(dbg) ")
            self.ui_out.flush()
            line = self.ui_in.readline()
            if not line:
                return
            parts = line.split()
            cmd, args = (parts[0].lower(), parts[1:]) if parts else ("s", [])

            try:
                if cmd in ("s", "step"):
                    for _ in range(int(args[0]) if args and args[0].isdigit() else 1):
                        if vm.halted:
                            break
                        self.do_step()
                elif cmd in ("c", "continue"):
                    self.continue_flow()
                elif cmd == "b":
                    if args:
                        self.breakpoints.add(self.coords(args))
                    self.say(f"Брейкпоинты: {sorted(self.breakpoints)}")
                elif cmd == "d":
                    self.breakpoints.discard(self.coords(args))
                elif cmd == "st":
                    self.say(f"Стек: {vm.stack}")
                elif cmd == "g":
                    x, y = self.coords(args)
                    v = vm.grid[y][x]
                    self.say(f"({x},{y}) = {v} '{self.show(v)}'")
                elif cmd == "grid":
                    self.grid()
                elif cmd in ("h", "help"):
                    self.say(HELP)
                elif cmd in ("q", "quit"):
                    return
                else:
                    self.say("Неизвестная команда (h - справка)")
            except (IndexError, ValueError) as exc:
                if cmd in ("s", "step", "c", "continue"):
                    raise
                self.say(f"Неверные аргументы: {exc}")