"""
MCNP versions an input is checked and written for.
"""

import pathlib
import tomllib
import typing

from . import abc

DEFAULT = '6.1'

# Widest line each version reads, in columns.
WIDTHS = {'6.1': 80, '6.3': 128}


def width(version: str) -> int:
    """
    Finds the widest line MCNP ``version`` reads.

    Raises:
        Error: Unknown version.
    """

    if version not in WIDTHS:
        raise abc.Error(f'Unknown MCNP version {version!r}; the versions are {" and ".join(WIDTHS)}.', f'{version=}')
    return WIDTHS[version]


def configured(path: pathlib.Path) -> str:
    """
    Finds the MCNP version for an input file: ``target-version`` in the ``[tool.pymcnp]`` table of the closest
    ``pyproject.toml`` with such a table, in the file's directory or one above it, or ``DEFAULT``.

    Parameters:
        path: Path of the input file.

    Raises:
        Error: The ``pyproject.toml`` cannot be read or names an unknown version.
    """

    for directory in path.resolve().parents:
        config = directory / 'pyproject.toml'
        if not config.is_file():
            continue
        try:
            tool: typing.Any = tomllib.loads(config.read_text(encoding='utf-8')).get('tool', {})
        except (OSError, ValueError) as err:
            raise abc.Error(f'Cannot read {config}: {err}', f'{config=}') from err
        if 'pymcnp' not in tool:
            continue
        version = tool['pymcnp'].get('target-version', DEFAULT)
        if not isinstance(version, str) or version not in WIDTHS:
            raise abc.Error(f'{config}: unknown target-version {version!r}; the versions are {" and ".join(map(repr, WIDTHS))}.', f'{config=}')
        return version

    return DEFAULT
