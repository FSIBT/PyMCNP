"""
Usage:
    pymcnp check [options] <inp>

Options:
    -f --fix                Reformat input file.
    -o --output=<file>      With --fix, write the reformatted file to <file>
                            and leave <inp> as it is.
    -d --diff               Show the changes --fix would make.
    -p --pass-through       Copy data cards PyMCNP cannot parse unchanged,
                            with a warning for each, instead of stopping.
    --target-version=<version>  MCNP version the file is for, 6.1 or 6.3.

Lines wider than MCNP reads are reported as errors: 80 columns for MCNP 6.1,
the default, and 128 for 6.3. For 6.3, so are the dose factors built into df,
e.g., ic=10, which it no longer has. Without --target-version, the version is
target-version in the [tool.pymcnp] table of the closest pyproject.toml above
<inp>, if there is one. A card that PyMCNP cannot
parse is reported as a warning, since MCNP may still accept it. Checking stops
at the first such card, so run the check again after fixing it. If the card is
correct, --pass-through copies it unchanged and goes on. --fix rewraps
cards, but not comments; lines it cannot shorten are reported as errors. It
writes the file as UTF-8, over <inp> or, with --output, to a new file.

Exit codes:
    0    No problems (or --fix left none), except cards copied with
         --pass-through.
    1    Errors, e.g., lines wider than MCNP reads (with --fix, those it
         cannot fix).
    2    Usage error, e.g., --output without --fix or an unknown version, or
         the file does not exist or cannot be read as text, or --output cannot be written.
    3    PyMCNP cannot parse the file, e.g., a card or two cells with one
         number; --fix does not rewrite the file.
"""

import sys
import pathlib
import warnings


from . import _io
from .. import abc
from .. import _target
from ..Check import Check


def main() -> None:
    """
    Executes the ``pymcnp check`` command.
    """

    # Processing CLI arguments.
    args = _io.docopt(__doc__)
    file = pathlib.Path(args['<inp>'])
    output = pathlib.Path(args['--output']) if args['--output'] else None
    if output is not None and not args['--fix']:
        _io.fail('--output needs --fix.', _io.USAGE)

    try:
        version = args['--target-version'] or _target.configured(file)
        _target.width(version)
    except abc.Error as err:
        _io.fail(str(err).splitlines()[0], _io.USAGE)

    # Checking INP.
    check = _io.read(file, lambda path: Check(path, args['--pass-through'], version))
    problems = _io.read(file, lambda _: check.problems())

    unparseable = any(problem.kind == 'warning' for problem in problems)

    # With ``--fix``, the errors it cannot fix are reported after fixing.
    for problem in problems:
        if problem.kind == 'error' and args['--fix'] and not unparseable:
            continue
        report = _io.error if problem.kind == 'error' else _io.warning
        report(f'Line {problem.line}: {problem.message}')

    # The file was read; reading it again for --diff and --fix does not repeat its warning, e.g., read as Latin-1.
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', abc._text.NOT_UTF8, abc.Warning)
        if args['--diff'] and not unparseable:
            diff = [line.rstrip('\n') for line in check.check()]
            if diff:
                print('\n'.join(diff))

        if args['--fix']:
            if unparseable:
                _io.warning('Not reformatting, since PyMCNP cannot parse the file.')
            else:
                try:
                    remaining = check.fix(output)
                except OSError as err:
                    _io.fail(f'{output}: cannot write the file: {err.strerror}.', _io.USAGE)
                if output is not None:
                    _io.info(f'Wrote {output}')
                where = f' of {output}' if output is not None else ''
                remaining = [problem for problem in remaining if problem.kind == 'error']
                for problem in remaining:
                    hint = ' --fix cannot shorten this line, e.g., a long comment; shorten it by hand.' if problem.message.startswith('Line exceeds') else ''
                    _io.error(f'Line {problem.line}{where}: {problem.message}{hint}')
                if remaining:
                    sys.exit(_io.PROBLEMS)

    if unparseable:
        sys.exit(_io.PARTLY_PARSED)

    if any(problem.kind == 'error' for problem in problems) and not args['--fix']:
        sys.exit(_io.PROBLEMS)

    if all(problem.kind == 'pass-through' for problem in problems) or args['--fix']:
        _io.done()
