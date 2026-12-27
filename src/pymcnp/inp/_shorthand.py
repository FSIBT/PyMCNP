__lazy_modules__ = ['numpy']

import re

import numpy


# One shorthand entry, with parentheses that may close behind it, e.g., ``3R``, ``R``, ``2I``, ``5ILOG``, ``4J``, ``1.5M``.
_REGEX_SHORTHAND = re.compile(r'(?:(\d*)(R|I|ILOG|LOG|J)|([-+]?(?:\d+\.?\d*|\.\d+)(?:E[-+]?\d+)?)M)(\)*)', re.IGNORECASE)
_REGEX_MAYBE_SHORTHAND = re.compile(r'(?<!\S)[-+\d.E]*(?:R|I|I?LOG|J|M)\)*(?!\S)', re.IGNORECASE)
_REGEX_TOKEN = re.compile(r'(\s*)(\S+)')
# The value of an entry, e.g., ``5`` of ``time=5`` or ``(5``.
_REGEX_VALUE = re.compile(r'[^\s=(,]+\Z')
_REGEX_FORTRAN = re.compile(r'([-+]?(?:\d+\.?\d*|\.\d+))(?:[ED]([-+]?\d+)|([-+]\d+))?', re.IGNORECASE)
_REGEX_COMMENT = re.compile(r' {0,4}c(?:\s|\Z)', re.IGNORECASE)
# Text cards, and mplot, whose plot commands are not data entries, keep their shorthands.
_REGEX_TEXT = re.compile(r' {0,4}(?:[fs]c\d+|mplot)(?:\s|\Z)', re.IGNORECASE)
# A card name may start in columns 1-5: one to four blanks before it still start a card, five or more a continuation line.
_REGEX_INDENT = re.compile(r' {1,4}(?=\S)')


# Cards whose entries may be tables such as ``8016.01m``, which is not ``xM``.
_REGEX_TABLES = re.compile(r'(?:m|xs|mx)\d+(?::\S+)?|drxs|pikmt', re.IGNORECASE)
_REGEX_TABLE = re.compile(r'\d{4,6}\.\d{2,}m', re.IGNORECASE)


def _number(text: str | None) -> float | None:
    """
    Reads one number as MCNP does, i.e., also ``1.5D3`` and ``6.1063-2``, or returns None if ``text`` is not one.
    """

    match = _REGEX_FORTRAN.fullmatch(text) if text is not None else None
    return float(f'{match[1]}E{match[2] or match[3] or 0}') if match else None


def _value(token: str) -> str | None:
    """
    Finds the value a shorthand after ``token`` refers to, e.g., ``5`` for ``time=5``.
    """

    match = _REGEX_VALUE.search(token)
    return match[0] if match else None


def _between(first: str, last: str, count: int, log: bool) -> list[str] | None:
    """
    Interpolates ``count`` entries between two entries, or returns None if they are not numbers.

    Integers stay integers if the steps are, e.g., cell numbers of ``F4:n 1 2I 4``.
    """

    a, b = _number(first), _number(last)
    if a is None or b is None or (log and a * b <= 0):
        return None
    if not log and first.lstrip('+-').isdigit() and last.lstrip('+-').isdigit() and (int(last) - int(first)) % (count + 1) == 0:
        step = (int(last) - int(first)) // (count + 1)
        return [str(int(first) + step * index) for index in range(1, count + 1)]

    return [str(float(value)) for value in (numpy.geomspace if log else numpy.linspace)(a, b, num=count + 2)[1:-1]]


def _expand_tokens(lines: list[str]) -> list[str]:
    """
    Expands the horizontal data format shorthands (``nR``, ``nI``, ``nJ``, ``nLOG``, ``xM``) of one card.

    A shorthand may be on another line than the entries it refers to, e.g., a continuation line that starts with ``2R``;
    the entries it stands for are written on its own line. ``n`` is 1 if it is left out. A shorthand without the numbers
    it needs is left as it is.

    Parameters:
        lines: Lines of the card's text, without ``$`` comments.

    Returns:
        ``lines`` with the shorthands written out.
    """

    if not any(_REGEX_MAYBE_SHORTHAND.search(line) for line in lines):
        return lines

    tokens = [(number, match[1], match[2]) for number, line in enumerate(lines) for match in _REGEX_TOKEN.finditer(line)]
    entries = [index for index, token in enumerate(tokens) if token[2] != '&']
    following = dict(zip(entries, entries[1:]))
    result = [''] * len(lines)
    has_tables = bool(tokens) and _REGEX_TABLES.fullmatch(tokens[0][2]) is not None
    # The entry before the current one, already written out; the card's name is not an entry.
    previous: str | None = None
    line_previous = 0

    for index in range(len(tokens)):
        number, space, token = tokens[index]
        if token == '&':
            result[number] += space + token
            continue

        values: list[str] | None = None
        match = _REGEX_SHORTHAND.fullmatch(token) if index and not (has_tables and _REGEX_TABLE.fullmatch(token)) else None
        if match is not None:
            count = int(match[1]) if match[1] else 1
            kind = (match[2] or 'M').upper()
            if kind == 'M':
                if (base := _number(previous)) is not None:
                    values = [str(base * float(match[3]))]
            elif kind == 'J':
                values = [match[2]] * count if match[1] else None
            elif kind == 'R':
                if previous is not None and (match[1] or _number(previous) is not None):
                    values = [previous] * count
            elif previous is not None and index in following:
                last, space_last, token_last = tokens[following[index]]
                end = token_last.rstrip(')')
                values = _between(previous, end, count, kind != 'I')
                if values and not values[0].lstrip('+-').isdigit():
                    # Between real numbers, the two entries themselves are written as real numbers, too.
                    first = str(_number(previous))
                    result[line_previous] = result[line_previous].removesuffix(previous) + first
                    tokens[following[index]] = (last, space_last, f'{_number(end)}{token_last[len(end) :]}')

        if match is None or values is None:
            result[number] += space + token
            previous = _value(token) if index else None
            line_previous = number
            continue

        # ``0R`` and the like stand for no entry.
        if values:
            result[number] += space + ' '.join(values) + match[4]
            previous = None if match[4] else values[-1]
            line_previous = number

    # A line that held only entries that vanished must not become a blank line, which would end the block.
    return [line + old[len(old.rstrip()) :] if line.strip() else old for line, old in zip(result, lines)]


def _expand_lines(lines: list[str]) -> list[str]:
    """
    Expands the horizontal data format shorthands of lines of an input file.

    Comment cards, ``$`` comments, text cards (``fc``, ``sc``) and ``mplot``, with their continuation lines, are left
    verbatim.
    The one to four blanks before a card name are removed, so every card starts in column 1.

    Parameters:
        lines: Lines of card text.

    Returns:
        ``lines`` with the shorthands of their card text written out.
    """

    result = list(lines)
    # Indices of the current card's lines, or none in a text card.
    card: list[int] = []

    def finish() -> None:
        parts = [result[index].partition('$') for index in card]
        for index, (_, dollar, comment), code in zip(card, parts, _expand_tokens([part[0] for part in parts])):
            result[index] = code + dollar + comment
        card.clear()

    text = False
    previous = ''
    for index, line in enumerate(lines):
        if line and _REGEX_COMMENT.match(line):
            continue

        continued = line.startswith(' ' * 5) or previous.partition('$')[0].rstrip().endswith('&')
        if not continued or not line:
            finish()
            if indent := _REGEX_INDENT.match(line):
                line = result[index] = line[indent.end() :]
        text = bool(_REGEX_TEXT.match(line)) or (text and bool(line) and continued)
        if line and not text:
            card.append(index)
        previous = line

    finish()
    return result


def _expand_tabs(source: str) -> str:
    """
    Replaces tabs by blanks up to the next multiple of 8 columns, as MCNP does.
    """

    return '\n'.join(line.expandtabs(8) for line in source.split('\n')) if '\t' in source else source


def _expand_card(source: str) -> str:
    """
    Expands the horizontal data format shorthands of one card, as ``Inp`` does for each card of a file.

    Parameters:
        source: Card text, possibly over several lines.

    Returns:
        ``source`` with the shorthands of its card text written out.
    """

    return '\n'.join(_expand_lines(_expand_tabs(source).split('\n')))
