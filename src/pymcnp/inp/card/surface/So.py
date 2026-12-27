import typing


from .... import abc
from .... import _show
from ... import literal
from ..Surface import Surface


class So(Surface):
    """
    Represents so surface cards.

    Attributes:
        prefix: so surface card ``prefix`` parameter.
        j: so surface card ``j`` parameter.
        n: so surface card ``n`` parameter.
        keyword: so surface card ``r'SO'`` symbol.
        r: so surface card ``R`` parameter.
    """

    prefix: typing.Annotated[abc.Terminal, r'[+*]'] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    j: literal.Integer
    n: literal.Integer | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    keyword: typing.Annotated[abc.Terminal, r'SO'] = abc.Terminal[r'SO']('SO')
    r: literal.Real

    def __post_init__(self) -> None:
        """
        Validates so surface cards.

        Raises:
            Error: Invalid value.
        """

        if not (1 <= self.j <= 99_999_999):
            raise abc.Error('Invalid value.', f'{self.j=}')

        if isinstance(self.n, literal.Integer) and not (1 <= self.n <= 999 or -99_999_999 <= self.n <= -1):
            raise abc.Error('Invalid value.', f'{self.n=}')

    def to_show(self, shapes: abc.Endpoint = _show.pyvista) -> abc.Visualization:
        """
        Visualizes so surface cards.

        Parameters:
            shapes: Collection of shapes.

        Returns:
            Visualizations of so surface cards.
        """

        vis = shapes.Sphere(float(self.r))

        return vis
