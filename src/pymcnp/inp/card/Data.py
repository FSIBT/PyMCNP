from ..Card import Card

# Particles behind a card's number, e.g., ``:n`` of ``E4:n``.
_DESIGNATOR = r':(?:[-NPE|QUV[HL+XYO!<>G/ZKB_~CW@DTSA*?#](?:,[-NPE|QUV[HL+XYO!<>G/ZKB_~CW@DTSA*?#])*)'


class Data(Card):
    """
    Represents data cards.
    """
