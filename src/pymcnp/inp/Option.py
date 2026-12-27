import re
import dataclasses

from .. import abc
from ..abc._blank import BLANK


class OptionSpace(abc.Terminal):
    """
    Represents spaces for parameters.
    """

    _pattern = re.compile(rf'({BLANK})', re.IGNORECASE)
    _default = ' '


class Option(abc.Nonterminal):
    """
    Represents options.
    """

    _space = (OptionSpace,)

    spaces: dict[str, abc.Terminal] = dataclasses.field(default_factory=dict)
