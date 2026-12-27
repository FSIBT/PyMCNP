"""
Usage:
    pymcnp lsp [options]

Options:
    --stdio                 Talk over standard input and output, which is
                            always the case; some editors add this option.
    --target-version=<version>  MCNP version the files are for, 6.1 or 6.3.

Runs a language server for MCNP input files, which editors start themselves.
It marks the lines "pymcnp check" reports: what the MCNP version
rejects as errors, e.g., lines wider than 80 columns for 6.1, and cards PyMCNP
cannot parse as warnings, all of them, not only the first. As there, the
version is --target-version, or else target-version in the [tool.pymcnp] table
of the closest pyproject.toml above the file, or else 6.1. "Format document" writes the file as "pymcnp check --fix
--pass-through" does, i.e., cards PyMCNP cannot parse stay unchanged.

Exit codes:
    0    The editor stopped the server.
    1    The editor closed the connection without stopping the server.
    2    Usage error, e.g., an unknown version.
"""

import sys
import json
import queue
import typing
import warnings
import threading
import functools
import contextlib
import pathlib
import urllib.parse
import urllib.request

import pymcnp

from . import _io
from .. import abc
from .. import _target
from ..inp.card import Cell
from ..inp.card import Data
from ..inp.card import Surface
from ..Inp import Inp
from ..Inp import _target_problems
from ..Inp import _cards
from ..Inp import _card_error

_ERROR = 1
_WARNING = 2

# Error codes of JSON-RPC and of the language server protocol.
_INVALID_REQUEST = -32600
_METHOD_NOT_FOUND = -32601
_INTERNAL_ERROR = -32603
_REQUEST_FAILED = -32803

# Seconds without a message before the changed files' cards are checked, and before the whole files are, which takes longer.
_CARDS_DELAY = 0.2
_FILE_DELAY = 1.0


def _units(text: str) -> int:
    """
    Counts UTF-16 code units, in which the protocol counts columns.
    """

    return len(text.encode('utf-16-le', 'surrogatepass')) // 2


def _diagnostic(line: int, start: int, end: int, severity: int, message: str) -> dict:
    return {
        'range': {'start': {'line': line, 'character': start}, 'end': {'line': line, 'character': end}},
        'severity': severity,
        'source': 'pymcnp',
        'message': message,
    }


def _version(uri: str) -> str:
    """
    Finds the MCNP version for a file from the ``pyproject.toml`` above it; a file not on disk has the default.
    """

    parts = urllib.parse.urlsplit(uri)
    return _target.configured(pathlib.Path(urllib.request.url2pathname(parts.path))) if parts.scheme == 'file' else _target.DEFAULT


@functools.lru_cache(maxsize=2**15)
def _card_message(union: type[Cell | Surface | Data], card: str) -> str | None:
    """
    Says why a card does not parse, or returns None if it does. The answers are kept, since a change to a file leaves most
    of its cards as they were.
    """

    error = _card_error(union, card)
    return None if error is None else f'PyMCNP cannot parse this card: {str(error).splitlines()[0]}'


def card_diagnostics(text: str, target_version: str = _target.DEFAULT) -> list[dict]:
    """
    Finds the problems of the lines and single cards of an input file, as language server diagnostics.

    Parameters:
        text: Text of the input file.
        target_version: MCNP version the file is for.

    Returns:
        A diagnostic per problem for ``target_version``, e.g., a line that is too wide, and per card PyMCNP cannot parse.
    """

    lines = text.replace('\r\n', '\n').split('\n')
    found = []
    width = _target.width(target_version)
    for number, message in _target_problems(lines, target_version):
        line = lines[number - 1]
        # A wide line is marked from the first column MCNP does not read.
        start = next((index for index in range(len(line)) if len(line[: index + 1].expandtabs(8)) > width), len(line) - len(line.lstrip()))
        found.append(_diagnostic(number - 1, _units(line[:start]), _units(line), _ERROR, message))

    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for number, card, _, union in _cards(lines):
            if message := _card_message(union, card):
                line = lines[number - 1]
                found.append(_diagnostic(number - 1, _units(line) - _units(line.lstrip()), _units(line), _WARNING, message))

    return found


def file_diagnostics(text: str) -> list[dict]:
    """
    Finds out whether an input file whose cards all parse is valid as a whole, e.g., has no two cells with one number.

    Parameters:
        text: Text of the input file.

    Returns:
        A diagnostic for the first line, or none if the file is valid or empty.
    """

    if not text.strip():
        return []

    text = text.replace('\r\n', '\n')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:
            message = 'Expected end of file.' if Inp.from_mcnp(text)[1].strip() else ''
        except abc.Error as err:
            message = str(err).splitlines()[0] if err.stack else ' '.join(str(err).split())

    return [_diagnostic(0, 0, _units(text.partition('\n')[0]), _WARNING, f'PyMCNP cannot parse this file: {message}')] if message else []


def formatted(text: str, target_version: str = _target.DEFAULT) -> str:
    """
    Formats an input file, as ``pymcnp check --fix --pass-through`` does, and keeps its line ends.

    Raises:
        abc.Error: PyMCNP cannot parse the input.
    """

    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        inp, remainder = Inp.from_mcnp(text, pass_through=True)
        if remainder.strip():
            raise abc.Error('Expected end of file.', f'{remainder[:80]=}')
        result = inp.to_mcnp(target_version)

    return result.replace('\n', '\r\n') if '\r\n' in text else result


def _failure(err: Exception) -> dict:
    return _diagnostic(0, 0, 0, _WARNING, f'PyMCNP failed on this file: {type(err).__name__}: {err}')


class Server:
    """
    Represents language servers for MCNP input files.

    Attributes:
        output: Binary stream the messages to the editor are written to.
        target_version: MCNP version of all files, or None for the version in the ``pyproject.toml`` above each.
        documents: Texts of the open files, by URI.
    """

    def __init__(self, output: typing.IO[bytes], target_version: str | None = None):
        self.output = output
        self.target_version = target_version
        self.documents: dict[str, str] = {}
        # Files changed since their diagnostics were sent.
        self.changed: dict[str, None] = {}
        # Files not checked as a whole since they changed.
        self.unchecked: dict[str, None] = {}
        # Diagnostics of the cards, and of the whole files, by URI.
        self.cards: dict[str, list[dict]] = {}
        self.files: dict[str, list[dict]] = {}
        self.is_shut_down = False

    def send(self, **message: typing.Any) -> None:
        body = json.dumps({'jsonrpc': '2.0', **message}).encode()
        self.output.write(b'Content-Length: %d\r\n\r\n' % len(body) + body)
        self.output.flush()

    def _publish(self, uri: str) -> None:
        found = self.cards.get(uri, []) + self.files.get(uri, [])
        self.send(method='textDocument/publishDiagnostics', params={'uri': uri, 'diagnostics': found})

    def check_cards(self) -> None:
        """
        Checks the lines and cards of every changed file, and sends the diagnostics.

        What the last check of the whole file found stays until the next one, unless a card does not parse.
        """

        for uri in self.changed:
            try:
                self.cards[uri] = card_diagnostics(self.documents[uri], self.target_version or _version(uri))
            except abc.Error as err:
                self.cards[uri] = [_diagnostic(0, 0, 0, _WARNING, str(err).splitlines()[0])]
            except Exception as err:  # noqa: BLE001
                # One file must not stop the server.
                self.cards[uri] = [_failure(err)]
            if any(found['severity'] == _WARNING for found in self.cards[uri]):
                self.files.pop(uri, None)
                self.unchecked.pop(uri, None)
            else:
                self.unchecked[uri] = None
            self._publish(uri)
        self.changed.clear()

    def check_files(self) -> None:
        """
        Checks as a whole every file changed since the last time, and sends the diagnostics if they are different.
        """

        for uri in self.unchecked:
            before = self.files.get(uri, [])
            try:
                self.files[uri] = file_diagnostics(self.documents[uri])
            except Exception as err:  # noqa: BLE001
                self.files[uri] = [_failure(err)]
            if self.files[uri] != before:
                self._publish(uri)
        self.unchecked.clear()

    def handle(self, message: dict) -> bool:
        """
        Handles one message.

        Returns:
            False if the message ends the server.
        """

        method = message.get('method')
        if method == 'exit':
            return False
        if method is None:
            # A response; the server sends no requests.
            return True

        if 'id' not in message:
            self.notify(method, message.get('params') or {})
            return True

        try:
            self.send(id=message['id'], result=self.request(method, message.get('params') or {}))
        except LookupError as err:
            self.send(id=message['id'], error={'code': _METHOD_NOT_FOUND if err.args == (method,) else _INVALID_REQUEST, 'message': f'{method}: not supported or unknown file.'})
        except abc.Error as err:
            self.send(id=message['id'], error={'code': _REQUEST_FAILED, 'message': f'PyMCNP cannot format the file: {str(err).splitlines()[0]}'})
        except Exception as err:  # noqa: BLE001
            self.send(id=message['id'], error={'code': _INTERNAL_ERROR, 'message': f'{type(err).__name__}: {err}'})
        return True

    def notify(self, method: str, params: dict) -> None:
        """
        Handles a notification; unknown ones are ignored, as the protocol asks.
        """

        uri = params.get('textDocument', {}).get('uri')
        if method == 'textDocument/didOpen':
            self.documents[uri] = params['textDocument']['text']
            self.changed[uri] = None
        elif method == 'textDocument/didChange' and params['contentChanges']:
            # The server asks for the whole text with every change.
            self.documents[uri] = params['contentChanges'][-1]['text']
            self.changed[uri] = None
        elif method == 'textDocument/didClose':
            for state in (self.documents, self.changed, self.unchecked, self.cards, self.files):
                state.pop(uri, None)
            self.send(method='textDocument/publishDiagnostics', params={'uri': uri, 'diagnostics': []})

    def request(self, method: str, params: dict) -> typing.Any:
        """
        Handles a request.

        Returns:
            Result of the request.

        Raises:
            LookupError: Unknown method or file.
            abc.Error: PyMCNP cannot parse the file.
        """

        if method == 'initialize':
            return {
                'capabilities': {'textDocumentSync': {'openClose': True, 'change': 1}, 'documentFormattingProvider': True},
                'serverInfo': {'name': 'pymcnp', 'version': pymcnp.__version__},
            }
        if method == 'shutdown':
            self.is_shut_down = True
            return None
        if method == 'textDocument/formatting':
            uri = params['textDocument']['uri']
            text = self.documents[uri]
            result = formatted(text, self.target_version or _version(uri))
            if result == text:
                return []
            end = {'line': text.count('\n'), 'character': _units(text.rpartition('\n')[2])}
            return [{'range': {'start': {'line': 0, 'character': 0}, 'end': end}, 'newText': result}]

        raise LookupError(method)


def _read(source: typing.IO[bytes]) -> dict | None:
    """
    Reads one message, or returns None at the end of the stream.
    """

    length = None
    while line := source.readline():
        if not line.strip():
            if length is None:
                continue
            body = source.read(length)
            return json.loads(body) if len(body) == length else None
        name, _, value = line.partition(b':')
        if name.strip().lower() == b'content-length':
            length = int(value)
    return None


def serve(source: typing.IO[bytes], output: typing.IO[bytes], target_version: str | None = None) -> bool:
    """
    Serves an editor until it exits or closes the connection.

    Files are checked only once no message is waiting, so typing fast in a large file does not queue up checks.

    Returns:
        True if the editor shut the server down as the protocol asks.
    """

    server = Server(output, target_version)
    messages: queue.Queue[dict | None] = queue.Queue()

    def read() -> None:
        message: dict | None = {}
        # Nothing follows ``exit``; a thread still reading when Python exits would abort it.
        while message is not None and message.get('method') != 'exit':
            try:
                message = _read(source)
            except ValueError:
                message = None
            messages.put(message)

    threading.Thread(target=read, daemon=True).start()
    while True:
        try:
            message = messages.get(timeout=_CARDS_DELAY if server.changed else _FILE_DELAY if server.unchecked else None)
        except queue.Empty:
            if server.changed:
                server.check_cards()
            else:
                server.check_files()
            continue
        if message is None or not server.handle(message):
            return server.is_shut_down


def main() -> None:
    """
    Executes the ``pymcnp lsp`` command.
    """

    version = _io.docopt(__doc__)['--target-version']
    if version is not None:
        try:
            _target.width(version)
        except abc.Error as err:
            _io.fail(str(err).splitlines()[0], _io.USAGE)

    output = typing.cast(typing.IO[bytes], sys.stdout.buffer)
    # Only messages may go to standard output.
    with contextlib.redirect_stdout(sys.stderr):
        is_clean = serve(typing.cast(typing.IO[bytes], sys.stdin.buffer), output, version)
    if not is_clean:
        sys.exit(_io.PROBLEMS)
