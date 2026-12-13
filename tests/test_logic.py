import io
from interpreter import Befunge93


def run_code(code, stdin_data=""):
    stdin = io.StringIO(stdin_data)
    stdout = io.StringIO()
    vm = Befunge93(code, stdin, stdout)
    vm.run(10_000)
    return stdout.getvalue(), vm


def test_digits_and_stack_underflow():
    out, vm = run_code("0123456789..........+.@")
    assert out == "9 8 7 6 5 4 3 2 1 0 0 "
    assert vm.stack == []


def test_arithmetic_ops():
    out, _ = run_code("53+. 94-. 67*. 54*3/. 54*3%.@")
    assert out == "8 5 42 6 2 "


def test_div_by_zero():
    out, _ = run_code("50/. 50%. 07-3/. 07-3%.@")
    assert out == "0 0 -2 -1 "


def test_logic_and_comparison():
    out, _ = run_code("0!. 5!. 53`. 35`.@")
    assert out == "1 0 1 0 "


def test_stack_manipulation():
    out, _ = run_code("7:.. 12\\.. 123$..@")
    assert out == "7 7 1 2 2 1 "


def test_logic_negation_edge_cases():
    out, _ = run_code("0! 1! 09-! 67*! ....@")
    assert out == "0 0 0 1 "


def test_comparison_equal_and_negative():
    out, _ = run_code("44`. 02-05-`. 05-02-`.@")
    assert out == "0 1 0 "


def test_arithmetic_with_negative_operands():
    out, _ = run_code("03-04-+. 08-03--. 03-04-*.@")
    assert out == "-7 -5 12 "