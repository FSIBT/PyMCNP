import typing

from .... import abc
from ... import literal
from ..Data import Data
from ..Data import _DESIGNATOR


class E(Data):
    """
    Represents e data cards.

    Attributes:
        keyword: e data card ``r'E'`` symbol.
        suffix: e data card ``n`` parameter.
        designator: e data card particle designator, e.g., ``:n``, which MCNP accepts and ignores.
        e: e data card ``e`` parameter.
        nt: e data card ``r'NT'`` symbol.
        c: e data card ``r'C'`` symbol.
    """

    keyword: typing.Annotated[abc.Terminal, r'E'] = abc.Terminal[r'E']('E')
    suffix: literal.Integer
    designator: typing.Annotated[abc.Terminal, _DESIGNATOR] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    e: typing.Annotated[abc.Array, literal.Real, None] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    nt: typing.Annotated[abc.Terminal, r'NT|T'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    c: typing.Annotated[abc.Terminal, r'C'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates e data cards.

        Raises:
            Error: Invalid value.
        """

        if not (0 <= self.suffix <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.suffix=}')
