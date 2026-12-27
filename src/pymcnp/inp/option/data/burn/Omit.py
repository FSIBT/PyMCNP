import re
import typing

from ..... import abc
from .... import literal
from ..Burn import Burn
from .....abc._blank import BLANK


class _Separator(abc.Terminal):
    """
    Represents separators of omitted nuclides: commas, blanks or both.
    """

    _pattern = re.compile(rf'((?:{BLANK})?,(?:{BLANK})?|{BLANK})', re.IGNORECASE)
    _default = ' '


class Omit(Burn):
    """
    Represents omit burn data options.

    Attributes:
        keyword: omit burn data option ``r'OMIT'`` symbol.
        equals: omit burn data option ``r'='`` symbol.
        nuclides: omit burn data option ``nuclides`` parameter, for each material its number, the number of nuclides
            omitted and their ZAIDs.
    """

    keyword: typing.Annotated[abc.Terminal, r'OMIT'] = abc.Terminal[r'OMIT']('OMIT')
    equals: typing.Annotated[abc.Terminal, r'='] | typing.Annotated[abc.Terminal, r''] = abc.Terminal[r'']('')
    nuclides: typing.Annotated[abc.Array, literal.Integer, _Separator]
