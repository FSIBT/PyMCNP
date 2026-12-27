import io
import sys
import json
import subprocess

import pytest

import pymcnp
from pymcnp._cli import lsp

URI = 'file:///a.inp'
SOURCE = 'title\n1 0 -1 imp:n=1\n2 0 1 imp:n=0\n\n1 so 5\n\nxyzzy 1 2r\nsi1 0 3i 4\nfoo 2\nnps 10\n'


def diagnostics(text: str) -> list[dict]:
    return lsp.card_diagnostics(text) + lsp.file_diagnostics(text)


def frame(*messages: dict) -> bytes:
    bodies = [json.dumps({'jsonrpc': '2.0', **message}).encode() for message in messages]
    return b''.join(b'Content-Length: %d\r\n\r\n' % len(body) + body for body in bodies)


def unframe(data: bytes) -> list[dict]:
    stream = io.BytesIO(data)
    messages = []
    while (message := lsp._read(stream)) is not None:
        messages.append(message)
    return messages


def opened(text: str) -> dict:
    return {'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': URI, 'text': text}}}


def request(method: str, uri: str = URI) -> list[dict]:
    output = io.BytesIO()
    server = lsp.Server(output)
    server.handle(opened(SOURCE))
    server.handle({'id': 1, 'method': method, 'params': {'textDocument': {'uri': uri}}})
    return unframe(output.getvalue())


def test_diagnostics_name_every_card_that_does_not_parse() -> None:
    found = lsp.card_diagnostics(SOURCE)
    assert [(item['range']['start']['line'], item['severity']) for item in found] == [(6, 2), (8, 2)]
    assert 'cannot parse this card' in found[0]['message']


def test_diagnostics_of_wide_lines_start_at_column_81() -> None:
    # Columns count in UTF-16 code units, of which the emoji has two.
    line = 'c \N{GRINNING FACE}' + 'x' * 90
    (found,) = diagnostics(SOURCE.replace('xyzzy 1 2r', line).replace('foo 2\n', ''))
    assert found['severity'] == 1
    assert found['range'] == {'start': {'line': 6, 'character': 81}, 'end': {'line': 6, 'character': 94}}


def test_diagnostics_of_the_whole_file() -> None:
    assert diagnostics('') == []
    assert diagnostics(SOURCE.replace('xyzzy 1 2r\n', '').replace('foo 2\n', '')) == []
    assert lsp.card_diagnostics('title\n1 0 -1\n1 0 1\n\n1 so 5\n\nnps 10\n') == []
    (found,) = lsp.file_diagnostics('title\n1 0 -1\n1 0 1\n\n1 so 5\n\nnps 10\n')
    assert 'cannot parse this file' in found['message']


def test_formatting_keeps_unknown_cards_and_line_ends() -> None:
    expected = SOURCE.replace('0 3i 4', '0 1 2 3 4')
    assert lsp.formatted(SOURCE) == expected
    assert lsp.formatted(SOURCE.replace('\n', '\r\n')) == expected.replace('\n', '\r\n')
    (response,) = request('textDocument/formatting')
    (edit,) = response['result']
    assert edit == {'range': {'start': {'line': 0, 'character': 0}, 'end': {'line': 10, 'character': 0}}, 'newText': expected}


@pytest.mark.parametrize('method, uri, code', [('foo/bar', URI, -32601), ('textDocument/formatting', 'file:///b.inp', -32600)])
def test_request_errors(method, uri, code) -> None:
    (response,) = request(method, uri)
    assert response['error']['code'] == code


def test_formatting_a_file_that_does_not_parse_is_an_error() -> None:
    output = io.BytesIO()
    server = lsp.Server(output)
    server.handle(opened('title\n1 0 -1 foo=3\n\n1 so 5\n\nnps 10\n'))
    server.handle({'id': 1, 'method': 'textDocument/formatting', 'params': {'textDocument': {'uri': URI}}})
    (response,) = unframe(output.getvalue())
    assert response['error']['code'] == -32803


def test_failure_on_one_file_does_not_stop_the_server(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(text: str, target_version: str) -> None:
        raise RuntimeError('oops')

    monkeypatch.setattr(lsp, 'card_diagnostics', fail)
    monkeypatch.setattr(lsp, 'formatted', fail)
    output = io.BytesIO()
    server = lsp.Server(output)
    server.handle(opened(SOURCE))
    server.check_cards()
    server.handle({'id': 1, 'method': 'textDocument/formatting', 'params': {'textDocument': {'uri': URI}}})
    published, response = unframe(output.getvalue())
    assert 'oops' in published['params']['diagnostics'][0]['message']
    assert response['error']['code'] == -32603


def test_whole_file_is_checked_after_its_cards() -> None:
    twice = 'title\n1 0 -1\n1 0 1\n\n1 so 5\n\nnps 10\n'

    def change(text: str) -> None:
        server.handle({'method': 'textDocument/didChange', 'params': {'textDocument': {'uri': URI}, 'contentChanges': [{'text': text}]}})

    def counts() -> list[int]:
        found = [len(message['params']['diagnostics']) for message in unframe(output.getvalue())]
        output.seek(0)
        output.truncate()
        return found

    output = io.BytesIO()
    server = lsp.Server(output)
    server.handle(opened(twice))
    server.check_cards()
    assert counts() == [0]
    server.check_files()
    assert counts() == [1]

    # What the whole file has wrong stays while its cards change, until it is checked again.
    change(twice.replace('10', '20'))
    server.check_cards()
    server.check_files()
    assert counts() == [1]
    change(twice.replace('1 0 1', '2 0 1'))
    server.check_cards()
    server.check_files()
    assert counts() == [1, 0]

    # A card that does not parse is the only problem reported.
    change(twice.replace('nps', 'foo'))
    server.check_cards()
    assert not server.unchecked
    assert counts() == [1]


def test_session_over_standard_streams() -> None:
    # As an editor does: only messages may be on standard output.
    process = subprocess.Popen([sys.executable, '-m', 'pymcnp._cli.main', 'lsp', '--stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None and process.stdout is not None
    process.stdin.write(frame({'id': 1, 'method': 'initialize', 'params': {}}, {'method': 'initialized', 'params': {}}, opened('x')))
    process.stdin.write(frame({'method': 'textDocument/didChange', 'params': {'textDocument': {'uri': URI}, 'contentChanges': [{'text': SOURCE}]}}))
    process.stdin.flush()
    first, second = lsp._read(process.stdout), lsp._read(process.stdout)
    assert first is not None and second is not None
    assert first['result']['serverInfo'] == {'name': 'pymcnp', 'version': pymcnp.__version__}
    # The two versions of the file, sent at once, are checked once.
    assert len(second['params']['diagnostics']) == 2

    end = frame({'method': 'textDocument/didClose', 'params': {'textDocument': {'uri': URI}}}, {'id': 2, 'method': 'shutdown'}, {'method': 'exit'})
    out, _ = process.communicate(end, timeout=60)
    closed, stopped = unframe(out)
    assert closed['params']['diagnostics'] == []
    assert stopped['result'] is None
    assert process.returncode == 0


@pytest.mark.parametrize('data', [b'', b'Content-Length: 99\r\n\r\n{}', b'Content-Length: 1\r\n\r\n{'])
def test_closed_connection_ends_the_server(data) -> None:
    assert lsp.serve(io.BytesIO(data), io.BytesIO()) is False


def test_exit_ends_the_server_while_the_connection_is_open() -> None:
    # A thread still reading standard input when Python exits aborts it.
    with subprocess.Popen([sys.executable, '-m', 'pymcnp._cli.main', 'lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        assert process.stdin is not None and process.stderr is not None
        process.stdin.write(frame({'id': 1, 'method': 'shutdown'}, {'method': 'exit'}))
        process.stdin.flush()
        assert process.wait(timeout=60) == 0, process.stderr.read().decode()
