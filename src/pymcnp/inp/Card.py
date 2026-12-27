import re
import typing
import dataclasses

from .. import abc
from ..abc._blank import BLANK
from ._shorthand import _expand_card


class CardSpace(abc.Terminal):
    """
    Represents spaces for parameters.
    """

    _pattern = re.compile(rf'({BLANK})', re.IGNORECASE)
    _default = ' '


class Card(abc.Nonterminal):
    """
    Represents cards.
    """

    _space = (CardSpace,)

    spaces: dict[str, abc.Terminal] = dataclasses.field(default_factory=dict)

    @classmethod
    def from_mcnp(cls, source: str) -> tuple[typing.Self, str]:
        """
        Compiles card text into cards, expanding the horizontal data format shorthands as ``Inp`` does.

        ``nR``, ``nI``, ``nJ``, ``nLOG`` and ``xM`` are written out first, e.g., ``E14 0.1 3i 10`` reads as
        ``E14 0.1 2.575 5.05 7.525 10.0``; comment cards and ``$`` comments are left as they are.

        Parameters:
            source: Card text to compile.

        Returns:
            Card corresponding to ``source`` and the remainder of the expanded text.
        """

        return super().from_mcnp(_expand_card(source))

    # Parsing by position does not expand shorthands: ``Inp`` expands a whole file first.
    _from_mcnp_at = abc.Nonterminal.__dict__['_from_mcnp_at']
