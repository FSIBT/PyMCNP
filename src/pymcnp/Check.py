import re
import pathlib
import difflib
import warnings
import contextlib
import dataclasses

from . import abc
from . import _target
from .Inp import Inp
from .Inp import _target_problems
from .Inp import _unparseable_card

_REGEX_PASSED = re.compile(r'Line (\d+): (PyMCNP cannot parse this card and copies it unchanged: .*)')


@contextlib.contextmanager
def _quiet(read_again: bool = False):
    """
    Ignores the parser's warnings about lines wider than 80 columns, which ``Check`` reports itself, with line numbers,
    and, for a file ``read_again``, the warning about a file read as Latin-1, which its first read issued.
    """

    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Line exceeds 80', abc.Warning)
        if read_again:
            warnings.filterwarnings('ignore', abc._text.NOT_UTF8, abc.Warning)
            warnings.filterwarnings('ignore', r'Line \d+: PyMCNP cannot parse', abc.Warning)
        yield


@dataclasses.dataclass(frozen=True)
class Problem:
    """
    Represents problems found while checking INP files.

    Attributes:
        line: Line number, counting from 1.
        kind: ``error`` for input that MCNP rejects or ``warning`` for input PyMCNP cannot parse, or
            ``pass-through`` for a card it cannot parse and copies unchanged.
        message: Description of the problem.
    """

    line: int
    kind: str
    message: str


@dataclasses.dataclass
class Check(abc.Utility):
    """
    Represents utilities that check input files.

    Attributes:
        path: Path to input file to check.
        pass_through: Copy data cards PyMCNP cannot parse unchanged, with a ``pass-through`` problem for each.
        target_version: MCNP version to check for, ``'6.1'`` or ``'6.3'``. If None, ``target-version`` in the
            ``[tool.pymcnp]`` table of the closest ``pyproject.toml`` above the file, or else ``'6.1'``.
    """

    path: pathlib.Path | str
    pass_through: bool = False
    target_version: str | None = None

    def __post_init__(self):
        """
        Validates utilities that check input files.

        Raises:
            Error.
        """

        self.path = pathlib.Path(self.path)
        if not self.path.exists():
            raise abc.Error('File not found', f'{self.path=}')
        if self.target_version is None:
            self.target_version = _target.configured(self.path)
        _target.width(self.target_version)

    def check(self):
        """
        Checks the input file at ``path``.
        """

        assert isinstance(self.path, pathlib.Path) and self.target_version is not None

        current = abc._text.read_text(self.path)
        with _quiet(read_again=True):
            correct = Inp.from_mcnp(current, pass_through=self.pass_through)[0].to_mcnp(self.target_version)

        return difflib.unified_diff(current.split('\n'), correct.split('\n'))

    def problems(self):
        """
        Finds problems in a file, with line numbers.

        What MCNP ``target_version`` rejects is an error: lines wider than 80
        columns for 6.1 or 128 for 6.3, and for 6.3 built-in dose factors. If
        PyMCNP cannot parse the file, the first card it cannot parse is a
        warning, since MCNP may still accept it. Checking stops at that card,
        so the file should be rechecked after fixing it.

        Returns:
            List of ``Problem``, ordered by line.
        """

        assert isinstance(self.path, pathlib.Path) and self.target_version is not None

        try:
            text = abc._text.read_text(self.path)
        except FileNotFoundError as err:
            raise abc.Error('File not found', f'{self.path=}') from err

        lines = text.split('\n')
        found = [Problem(number, 'error', message) for number, message in _target_problems(lines, self.target_version)]

        try:
            with _quiet(), warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                remainder = Inp.from_mcnp(text, pass_through=self.pass_through)[1]
        except abc.Error as err:
            found.append(self._unparseable(lines, err, bool(err.stack)))
        else:
            if remainder.strip():
                found.append(self._unparseable(lines, abc.Error('Expected end of file.', f'{remainder=}'), True))
            for warning in caught:
                if match := _REGEX_PASSED.match(str(warning.message)):
                    found.append(Problem(int(match[1]), 'pass-through', match[2]))

        return sorted(found, key=lambda problem: problem.line)

    @staticmethod
    def _unparseable(lines, err, lookup):
        """
        Finds the first card that PyMCNP cannot parse, as ``_unparseable_card`` does.

        Looks for the card only if ``lookup``: an error without a stack comes
        from checking parsed cards, e.g., two cells with one number, not from
        a card that does not parse, so it is reported whole, for the file.
        """

        stop = 'Checking stops at the first problem: fix it and run the check again to find further problems.'

        found = _unparseable_card(lines) if lookup else None
        if found is not None:
            hint = ' If the card is correct, copy it unchanged with --pass-through (pass_through=True in Python).' if found.is_data else ''
            return Problem(found.number, 'warning', f'PyMCNP cannot parse this card: {str(found.error).splitlines()[0]} {stop}{hint}')

        message = str(err).splitlines()[0] if lookup else ' '.join(str(err).split())
        return Problem(1, 'warning', f'PyMCNP cannot parse this file: {message} {stop}')

    def fix(self, output: pathlib.Path | str | None = None):
        """
        Fixes the input file at ``path``.

        Rewrites the file as PyMCNP prints it, which wraps card lines wider
        than ``target_version`` reads, or writes it to ``output`` and leaves the file as it
        is. Lines it cannot shorten, e.g., long comments, stay as they are.
        The file is written as UTF-8, also a file read as Latin-1. A file PyMCNP cannot parse completely is not rewritten,
        since the part it cannot parse would be lost.

        Parameters:
            output: Path to write the fixed file to, or None to rewrite the
                file at ``path``.

        Returns:
            List of ``Problem`` left in the fixed file, as ``problems`` finds
            them; empty if the file is clean.

        Raises:
            Error: PyMCNP cannot parse the file completely; the file is left
                as it is, and ``output`` is not written.
        """

        assert isinstance(self.path, pathlib.Path) and self.target_version is not None

        for problem in self.problems():
            if problem.kind == 'warning':
                raise abc.Error(f'File not rewritten: PyMCNP cannot parse line {problem.line}.', f'{self.path=}\n{problem.message}')

        with _quiet(read_again=True):
            file = Inp.from_file(self.path, pass_through=self.pass_through)[0]
        if output is None:
            file.to_file(self.path, self.target_version)
            return self.problems()

        file.to_file(output, self.target_version)
        return Check(output, self.pass_through, self.target_version).problems()
