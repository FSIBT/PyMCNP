"""
Regular expressions for what separates the entries of a card.
"""

# Lines inside a card that hold no entries: comment cards, and lines with only a ``$`` comment.
_NO_ENTRIES = r'(?: {0,4}c(?: .*)?\n| *\$.*\n)*'

# Blanks between two entries, which may run on to a continuation line. The group is atomic, since a run of n blanks repeated
# by ``*`` or ``+`` could otherwise be split in 2**n ways.
BLANK = rf'(?>(?: *& *(?:\$.*)?\n{_NO_ENTRIES})+ *(?=[^\s$&])| *(?:\$.*)?\n{_NO_ENTRIES} +(?=[^\s$&])| +)'

# The end of a card's last line, with the lines after it that hold only a ``$`` comment.
END = r' *(?:\$.*)?\n(?: *\$.*\n)*'
