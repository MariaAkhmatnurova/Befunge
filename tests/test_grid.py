import io
from interpreter import Befunge93


def run_flow(code):
    stdout = io.StringIO()
    vm = Befunge93(code, io.StringIO(), stdout)
    vm.run(10_000)
    return stdout.getvalue()


def test_2d_directions_and_bridge():
    code = "9#1.@\n"
    assert run_flow(code) == "9 "


def test_horizontal_and_vertical_if():
    assert run_flow("0_5.@") == "5 "
    assert run_flow("v\n0\n|\n7\n.\n@") == "7 "


def test_corner_turns_2d():
    code = (
        ">v  \n"
        " 3  \n"
        " >.@\n"
        "    "
    )
    assert run_flow(code) == "3 "


def test_toroidal_wrap():
    out_h = run_flow("<" + " " * 76 + "@.5")
    lines_v = ["^"] + [" "] * 21 + ["@", ".", "9"]
    out_v = run_flow("\n".join(lines_v))
    assert out_h == "5 "
    assert out_v == "9 "
