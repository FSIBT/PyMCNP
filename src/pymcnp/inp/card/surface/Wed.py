__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Wed(Surface):
    """
    Represents wed surface cards.

    Attributes:
        prefix: wed surface card ``prefix`` parameter.
        j: wed surface card ``j`` parameter.
        n: wed surface card ``n`` parameter, the number of a ``TR`` card.
        keyword: wed surface card ``r'WED'`` symbol.
        vx: wed surface card ``vx`` parameter.
        vy: wed surface card ``vy`` parameter.
        vz: wed surface card ``vz`` parameter.
        v1x: wed surface card ``v1x`` parameter.
        v1y: wed surface card ``v1y`` parameter.
        v1z: wed surface card ``v1z`` parameter.
        v2x: wed surface card ``v2x`` parameter.
        v2y: wed surface card ``v2y`` parameter.
        v2z: wed surface card ``v2z`` parameter.
        v3x: wed surface card ``v3x`` parameter.
        v3y: wed surface card ``v3y`` parameter.
        v3z: wed surface card ``v3z`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'WED'] = abc.Terminal[r'WED']('WED')
    vx: literal.Real
    vy: literal.Real
    vz: literal.Real
    v1x: literal.Real
    v1y: literal.Real
    v1z: literal.Real
    v2x: literal.Real
    v2y: literal.Real
    v2z: literal.Real
    v3x: literal.Real
    v3y: literal.Real
    v3z: literal.Real

    def __post_init__(self) -> None:
        """
        Validates web surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes wed surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of wed surface cards.
        """

        v = numpy.array((float(self.vx), float(self.vy), float(self.vz)))
        v1 = numpy.array((float(self.v1x), float(self.v1y), float(self.v1z)))
        v2 = numpy.array((float(self.v2x), float(self.v2y), float(self.v2z)))
        v3 = numpy.array((float(self.v3x), float(self.v3y), float(self.v3z)))

        cross = numpy.cross(numpy.array((1, 0, 0)), v1)
        angle = numpy.degrees(numpy.arccos(v1[0] / numpy.linalg.norm(v1)))

        vis = shapes.Wedge(float(numpy.linalg.norm(v1)), float(numpy.linalg.norm(v2)), float(numpy.linalg.norm(v3)))
        vis = vis.rotate(cross, angle, numpy.zeros(3))
        vis = vis.translate(v)

        return vis
