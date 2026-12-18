import argparse
import sys
from pathlib import Path
import io
from interpreter import Befunge93
from debugger import Debugger


def main(argv=None):
    parser = argparse.ArgumentParser(description="Интерпретатор эзотерического языка Befunge-93")
    parser.add_argument("file", type=Path, help="Путь к исходному файлу")
    parser.add_argument("--max-steps", type=int, default=None,
                        help="Максимальное количество шагов выполнения")
    parser.add_argument("--step", action="store_true",
                        help="Пошаговое исполнение (Enter - шаг, q - выход)")
    parser.add_argument("--debug", action="store_true",
                        help="Интерактивный отладчик")
    parser.add_argument("--input", type=Path, default=None,
                        help="Файл с вводом для программы (преимущественно для --step/--debug")
    args = parser.parse_args(argv)

    if not args.file.is_file():
        print(f"Ошибка: файл '{args.file}' не найден", file=sys.stderr)
        return 1

    code = args.file.read_text(encoding="utf-8")
    stdin = io.StringIO(args.input.read_text(encoding="utf-8")) if args.input else sys.stdin
    vm = Befunge93(code, stdin, sys.stdout)

    try:
        if args.debug:
            Debugger(vm, args.max_steps).run_debugger()
        elif args.step:
            Debugger(vm, args.max_steps).run_stepwise()
        else:
            vm.run(args.max_steps)
    except (ValueError, IndexError, RuntimeError) as exc:
        print(f"\nОшибка выполнения Befunge: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
