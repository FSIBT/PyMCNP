import typing

from .... import abc
from ... import literal
from ..Data import Data


class Mgopt(Data):
    """
    Represents mgopt data cards.

    Attributes:
        keyword: mgopt data card ``r'MGOPT'`` symbol.
        mcal: mgopt data card ``mcal`` parameter.
        igm: mgopt data card ``igm`` parameter.
        iplt: mgopt data card ``iplt`` parameter.
        isb: mgopt data card ``isb`` parameter.
        icw: mgopt data card ``icw`` parameter.
        fnw: mgopt data card ``fnw`` parameter.
        rim: mgopt data card ``rim`` parameter.
    """

    keyword: typing.Annotated[abc.Terminal, r'MGOPT'] = abc.Terminal[r'MGOPT']('MGOPT')
    mcal: typing.Annotated[abc.Terminal, r'F|A']
    igm: literal.Integer
    iplt: literal.Integer | literal.Jump | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    isb: literal.Integer | literal.Jump | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    icw: literal.Integer | literal.Jump | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    fnw: literal.Integer | literal.Jump | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    rim: literal.Integer | literal.Jump | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates mgopt data cards.

        Raises:
            Error: Invalid value.
        """

        entries = [self.iplt, self.isb, self.icw, self.fnw, self.rim]
        if '' in entries and any(entry != '' for entry in entries[entries.index('') :]):
            # MCNP takes no jumps on this card, so an entry needs the ones before it.
            raise abc.Error('Invalid value.', f'{entries=}')

        if isinstance(self.iplt, literal.Integer) and self.iplt not in {0, 1, 2}:
            raise abc.Error('Invalid value.', f'{self.iplt=}')

        if isinstance(self.isb, literal.Integer) and self.isb not in {0, 1, 2}:
            raise abc.Error('Invalid value.', f'{self.isb=}')
