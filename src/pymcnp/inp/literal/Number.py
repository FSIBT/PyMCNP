from __future__ import annotations

import re
import typing
import decimal

from ..Literal import Literal


# Fortran exponents: ``1.5D3`` and, without a letter, ``6.1063-2``.
_REGEX_FORTRAN = re.compile(r'([-+]?[\d.]+)(?:D([-+]?\d+)|([-+]\d+))', re.IGNORECASE)


def _decimal(value: typing.Any) -> decimal.Decimal:
    """
    Converts numbers and number literals into decimals.
    """

    if isinstance(value, Real):
        if value[0] in {'e', 'E'}:
            return decimal.Decimal(f'1{value}')
        if match := _REGEX_FORTRAN.fullmatch(value):
            return decimal.Decimal(f'{match[1]}E{match[2] or match[3]}')

    return decimal.Decimal(value)


class Real(Literal):
    """
    Represents real literals.
    """

    _pattern = re.compile(r'([-+]?(?:(?:\d*\.\d+|\d+\.)(?:[eEdD]?[-+]\d+|[eEdD]\d+)?|\d+(?:[eEdD][-+]?\d+)?)|(?:[eE][-+]?\d+))', re.IGNORECASE)

    def __hash__(self) -> int:
        return _decimal(self).__hash__()

    def __neg__(self) -> Real:
        return Real(str(_decimal(self).__neg__()))

    def __pos__(self) -> Real:
        return Real(str(_decimal(self).__pos__()))

    def __abs__(self) -> Real:
        return Real(str(_decimal(self).__abs__()))

    def __bool__(self) -> bool:
        return _decimal(self).__bool__()

    def __int__(self) -> int:
        return _decimal(self).__int__()

    def __float__(self) -> float:
        return _decimal(self).__float__()

    def __trunc__(self) -> int:
        return _decimal(self).__trunc__()

    def __floor__(self) -> int:
        return _decimal(self).__floor__()

    def __ceil__(self) -> int:
        return _decimal(self).__ceil__()

    def __round__(self, ndigits: int = 0) -> Real:
        return Real(str(_decimal(self).__round__(ndigits)))

    def __lt__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__lt__(_decimal(other))
        else:
            return str.__lt__(self, other)

    def __le__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__le__(_decimal(other))
        else:
            return str.__le__(self, other)

    def __eq__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__eq__(_decimal(other))
        else:
            return str.__eq__(self, other)

    def __ne__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__ne__(_decimal(other))
        else:
            return str.__ne__(self, other)

    def __gt__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__gt__(_decimal(other))
        else:
            return str.__gt__(self, other)

    def __ge__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__ge__(_decimal(other))
        else:
            return str.__ge__(self, other)

    def __add__(self, other: typing.Any, /) -> Real | str:
        if isinstance(other, (Real, Integer, int, float, decimal.Decimal)):
            return Real(str(_decimal(self).__add__(_decimal(other))))
        else:
            return str.__add__(self, other)

    def __radd__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__radd__(_decimal(other))))

    def __sub__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__sub__(_decimal(other))))

    def __rsub__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rsub__(_decimal(other))))

    def __mul__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__mul__(_decimal(other))))

    def __rmul__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rmul__(_decimal(other))))

    def __mod__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__mod__(_decimal(other))))

    def __rmod__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rmod__(_decimal(other))))

    def __divmod__(self, other: typing.Any, /) -> tuple[Real, Real]:
        q, r = _decimal(self).__divmod__(_decimal(other))
        return (Real(str(q)), Real(str(r)))

    def __rdivmod__(self, other: typing.Any, /) -> tuple[Real, Real]:
        q, r = _decimal(self).__rdivmod__(_decimal(other))
        return (Real(str(q)), Real(str(r)))

    def __pow__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__pow__(_decimal(other))))

    def __rpow__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rpow__(_decimal(other))))

    def __floordiv__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__floordiv__(_decimal(other))))

    def __rfloordiv__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rfloordiv__(_decimal(other))))

    def __truediv__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__truediv__(_decimal(other))))

    def __rtruediv__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rtruediv__(_decimal(other))))


class Integer(Real):
    """
    Represents integer literals.
    """

    _pattern = re.compile(r'([-+]?(?:(?:\d+(?:[eE][-+]?\d+)?)|(?:[eE][-+]?\d+)))', re.IGNORECASE)

    def __hash__(self) -> int:
        return _decimal(self).__hash__()

    def __neg__(self) -> Integer:
        return Integer(str(_decimal(self).__neg__()))

    def __pos__(self) -> Integer:
        return Integer(str(_decimal(self).__pos__()))

    def __abs__(self) -> Integer:
        return Integer(str(_decimal(self).__abs__()))

    def __bool__(self) -> bool:
        return _decimal(self).__bool__()

    def __int__(self) -> int:
        return _decimal(self).__int__()

    def __float__(self) -> float:
        return _decimal(self).__float__()

    def __trunc__(self) -> int:
        return _decimal(self).__trunc__()

    def __floor__(self) -> int:
        return _decimal(self).__floor__()

    def __ceil__(self) -> int:
        return _decimal(self).__ceil__()

    def __round__(self, ndigits: int = 0) -> Real:
        return Real(str(_decimal(self).__round__(ndigits)))

    def __lt__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__lt__(_decimal(other))
        else:
            return str.__lt__(self, other)

    def __le__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__le__(_decimal(other))
        else:
            return str.__le__(self, other)

    def __eq__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__eq__(_decimal(other))
        else:
            return str.__eq__(self, other)

    def __ne__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__ne__(_decimal(other))
        else:
            return str.__ne__(self, other)

    def __gt__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__gt__(_decimal(other))
        else:
            return str.__gt__(self, other)

    def __ge__(self, other: typing.Any, /) -> bool:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return _decimal(self).__ge__(_decimal(other))
        else:
            return str.__ge__(self, other)

    def __add__(self, other: typing.Any, /) -> Integer | str:
        if isinstance(other, (Integer, Real, int, float, decimal.Decimal)):
            return Integer(str(_decimal(self).__add__(_decimal(other))))
        else:
            return str.__add__(self, other)

    def __radd__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__radd__(_decimal(other))))

    def __sub__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__sub__(_decimal(other))))

    def __rsub__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__rsub__(_decimal(other))))

    def __mul__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__mul__(_decimal(other))))

    def __rmul__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__rmul__(_decimal(other))))

    def __mod__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__mod__(_decimal(other))))

    def __rmod__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__rmod__(_decimal(other))))

    def __divmod__(self, other: typing.Any, /) -> tuple[Integer, Integer]:
        q, r = _decimal(self).__divmod__(_decimal(other))
        return (Integer(str(q)), Integer(str(r)))

    def __rdivmod__(self, other: typing.Any, /) -> tuple[Integer, Integer]:
        q, r = _decimal(self).__rdivmod__(_decimal(other))
        return (Integer(str(q)), Integer(str(r)))

    def __pow__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__pow__(_decimal(other))))

    def __rpow__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__rpow__(_decimal(other))))

    def __floordiv__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__floordiv__(_decimal(other))))

    def __rfloordiv__(self, other: typing.Any, /) -> Integer:
        return Integer(str(_decimal(self).__rfloordiv__(_decimal(other))))

    def __truediv__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__truediv__(_decimal(other))))

    def __rtruediv__(self, other: typing.Any, /) -> Real:
        return Real(str(_decimal(self).__rtruediv__(_decimal(other))))
