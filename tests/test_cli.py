import cli


def test_cli_runs_file(tmp_path, capsys):
    bf_file = tmp_path / "prog.bf"
    bf_file.write_text("67*.@", encoding="utf-8")

    code = cli.main([str(bf_file)])
    assert code == 0
    assert capsys.readouterr().out == "42 "


def test_cli_missing_file(tmp_path, capsys):
    missing = tmp_path / "missing.bf"
    code = cli.main([str(missing)])
    captured = capsys.readouterr()

    assert code == 1
    assert str(missing) in captured.err


def test_cli_runtime_error(tmp_path, capsys):
    bf_file = tmp_path / "error.bf"
    bf_file.write_text("1 89*8+ 0 p @", encoding="utf-8")
    code = cli.main([str(bf_file)])
    captured = capsys.readouterr()

    assert code == 2
    assert "Ошибка выполнения Befunge:" in captured.err
