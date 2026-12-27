import typing

from ... import abc
from .. import literal
from ..Group import Group


class ParenthesizedReals(Group):
    """
    Represents parenthesized real groups.

    Attributes:
        parenthesis_open: parenthesized real group ``r'('`` symbol.
        reals: parenthesized real group reals.
        parenthesis_close: parenthesized real group ``r')'`` symbol.
    """

    parenthesis_open: typing.Annotated[abc.Terminal, r'\('] = abc.Terminal[r'\(']('(')
    reals: typing.Annotated[abc.Array, literal.Real, None]
    parenthesis_close: typing.Annotated[abc.Terminal, r'\)'] = abc.Terminal[r'\)'](')')
