import typing

from .... import abc
from ... import group
from ... import literal
from ..Data import Data


class Sd(Data):
    """
    Represents sd data cards, the volume, mass or area by which each bin of a tally is divided.

    E.g., ``Sd(suffix=4, d=[1, 1])`` is ``SD4 1 1``, which gives tally 4 undivided in both of its cells.

    Attributes:
        keyword: sd data card ``r'SD'`` symbol.
        suffix: sd data card ``n`` parameter, the tally number.
        d: sd data card ``d`` parameter, one divisor per cell or surface, or a group in parentheses per tally segment.
    """

    keyword: typing.Annotated[abc.Terminal, r'SD'] = abc.Terminal[r'SD']('SD')
    suffix: literal.Integer
    d: typing.Annotated[abc.Array, group.ParenthesizedReals | literal.Real, None] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates sd data cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.suffix <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.suffix=}')
