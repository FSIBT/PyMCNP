import pytest

import pymcnp

DATA = pymcnp.inp.card.data


# Forms MCNP 6.1 and 6.3 accept, checked with ``mcnp6 i``.
@pytest.mark.parametrize(
    'text, kind',
    [
        ('SD4 1 2.5', DATA.Sd),
        ('sd14 (1 2) (3 4)', DATA.Sd),
        ('xs1 99001.00m 9.9e9 xs1.txt 0 1 1 11 0 0 0.0', DATA.Xs),
        ('+f6 1 2 T', DATA.F_3),
        ('+f6:n 1', DATA.F_0),
        ('*f8:p 1', DATA.F_0),
        ('*f5:n 0 0 0 1 ND', DATA.F_1),
        ('de0 1 2', DATA.De),
        ('de5:p 1 2', DATA.De),
        ('df4:p log 1 2', DATA.Df_0),
        ('DF0 IU 2 FAC 1 LOG IC 10', DATA.Df_1),
        ('e4:n 1 2 T', DATA.E),
        ('fm1:p 2.1e7', DATA.Fm),
        ('ft8 cap -1 -1 5010 gate 1 2', DATA.Ft),
        ('ft8 phl 1 6 1 0 geb -0.007 0.08 0', DATA.Ft),
        ('burn time=1 2 omit=1,2,92235,\n     92236 bopt=1.0 24', DATA.Burn),
        ('files 21 dumn1', DATA.Files),
        ('c5 -22.5 1', DATA.C),
        ('fs4 -1 2', DATA.Fs),
        ('nps 1e6', DATA.Nps),
    ],
)
def test_card_round_trips(text, kind) -> None:
    card, remainder = pymcnp.inp.card.Data.from_mcnp(text)
    assert remainder == ''
    assert isinstance(card, kind)
    assert card.to_mcnp() == text


@pytest.mark.parametrize('text', ['sd0 1', '+f4 1', 'c4 -22.5 1'])
def test_card_mcnp_rejects_does_not_parse(text) -> None:
    with pytest.raises(pymcnp.abc.Error):
        pymcnp.inp.card.Data.from_mcnp(text)


def test_built_cards() -> None:
    assert DATA.Sd(suffix=4, d=[1, 2]).to_mcnp() == 'SD4 1 2'
    assert DATA.F_3(suffix=6, s=[1]).to_mcnp() == '+F6 1'
    assert DATA.E(suffix=4, designator=':n', e=[1, 2]).to_mcnp() == 'E4:n 1 2'


def test_sd_expands_shorthand() -> None:
    assert pymcnp.inp.card.Data.from_mcnp('sd4 1 2r')[0].to_mcnp() == 'sd4 1 1 1'


@pytest.mark.parametrize('text', ['1 5 rpp -1 1 -1 1 -1 1', '1 5 rcc 0 0 0 0 0 1 2', '1 -2 px 5', '*2 p 1 0 0 0 1 0 0 0 1'])
def test_surface_transformation_and_periodic(text) -> None:
    card, remainder = pymcnp.inp.card.Surface.from_mcnp(text)
    assert (remainder, card.to_mcnp()) == ('', text)


@pytest.mark.parametrize('text', ['1 0 (1:2)(3:4)-5#6', '1 0 ( -3 -8):\n     # (1 2)', '1 0 -1:-2:&\n  -3'])
def test_geometry_blanks(text) -> None:
    assert pymcnp.inp.card.Cell.from_mcnp(text)[1] == ''


def test_long_runs_of_blanks_in_geometry_are_fast() -> None:
    # Took exponential time in the number of blanks when the pattern for blanks could be split in many ways.
    assert pymcnp.inp.card.Cell.from_mcnp('1 0 -1' + ' ' * 300 + 'foo=1')[1].strip() == 'foo=1'


@pytest.mark.parametrize('name', ['m1', 'xs1'])
def test_multigroup_table_is_not_a_shorthand(name) -> None:
    text = f'{name} 1001.01m 1.0 8016.01m 1.0'
    card, remainder = pymcnp.inp.card.Data.from_mcnp(text)
    assert (remainder, card.to_mcnp()) == ('', text)
    # On other cards, MCNP multiplies.
    assert pymcnp.inp.card.Data.from_mcnp('e4 2 1001.5m')[0].to_mcnp() == 'e4 2 2003.0'


def test_mgopt_is_not_padded() -> None:
    # MCNP rejects jumps on this card.
    assert pymcnp.inp.card.Data.from_mcnp('mgopt f 1')[0].to_mcnp() == 'mgopt f 1'
    with pytest.raises(pymcnp.abc.Error):
        DATA.Mgopt(mcal='F', igm=1, rim=1000)


BASE = 'title\n1 0 -1 imp:n=1\n2 0 1 imp:n=0\n\n1 so 5\n\n'


# Accepted by MCNP 6.1 and 6.3.
@pytest.mark.parametrize(
    'card',
    [
        'e4 1\nc a comment inside the card\n     2',
        'e4 1\n  c\nc\n     2',
        'e4 1 $ x\n     $ only a comment\n     2',
        'e4 1 &  \n 2',
        'e4 1 & $ x\nc a comment\n 2',
        'e4 1 2\n     $ after the last entry\n     $ and again',
    ],
)
def test_lines_without_entries_inside_a_card(card) -> None:
    source = BASE + card + '\nnps 10\n'
    inp, remainder = pymcnp.Inp.from_mcnp(source)
    assert remainder == ''
    assert [list(item.e) for item in inp.data_cards(DATA.E)] == [[1, 2]]
    assert inp.nps == 10
    assert inp.to_mcnp() == source


def test_comment_line_after_the_last_cell() -> None:
    source = BASE.replace('imp:n=0\n', 'imp:n=0 $ x\n     $ y\n') + 'nps 10\n'
    inp, remainder = pymcnp.Inp.from_mcnp(source)
    assert (remainder, inp.to_mcnp()) == ('', source)


def test_empty_title() -> None:
    source = BASE.removeprefix('title') + 'nps 10\n'
    inp, remainder = pymcnp.Inp.from_mcnp(source)
    assert (remainder, inp.to_mcnp()) == ('', source)


def test_vertical_block_with_a_comment() -> None:
    inp, remainder = pymcnp.Inp.from_mcnp(BASE + '#   SI2   SP2   $ spectrum\n     1  0\n     2  1\nnps 10\n')
    assert remainder == ''
    assert 'SI2 1 2 $ spectrum\nSP2 0 1\n' in inp.to_mcnp()
