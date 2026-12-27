import typing

from .... import abc
from ... import literal
from ..Data import Data


class Xs(Data):
    """
    Represents xs data cards, cross-section tables that are not in the ``xsdir`` file.

    Attributes:
        keyword: xs data card ``r'XS'`` symbol.
        suffix: xs data card ``n`` parameter.
        zaid: xs data card ``zaid`` parameter, the table's name.
        awr: xs data card ``awr`` parameter, the atomic weight ratio.
        entries: xs data card ``entries`` parameter, the other entries of the ``xsdir`` line: file name, access route, file
            type, address, table length, record length, entries per record, temperature and ``ptable``.
    """

    keyword: typing.Annotated[abc.Terminal, r'XS'] = abc.Terminal[r'XS']('XS')
    suffix: literal.Integer
    zaid: literal.Zaid
    awr: literal.Real
    entries: typing.Annotated[abc.Array, abc.Terminal[r'[^\s$&]+'], None] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates xs data cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.suffix <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.suffix=}')
