import pathlib

import pytest

import pymcnp
from pymcnp import _target
from pymcnp._cli import lsp
from pymcnp._cli import main

M1 = 'm1 ' + ' '.join(['1001 0.12345678'] * 6)
INP = f'title\n1 0 -1 imp:n=1\n2 0 1 imp:n=0\n\n1 so 5\n\n{M1}\nnps 10\n'
DOSE = 'title\n1 0 -1 imp:n=1\n2 0 1 imp:n=0\n\n1 so 5\n\nf5:n 0 0 2 0\ndf5 iu=2\n     ic=10\nnps 10\n'


@pytest.fixture
def path(tmp_path: pathlib.Path) -> pathlib.Path:
    path = tmp_path / 'inputs' / 'a.inp'
    path.parent.mkdir()
    path.write_text(INP)
    return path


def run(monkeypatch: pytest.MonkeyPatch, *args: object) -> int:
    monkeypatch.setattr('sys.argv', ['pymcnp', *map(str, args)])
    try:
        main.main()
    except SystemExit as err:
        return int(err.code or 0)
    return 0


def test_width_depends_on_the_version(path: pathlib.Path) -> None:
    assert 80 < len(M1) <= 128
    assert [problem.line for problem in pymcnp.Check(path).problems()] == [7]
    assert pymcnp.Check(path, target_version='6.1').problems()[0].message == f'Line exceeds 80 characters maximum length ({len(M1)} columns).'
    assert pymcnp.Check(path, target_version='6.3').problems() == []

    inp = pymcnp.Inp.from_mcnp(INP)[0]
    assert max(map(len, inp.to_mcnp().split('\n'))) <= 80
    assert inp.to_mcnp('6.3') == INP


def test_wraps_at_128_columns_for_mcnp_63(path: pathlib.Path) -> None:
    path.write_text(INP.replace(M1, M1 + M1[2:]))
    output = path.with_name('b.inp')

    assert pymcnp.Check(path, target_version='6.3').fix(output) == []
    assert 80 < max(map(len, output.read_text().split('\n'))) <= 128


def test_builtin_dose_factors_are_an_error_for_mcnp_63(path: pathlib.Path) -> None:
    path.write_text(DOSE)

    assert pymcnp.Check(path).problems() == []
    (problem,) = pymcnp.Check(path, target_version='6.3').problems()
    assert (problem.line, problem.kind) == (9, 'error')
    assert 'ic=10' in problem.message

    path.write_text(DOSE.replace('ic=10', 'ic=99'))
    assert pymcnp.Check(path, target_version='6.3').problems() == []


def test_pyproject(path: pathlib.Path) -> None:
    root = path.parent.parent / 'pyproject.toml'
    root.write_text('[tool.pymcnp]\ntarget-version = "6.3"\n')
    assert pymcnp.Check(path).problems() == []
    assert len(pymcnp.Check(path, target_version='6.1').problems()) == 1

    # A closer file without a table for PyMCNP does not hide it; one with a table does.
    closer = path.parent / 'pyproject.toml'
    closer.write_text('[project]\nname = "a"\n')
    assert _target.configured(path) == '6.3'
    closer.write_text('[tool.pymcnp]\n')
    assert _target.configured(path) == '6.1'


@pytest.mark.parametrize('config', ['[tool.pymcnp]\ntarget-version = "7"\n', '[tool.pymcnp]\ntarget-version = 6.3\n', '[tool.pymcnp]\ntarget-version = ["6.3"]\n', '[tool\n'])
def test_bad_pyproject(path: pathlib.Path, config: str, monkeypatch: pytest.MonkeyPatch) -> None:
    (path.parent / 'pyproject.toml').write_text(config)

    with pytest.raises(pymcnp.abc.Error, match='pyproject.toml'):
        pymcnp.Check(path)
    assert run(monkeypatch, 'check', path) == 2
    assert run(monkeypatch, 'check', '--target-version=6.1', path) == 1


def test_command_line(path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    assert run(monkeypatch, 'check', path) == 1
    assert run(monkeypatch, 'check', '--target-version=6.3', path) == 0
    assert run(monkeypatch, 'check', '--target-version=6.3', '--fix', path) == 0
    assert path.read_text() == INP
    assert run(monkeypatch, 'check', '--target-version=6.2', path) == 2
    assert run(monkeypatch, 'lsp', '--target-version=6.2') == 2

    capsys.readouterr()
    path.write_text(DOSE)
    assert run(monkeypatch, 'check', '--target-version=6.3', '--fix', path) == 1
    captured = capsys.readouterr()
    assert 'dose factors' in captured.out + captured.err
    assert 'cannot shorten' not in captured.out + captured.err


def test_language_server(path: pathlib.Path) -> None:
    assert len(lsp.card_diagnostics(INP)) == 1
    assert lsp.card_diagnostics(INP, '6.3') == []
    assert lsp.formatted(INP, '6.3') == INP
    (found,) = lsp.card_diagnostics(DOSE, '6.3')
    assert found['range']['start'] == {'line': 8, 'character': 5}

    (path.parent / 'pyproject.toml').write_text('[tool.pymcnp]\ntarget-version = "6.3"\n')
    assert lsp._version(path.as_uri()) == '6.3'
    assert lsp._version('untitled:Untitled-1') == '6.1'
