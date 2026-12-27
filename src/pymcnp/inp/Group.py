import re
import dataclasses

from .. import abc
from ..abc._blank import BLANK


class GroupSpace(abc.Terminal):
    """
    Represents spaces for parameters.
    """

    _pattern = re.compile(rf'({BLANK})', re.IGNORECASE)
    _default = ' '


class Group(abc.Nonterminal):
    """
    Represents groups.
    """

    _space = (GroupSpace,)

    spaces: dict[str, abc.Terminal] = dataclasses.field(default_factory=dict)
