import typing

from ..... import abc
from .... import literal
from ..Ft import Ft


class Cap(Ft):
    """
    Represents cap ft data options.

    Attributes:
        id: cap group ``r'CAP'`` symbol.
        entries: cap group ``entries`` parameter: optionally minus the maximum captures and moments, then the capture ZAIDs.
        gate: cap group ``r'GATE'`` symbol.
        times: cap group ``times`` parameter, the predelay and width of the gate.
    """

    id: typing.Annotated[abc.Terminal, r'CAP'] = abc.Terminal[r'CAP']('CAP')
    entries: typing.Annotated[abc.Array, literal.Integer, None] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    gate: typing.Annotated[abc.Terminal, r'GATE'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    times: typing.Annotated[abc.Array, literal.Real, None] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
