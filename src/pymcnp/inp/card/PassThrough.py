import re
import typing

from ... import abc
from .Data import Data

# Encloses the text of pass-through cards while ``Inp`` parses a file; ``abc._text`` rejects files that hold it.
_MARK = '\x00'


class PassThrough(Data):
    """
    Represents data cards PyMCNP cannot parse, which ``Inp.from_file(path, pass_through=True)`` copies unchanged.

    PyMCNP does not know what the text means: it is not checked, rewrapped or updated. An input with such a card refuses
    to be written if its numbering changed, see ``Inp.to_mcnp``. ``Data.from_mcnp`` never returns one.

    Attributes:
        text: pass-through card's text as in the file, over all its lines, with ``$`` comments and shorthands.
    """

    text: typing.Annotated[abc.Terminal, r'[^\n\x00]*\S[^\n\x00]*(?:\n[^\n\x00]*\S[^\n\x00]*)*']

    @classmethod
    def from_mcnp(cls, source: str) -> tuple[typing.Self, str]:
        """
        Takes text as a pass-through card, up to the first blank line, as it is.

        Parameters:
            source: Card text.

        Returns:
            Pass-through card and the remainder.

        Raises:
            Error: Expected text.
        """

        match = re.match(r'[^\n\x00]*\S[^\n\x00]*(?:\n[^\n\x00]*\S[^\n\x00]*)*', source)
        if match is None:
            raise abc.Error('Expected ``PassThrough``.', f'source={source[:80]!r}')
        return cls(text=match[0]), source[match.end() :]

    @classmethod
    def _from_mcnp_at(cls, source: str, pos: int) -> tuple[typing.Self, int]:
        """
        Compiles only text ``Inp`` marked, so that the parser never falls back to a pass-through card by itself.
        """

        if not source.startswith(_MARK, pos):
            raise abc.Error('Expected ``PassThrough``.', f'source={source[pos : pos + 80]!r}')
        end = source.index(_MARK, pos + 1)
        return cls(text=source[pos + 1 : end]), end + 1
