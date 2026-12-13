import argparse
import sys
from pathlib import Path
from interpreter import Befunge93


def main(argv):
    parser = argparse.ArgumentParser(description="Интерпретатор эзотерического языка Befunge-93")
    parser.add_argument("file", type=Path, help="Путь к исходному файлу")
    parser.add_argument("--max-steps", type=int, default=None,
                        help="Максимальное количество шагов выполнения")
    args = parser.parse_args(argv)

    if not args.file.is_file():
        print(f"Ошибка: файл '{args.file}' не найден", file=sys.stderr)
        return 1

    code = args.file.read_text(encoding="utf-8")
    vm = Befunge93(code, sys.stdin, sys.stdout)

    try:
        vm.run(args.max_steps)
    except (ValueError, IndexError, RuntimeError) as exc:
        print(f"\nОшибка выполнения Befunge: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
