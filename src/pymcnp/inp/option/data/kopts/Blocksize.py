import typing

from ..... import abc
from .... import literal
from ..Kopts import Kopts


class Blocksize(Kopts):
    """
    Represents blocksize kopts data options.

    Attributes:
        keyword: blocksize kopts data option ``r'BLOCKSIZE'`` symbol.
        equals: blocksize kopts data option ``r'='`` symbol.
        ncy: blocksize kopts data option ``ncy`` parameter.
    """

    keyword: typing.Annotated[abc.Terminal, r'BLOCKSIZE|BOCKSIZE'] = abc.Terminal[r'BLOCKSIZE|BOCKSIZE']('BLOCKSIZE')
    equals: typing.Annotated[abc.Terminal, r'='] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    ncy: literal.Integer

    def __post_init__(self) -> None:
        """
        Validates blocksize kopts data options.

        Raises:
            Error: Invalid value.
        """

        if not self.ncy >= 2:
            raise abc.Error('Invalid value.', f'{self.ncy=}')
