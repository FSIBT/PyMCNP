import typing

from .... import abc
from ... import literal
from ..Data import Data


class Fu(Data):
    """
    Represents fu data cards.

    Attributes:
        keyword: fu data card ``r'FU'`` symbol.
        suffix: fu data card ``n`` parameter.
        x: fu data card ``x`` parameter.
        nt: fu data card ``r'NT'`` symbol.
        c: fu data card ``r'C'`` symbol.
    """

    keyword: typing.Annotated[abc.Terminal, r'FU'] = abc.Terminal[r'FU']('FU')
    suffix: literal.Integer
    x: typing.Annotated[abc.Array, literal.Real, None] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    nt: typing.Annotated[abc.Terminal, r'NT|T'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    c: typing.Annotated[abc.Terminal, r'C'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates fu data cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.suffix <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.suffix=}')
