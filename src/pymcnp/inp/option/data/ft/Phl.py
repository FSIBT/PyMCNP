import typing

from ..... import abc
from .... import literal
from ..Ft import Ft


class Phl(Ft):
    """
    Represents phl ft data options, pulse-height light tallies of coincident detectors.

    Attributes:
        id: phl group ``r'PHL'`` symbol.
        entries: phl group ``entries`` parameter: for each detector region, the number of F6 tallies and, for each, the
            tally and its bin; 0 for no further region.
    """

    id: typing.Annotated[abc.Terminal, r'PHL'] = abc.Terminal[r'PHL']('PHL')
    entries: typing.Annotated[abc.Array, literal.Real, None]
