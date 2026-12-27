import typing


from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class Py(Surface):
    """
    Represents py surface cards.

    Attributes:
        prefix: py surface card ``prefix`` parameter.
        j: py surface card ``j`` parameter.
        n: py surface card ``n`` parameter.
        keyword: py surface card ``r'PY'`` symbol.
        d: py surface card ``D`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'PY'] = abc.Terminal[r'PY']('PY')
    d: literal.Real

    def __post_init__(self) -> None:
        """
        Validates py surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999 or -99_999_999 <= self.n <= -1):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes py surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of py surface cards.
        """

        vis = shapes.Plane(0, 1, 0, float(self.d))

        return vis
