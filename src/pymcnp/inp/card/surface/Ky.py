__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Ky(Surface):
    """
    Represents ky surface cards.

    Attributes:
        prefix: ky surface card ``prefix`` parameter.
        j: ky surface card ``j`` parameter.
        n: ky surface card ``n`` parameter.
        keyword: ky surface card ``r'KY'`` symbol.
        y: ky surface card ``y`` parameter.
        t_squared: ky surface card ``t_squared`` parameter.
        plus_minus_1: ky surface card ``plus_minus_1`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'KY'] = abc.Terminal[r'KY']('KY')
    y: literal.Real
    t_squared: literal.Real
    plus_minus_1: literal.Real | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')

    def __post_init__(self) -> None:
        """
        Validates ky surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999 or -99_999_999 <= self.n <= -1):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes ky surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of ky surface cards.
        """

        vis = shapes.ConeUnbounded(float(self.t_squared) ** (1 / 2), int(self.plus_minus_1))
        vis = vis.rotate(numpy.array((1, 0, 0)), 90, numpy.zeros(3))
        vis = vis.translate(numpy.array((0, float(self.y), 0)))

        return vis
