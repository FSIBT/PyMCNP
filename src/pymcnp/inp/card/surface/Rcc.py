__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Rcc(Surface):
    """
    Represents rcc surface cards.

    Attributes:
        prefix: rcc surface card ``prefix`` parameter.
        j: rcc surface card ``j`` parameter.
        n: rcc surface card ``n`` parameter, the number of a ``TR`` card.
        keyword: rcc surface card ``r'RCC'`` symbol.
        vx: rcc surface card ``vx`` parameter.
        vy: rcc surface card ``vy`` parameter.
        vz: rcc surface card ``vz`` parameter.
        h1: rcc surface card ``h1`` parameter.
        h2: rcc surface card ``h2`` parameter.
        h3: rcc surface card ``h3`` parameter.
        r: rcc surface card ``r`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'RCC'] = abc.Terminal[r'RCC']('RCC')
    vx: literal.Real
    vy: literal.Real
    vz: literal.Real
    h1: literal.Real
    h2: literal.Real
    h3: literal.Real
    r: literal.Real

    def __post_init__(self) -> None:
        """
        Validates rcc surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes rcc surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of rcc surface cards.
        """

        v = numpy.array((float(self.vx), float(self.vy), float(self.vz)))
        h = numpy.array((float(self.h1), float(self.h2), float(self.h3)))

        height = float(numpy.linalg.norm(h))
        vis = shapes.CylinderCircular(height, float(self.r))

        if height > 0:
            h = h / height
            cross = numpy.cross(numpy.array((0, 0, 1)), h)
            angle = numpy.degrees(numpy.arccos(numpy.clip(h[2], -1, 1)))

            if numpy.linalg.norm(cross) > 1e-10:
                vis = vis.rotate(cross, angle, numpy.zeros(3))

        vis = vis.translate(v)

        return vis
