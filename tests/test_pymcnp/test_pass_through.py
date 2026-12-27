import copy
import pathlib
import warnings

import pytest

import pymcnp
from pymcnp._cli import main


UNKNOWN = 'xyzzy 1\t3r foo=2J  $ a comment'
SOURCE = f'title\n1 1 -1.0 -1 imp:n=1\n2 0 1 imp:n=0\n\n1 so 5\n\nmode n\nm1 1001 1\nsdef erg=d1\nsi1 0 3i 4\nf4:n 1\n{UNKNOWN}\nc inside the card\n      bar 5\nnps 10\n'


def read(source: str = SOURCE) -> pymcnp.Inp:
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        inp, remainder = pymcnp.Inp.from_mcnp(source, pass_through=True)
    assert remainder == ''
    return inp


def passed(inp: pymcnp.Inp) -> list[str]:
    return [card.text for card in inp.data_cards(pymcnp.inp.card.PassThrough)]


def test_strict_is_the_default() -> None:
    inp, remainder = pymcnp.Inp.from_mcnp(SOURCE)
    assert remainder.startswith('xyzzy')
    assert passed(inp) == []


def test_card_is_copied_unchanged_and_the_others_are_parsed() -> None:
    inp = read()
    text = f'{UNKNOWN}\nc inside the card\n      bar 5'
    assert passed(inp) == [text]
    assert inp.nps == 10
    assert inp.to_mcnp() == SOURCE.replace('si1 0 3i 4', 'si1 0 1 2 3 4')
    assert read(inp.to_mcnp()) == inp


def test_each_card_gives_a_warning_with_its_line() -> None:
    with pytest.warns(pymcnp.abc.Warning, match=r'Line 12: PyMCNP cannot parse this card and copies it unchanged: xyzzy') as caught:
        pymcnp.Inp.from_mcnp(SOURCE, pass_through=True)
    assert len(caught) == 1


def test_wide_line_is_not_wrapped() -> None:
    wide = 'xyzzy ' + ' '.join(map(str, range(50)))
    with pytest.warns(pymcnp.abc.Warning):
        inp, _ = pymcnp.Inp.from_mcnp(SOURCE.replace(UNKNOWN, wide), pass_through=True)
    assert f'\n{wide}\n' in inp.to_mcnp()


def test_vertical_block_that_does_not_parse_is_one_card() -> None:
    block = '#   aa1  bb2\n     1  2r\n     2  3'
    assert passed(read(SOURCE.replace('nps 10', f'{block}\nnps 10')))[1:] == [block]


@pytest.mark.parametrize('source', [SOURCE.replace('1 so 5', '1 so 5 7 8 9'), SOURCE.replace('imp:n=0', 'imp:n=0 foo=3')])
def test_cell_and_surface_cards_must_parse(source) -> None:
    with pytest.raises(pymcnp.abc.Error, match='only data cards can be passed through'):
        pymcnp.Inp.from_mcnp(source, pass_through=True)


def test_values_can_be_changed_and_scanned() -> None:
    inp = read()
    for radius, clone in zip((6, 7), inp.scan(**{'surfaces[1].r': [6, 7]})):
        assert f'1 so {radius}\n' in clone.to_mcnp()
        assert passed(clone) == passed(inp)


def test_cards_that_keep_the_numbering_can_be_added() -> None:
    inp = read()
    inp.surfaces.append('2 so 9')
    inp.data.append('f14:n 1')
    assert 'f14:n 1' in inp.to_mcnp()


@pytest.mark.parametrize(
    'change, message',
    [
        (lambda inp: setattr(inp.surface_cards(1)[0], 'j', 9), 'surface 1'),
        (lambda inp: setattr(inp.cell_cards()[0], 'j', 9), 'cells added, removed, renumbered or reordered'),
        (lambda inp: inp.cells.append('3 0 1'), 'cells added, removed, renumbered or reordered'),
        (lambda inp: inp.cells.reverse(), 'cells added, removed, renumbered or reordered'),
        (lambda inp: setattr(inp.data_cards(pymcnp.inp.card.data.M)[0], 'suffix', 2), 'material 1'),
        (lambda inp: setattr(inp.data_cards(pymcnp.inp.card.data.F)[0], 'suffix', 14), 'tally 4'),
        (lambda inp: setattr(inp.data_cards(pymcnp.inp.card.data.Si)[0], 'suffix', 2), 'distribution 1'),
    ],
)
def test_changed_numbering_is_not_written(change, message, tmp_path) -> None:
    for inp in (read(), copy.deepcopy(read())):
        change(inp)
        with pytest.raises(pymcnp.abc.Error, match=message):
            inp.to_file(tmp_path / 'out.inp')
        assert not (tmp_path / 'out.inp').exists()


def test_numbering_may_change_without_pass_through_cards() -> None:
    inp = read(SOURCE.replace('xyzzy 1\t3r foo=2J', 'print').replace('      bar 5\n', ''))
    inp.surface_cards(1)[0].j = 9
    assert '9 so 5' in inp.to_mcnp()


def test_parser_never_falls_back_to_a_pass_through_card() -> None:
    with pytest.raises(pymcnp.abc.Error):
        pymcnp.inp.card.Data.from_mcnp('xyzzy 1')
    assert pymcnp.inp.card.PassThrough.from_mcnp('xyzzy 1 2r\n\nx') == (pymcnp.inp.card.PassThrough(text='xyzzy 1 2r'), '\n\nx')
    with pytest.raises(pymcnp.abc.Error):
        pymcnp.inp.card.PassThrough.from_mcnp('\n')


def test_from_file(tmp_path: pathlib.Path) -> None:
    path = tmp_path / 'a.inp'
    path.write_text(SOURCE)
    with pytest.warns(pymcnp.abc.Warning):
        assert pymcnp.Inp.from_file(path, pass_through=True) == (read(), '')
    with pytest.raises(pymcnp.abc.Error, match='File not found'):
        pymcnp.Inp.from_file(tmp_path / 'none.inp', pass_through=True)


def test_check(tmp_path: pathlib.Path) -> None:
    path = tmp_path / 'a.inp'
    path.write_text(SOURCE)
    assert [(problem.line, problem.kind) for problem in pymcnp.Check(path).problems()] == [(12, 'warning')]
    assert 'pass_through=True' in pymcnp.Check(path).problems()[0].message
    with pytest.raises(pymcnp.abc.Error, match='File not rewritten'):
        pymcnp.Check(path).fix()
    check = pymcnp.Check(path, pass_through=True)
    assert [(problem.line, problem.kind) for problem in check.problems()] == [(12, 'pass-through')]
    assert '+si1 0 1 2 3 4' in list(check.check())
    assert [problem.kind for problem in check.fix()] == ['pass-through']
    assert path.read_text() == read().to_mcnp()


def test_cli(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / 'a.inp'
    path.write_text(SOURCE)

    monkeypatch.setattr('sys.argv', ['pymcnp', 'check', str(path)])
    with pytest.raises(SystemExit) as exit:
        main.main()
    assert exit.value.code == 3
    assert '--pass-through' in capsys.readouterr().out

    monkeypatch.setattr('sys.argv', ['pymcnp', 'check', '--fix', '--pass-through', str(path)])
    main.main()
    out = capsys.readouterr().out
    assert 'Line 12' in out and 'Done!' in out
    assert path.read_text() == read().to_mcnp()
