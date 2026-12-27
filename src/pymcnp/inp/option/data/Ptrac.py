import re

from .... import abc
from ..Data import Data
from ....abc._blank import BLANK


class PtracSpace(abc.Terminal):
    """
    Represents separators between the values of ptrac data options, e.g., ``EVENT=SRC,COL``.

    MCNP separates the values with commas; spaces work too.
    """

    _pattern = re.compile(rf'( *, *(?:{BLANK})?|{BLANK})', re.IGNORECASE)
    _default = ','


class Ptrac(Data):
    """
    Represents ptrac data options.
    """
