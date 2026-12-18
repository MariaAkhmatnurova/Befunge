import io
import cli
from interpreter import Befunge93
from debugger import Debugger
import pytest


def run_code(code, commands, max_steps=None):
    out, ui = io.StringIO(), io.StringIO()
    vm = Befunge93(code, io.StringIO(), out)
    dbg = Debugger(vm, max_steps, io.StringIO(commands), ui)
    return vm, dbg, out, ui


def test_stepwise_runs_to_end():
    vm, dbg, out, ui = run_code("67*.@", "\n" * 10)
    dbg.run_stepwise()
    assert out.getvalue() == "42 "
    assert vm.halted
    assert "Программа завершена" in ui.getvalue()


def test_stepwise_quit():
    vm, dbg, out, _ = run_code("67*.@", "\nq\n")
    dbg.run_stepwise()
    assert not vm.halted
    assert vm.steps == 1


def test_debugger_step_and_stack():
    vm, dbg, _, ui = run_code("67*.@", "s 3\nst\nq\n")
    dbg.run_debugger()
    assert vm.stack == [42]
    assert "Стек: [42]" in ui.getvalue()


def test_debugger_breakpoint_continue():
    vm, dbg, out, ui = run_code("67*.@", "b 3 0\nc\nc\nq\n")
    dbg.run_debugger()
    assert "Брейкпоинт (3,0)" in ui.getvalue()
    assert out.getvalue() == "42 "


def test_debugger_get_delete_and_bad_args():
    vm, dbg, _, ui = run_code("67*.@", "g 0 0\nb 1 1\nd 1 1\nb 99 99\nfoo\nq\n")
    dbg.run_debugger()
    text = ui.getvalue()
    assert "(0,0) = 54 '6'" in text
    assert dbg.breakpoints == set()
    assert "Неверные аргументы" in text
    assert "Неизвестная команда" in text


def test_debugger_max_steps_error():
    vm, dbg, _, _ = run_code(">v\n^<", "c\n", max_steps=5)
    with pytest.raises(RuntimeError):
        dbg.run_debugger()


def test_cli_step_with_input_file(tmp_path, monkeypatch, capsys):
    bf = tmp_path / "p.bf"
    bf.write_text("&.@", encoding="utf-8")
    inp = tmp_path / "in.txt"
    inp.write_text("7", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", io.StringIO("\n\n\n\n"))
    assert cli.main([str(bf), "--step", "--input", str(inp)]) == 0
    cap = capsys.readouterr()
    assert cap.out == "7 "
    assert "шаг 0" in cap.err


def test_cli_debug_flag(tmp_path, monkeypatch, capsys):
    bf = tmp_path / "p.bf"
    bf.write_text("67*.@", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", io.StringIO("c\n"))
    assert cli.main([str(bf), "--debug"]) == 0
    assert capsys.readouterr().out == "42 "
