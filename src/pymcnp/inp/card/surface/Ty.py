__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Ty(Surface):
    """
    Represents ty surface cards.

    Attributes:
        prefix: ty surface card ``prefix`` parameter.
        j: ty surface card ``j`` parameter.
        n: ty surface card ``n`` parameter.
        keyword: ty surface card ``r'TY'`` symbol.
        x: ty surface card ``x`` parameter.
        y: ty surface card ``y`` parameter.
        z: ty surface card ``z`` parameter.
        a: ty surface card ``A`` parameter.
        b: ty surface card ``B`` parameter.
        c: ty surface card ``C`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'TY'] = abc.Terminal[r'TY']('TY')
    x: literal.Real
    y: literal.Real
    z: literal.Real
    a: literal.Real
    b: literal.Real
    c: literal.Real

    def __post_init__(self) -> None:
        """
        Validates ty surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999 or -99_999_999 <= self.n <= -1):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes ty surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of ty surface cards.
        """

        vis = shapes.Torus(float(self.b), float(self.c), float(self.a))
        vis = vis.rotate(numpy.array((1, 0, 0)), 90, numpy.zeros(3))
        vis = vis.translate(numpy.array((float(self.x), float(self.y), float(self.z))))

        return vis
