__lazy_modules__ = ['numpy']

import typing

import numpy

from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Tx(Surface):
    """
    Represents tx surface cards.

    Attributes:
        prefix: tx surface card ``prefix`` parameter.
        j: tx surface card ``j`` parameter.
        n: tx surface card ``n`` parameter.
        keyword: tx surface card ``r'TX'`` symbol.
        x: tx surface card ``x`` parameter.
        y: tx surface card ``y`` parameter.
        z: tx surface card ``z`` parameter.
        a: tx surface card ``A`` parameter.
        b: tx surface card ``B`` parameter.
        c: tx surface card ``C`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'TX'] = abc.Terminal[r'TX']('TX')
    x: literal.Real
    y: literal.Real
    z: literal.Real
    a: literal.Real
    b: literal.Real
    c: literal.Real

    def __post_init__(self) -> None:
        """
        Validates tx surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999 or -99_999_999 <= self.n <= -1):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes tx surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of tx surface cards.
        """

        vis = shapes.Torus(float(self.b), float(self.c), float(self.a))
        vis = vis.rotate(numpy.array((0, 1, 0)), 90, numpy.zeros(3))
        vis = vis.translate(numpy.array((float(self.x), float(self.y), float(self.z))))

        return vis
