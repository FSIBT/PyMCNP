import typing

from ..... import abc
from ..Df import Df


class Interpolation(Df):
    """
    Represents interpolation df data options.

    Attributes:
        keyword: interpolation df data option ``r'LOG|LIN'`` symbol.
    """

    keyword: typing.Annotated[abc.Terminal, r'LOG|LIN']
