import typing

from .... import abc
from ..Data import Data
from ..Data import _DESIGNATOR
from ... import literal


class Fm(Data):
    """
    Represents fm data cards.

    Attributes:
        prefix: fm data card ``prefix`` parameter.
        keyword: fm data card ``r'FM'`` symbol.
        suffix: fm data card ``n`` parameter.
        designator: fm data card particle designator, e.g., ``:n``, which MCNP accepts and ignores.
        bins: fm data card ``bins`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[*+]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'FM'] = abc.Terminal[r'FM']('FM')
    suffix: literal.Integer
    designator: typing.Annotated[abc.Terminal, _DESIGNATOR] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    bins: typing.Annotated[abc.Terminal, r'[^\s$](?:[^$\n]*[^\s$])?(?:\n {1,5}[^\s$](?:[^$\n]*[^\s$])?)*']

    def __post_init__(self) -> None:
        """
        Validates fm data cards.

        Raises:
            Error: Invalid value.
        """

        if not (0 <= self.suffix <= 99_999_999) or self.suffix % 10 == 8:
            raise abc.Error('Invalid value.', f'{self.suffix=}')
