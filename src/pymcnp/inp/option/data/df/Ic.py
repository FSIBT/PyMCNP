import typing

from ..... import abc
from ..Df import Df
from .... import literal


class Ic(Df):
    """
    Represents ic df data options.

    Attributes:
        keyword: ic df data option ``r'IC'`` symbol.
        equals: ic df data option ``r'='`` symbol.
        value: ic df data option ``value`` parameter, a built-in dose factor. MCNP 6.3 has none but 99.
    """

    keyword: typing.Annotated[abc.Terminal, r'IC'] = abc.Terminal[r'IC']('IC')
    equals: typing.Annotated[abc.Terminal, r'='] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    value: literal.Integer | typing.Annotated[abc.Terminal, r'(?:HE3|BF3|LIG|LII|ZNS|NAI|BGO|CSI|BC4|HPG)-1']

    def __post_init__(self) -> None:
        """
        Validates ic df data options.

        Raises:
            Error: Invalid value.
        """

        if isinstance(self.value, literal.Integer) and self.value not in {10, 20, 31, 32, 33, 34, 35, 40, 99}:
            raise abc.Error('Invalid value.', f'{self.value=}')
