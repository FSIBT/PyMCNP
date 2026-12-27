__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Kx(Surface):
    """
    Represents kx surface cards.

    Attributes:
        prefix: kx surface card ``prefix`` parameter.
        j: kx surface card ``j`` parameter.
        n: kx surface card ``n`` parameter.
        keyword: kx surface card ``r'KX'`` symbol.
        x: kx surface card ``x`` parameter.
        t_squared: kx surface card ``t_squared`` parameter.
        plus_minus_1: kx surface card ``plus_minus_1`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'KX'] = abc.Terminal[r'KX']('KX')
    x: literal.Real
    t_squared: literal.Real
    plus_minus_1: literal.Real | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates kx surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999 or -99_999_999 <= self.n <= -1):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes kx surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of kx surface cards.
        """

        vis = shapes.ConeUnbounded(float(self.t_squared) ** (1 / 2), int(self.plus_minus_1))
        vis = vis.rotate(numpy.array((0, 1, 0)), 90, numpy.zeros(3))
        vis = vis.translate(numpy.array((float(self.x), 0, 0)))

        return vis
