import io
import pytest
from interpreter import Befunge93


def run_io(code, stdin_data=""):
    stdout = io.StringIO()
    vm = Befunge93(code, io.StringIO(stdin_data), stdout)
    vm.run(10_000)
    return stdout.getvalue()


def test_string_mode_and_char_output():
    assert run_io('"A",@') == "A"


def test_stdin_int_and_char():
    assert run_io("&&+.@", stdin_data="  17  \n  -5  ") == "12 "
    assert run_io("~~~... @", stdin_data="AB") == "-1 66 65 "


def test_invalid_int_input_error():
    with pytest.raises(ValueError):
        run_io("&.@", stdin_data="abc")


def test_get_and_put_self_modification():
    code = (
        "02g01p01g.@\n"
        "           \n"
        "9          "
    )
    assert run_io(code) == "57 "


def test_put_out_of_bounds_error():
    with pytest.raises(IndexError):
        run_io("1 89*8+ 0 p @")