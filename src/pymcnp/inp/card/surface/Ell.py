__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Ell(Surface):
    """
    Represents ell surface cards.

    Attributes:
        prefix: ell surface card ``prefix`` parameter.
        j: ell surface card ``j`` parameter.
        n: ell surface card ``n`` parameter, the number of a ``TR`` card.
        keyword: ell surface card ``r'ELL'`` symbol.
        v1x: ell surface card ``v1x`` parameter.
        v1y: ell surface card ``v1y`` parameter.
        v1z: ell surface card ``v1z`` parameter.
        v2x: ell surface card ``v2x`` parameter.
        v2y: ell surface card ``v2y`` parameter.
        v2z: ell surface card ``v2z`` parameter.
        r: ell surface card ``r`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: (
        typing.Annotated[abc.Terminal, r'P']
        | typing.Annotated[abc.Terminal, r'PX']
        | typing.Annotated[abc.Terminal, r'PY']
        | typing.Annotated[abc.Terminal, r'PZ']
        | typing.Annotated[abc.Terminal, r'SO']
        | typing.Annotated[abc.Terminal, r'S']
        | typing.Annotated[abc.Terminal, r'SX']
        | typing.Annotated[abc.Terminal, r'SY']
        | typing.Annotated[abc.Terminal, r'SZ']
        | typing.Annotated[abc.Terminal, r'C_X']
        | typing.Annotated[abc.Terminal, r'C_Y']
        | typing.Annotated[abc.Terminal, r'C_Z']
        | typing.Annotated[abc.Terminal, r'CX']
        | typing.Annotated[abc.Terminal, r'CY']
        | typing.Annotated[abc.Terminal, r'CZ']
        | typing.Annotated[abc.Terminal, r'K_X']
        | typing.Annotated[abc.Terminal, r'K_Y']
        | typing.Annotated[abc.Terminal, r'K_Z']
        | typing.Annotated[abc.Terminal, r'KX']
        | typing.Annotated[abc.Terminal, r'KY']
        | typing.Annotated[abc.Terminal, r'KZ']
        | typing.Annotated[abc.Terminal, r'SQ']
        | typing.Annotated[abc.Terminal, r'GQ']
        | typing.Annotated[abc.Terminal, r'TX']
        | typing.Annotated[abc.Terminal, r'TY']
        | typing.Annotated[abc.Terminal, r'TZ']
        | typing.Annotated[abc.Terminal, r'X']
        | typing.Annotated[abc.Terminal, r'Y']
        | typing.Annotated[abc.Terminal, r'Z']
        | typing.Annotated[abc.Terminal, r'BOX']
        | typing.Annotated[abc.Terminal, r'RPP']
        | typing.Annotated[abc.Terminal, r'SPH']
        | typing.Annotated[abc.Terminal, r'RCC']
        | typing.Annotated[abc.Terminal, r'RHP']
        | typing.Annotated[abc.Terminal, r'REC']
        | typing.Annotated[abc.Terminal, r'TRC']
        | typing.Annotated[abc.Terminal, r'ELL']
        | typing.Annotated[abc.Terminal, r'WED']
        | typing.Annotated[abc.Terminal, r'ARB']
    )
    v1x: literal.Real
    v1y: literal.Real
    v1z: literal.Real
    v2x: literal.Real
    v2y: literal.Real
    v2z: literal.Real
    r: literal.Real

    def __post_init__(self) -> None:
        """
        Validates ell surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes ell surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of ell surface cards.
        """

        v1 = numpy.array((float(self.v1x), float(self.v1y), float(self.v1z)))
        v2 = numpy.array((float(self.v2x), float(self.v2y), float(self.v2z)))

        if self.r > 0:
            f1, f2 = v1, v2
            center = (f1 + f2) / 2.0

            f_vec = f2 - f1
            f_dist = numpy.linalg.norm(f_vec)

            c = f_dist / 2.0
            a = float(self.r)

            b = numpy.sqrt(a**2 - c**2)
            v_dir = f_vec / f_dist if f_dist > 0 else numpy.array([1.0, 0.0, 0.0])

        elif self.r < 0:
            center = v1
            a = float(numpy.linalg.norm(v2))

            v_dir = v2 / a
            b = abs(float(self.r))

        vis = shapes.Ellipsoid(a, b)

        x_axis = numpy.array([1.0, 0.0, 0.0])
        dot_prod = numpy.clip(numpy.dot(x_axis, v_dir), -1.0, 1.0)
        angle_deg = numpy.degrees(numpy.arccos(dot_prod))

        if angle_deg > 1e-5:
            rot_axis = numpy.cross(x_axis, v_dir)
            rot_axis /= numpy.linalg.norm(rot_axis)
            vis = vis.rotate(rot_axis, angle_deg, numpy.zeros(3))

        vis = vis.translate(center)

        return vis
