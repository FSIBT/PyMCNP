# PyMCNP CLI

The `pymcnp` command checks and formats MCNP input files, visualizes their geometry, runs MCNP, and converts and plots
the results. Only `pymcnp run` needs MCNP. The examples use the files in the
[examples directory](https://github.com/FSIBT/PyMCNP/tree/main/examples) of the repository.

Output files are written next to the input file. PDFs replace the extension, e.g., `example_00.pdf` for
`example_00.outp`; a file name without an extension, e.g., MCNP's default `outp`, gets one added: `outp.pdf`.
`pymcnp convert` appends its extension to the whole file name, e.g., `example_00.outp.csv`, so that the OUTP and PTRAC
files of one run do not write the same file.

## Exit codes

Every command exits with one of these codes:

| Exit code | Meaning |
|---|---|
| 0 | Success. |
| 1 | The input or output has problems, or the command failed, e.g., a line wider than MCNP reads, a run of MCNP that failed, or a PTRAC file without events to convert. |
| 2 | Usage error, e.g., an unknown option or command, or a cell, surface or tally that is not in the file; or a file that does not exist, is a directory, or is not a text file, e.g., a binary PTRAC file, or is UTF-16 text (save it as UTF-8). Text that is not UTF-8 is read as Latin-1, with a warning. |
| 3 | PyMCNP cannot parse all of a file, e.g., a card, an input with two cells of one number, a file of another kind, or an OUTP tally in a layout PyMCNP cannot parse yet. The command warns with the line where parsing stopped and works with the part before it, if it can. |

A file gets the same code from every command that reads it. An OUTP tally in a layout PyMCNP cannot parse yet is only
a warning: `convert`, and `plot` of a parsed tally, exit 0, but `plot` of that tally exits 3, as does `convert` if no
tally is left to convert. A card of an input file that PyMCNP cannot parse is named
with its line number, as `pymcnp check` does. A data card leaves the cards before it; a cell or surface card, or an
input that parses but is not valid, e.g., two cells with one number, leaves nothing to work with.

## Commands

### Check

    pymcnp check example_00.inp
    pymcnp check --diff model.inp
    pymcnp check --fix model.inp
    pymcnp check --fix -o fixed.inp model.inp
    pymcnp check --fix --pass-through model.inp
    pymcnp check --target-version=6.3 model.inp

`pymcnp check` parses an input file and looks for lines wider than MCNP reads: 80 columns, or
128 with `--target-version=6.3` (see [below](#mcnp-versions)). `--diff` shows how PyMCNP would
rewrap them and `--fix` rewrites the file in place, or, with `-o`/`--output=<file>`, writes the fixed file to `<file>`
and leaves the input as it is. The exit code says what it found:

| Exit code | Meaning |
|---|---|
| 0 | No problems (or `--fix` reformatted the file and no error is left). |
| 1 | Lines wider than MCNP reads, or something else the MCNP version rejects; with `--fix`, those it cannot fix, e.g., long comments. |
| 2 | Usage error, e.g., `--output` without `--fix` or an unknown `--target-version`, or the file does not exist or cannot be read as text, or the `--output` file cannot be written. |
| 3 | PyMCNP cannot parse a card, or the file, e.g., two cells with one number; checking stops there. `--fix` refuses to rewrite such a file, and writes no `--output` file. |

![pymcnp check example_00.inp](images/cli_check_ok.svg)

![pymcnp check --diff with a line over 80 columns](images/cli_check_diff.svg)

![pymcnp check with a card PyMCNP cannot parse](images/cli_check_unparsed.svg)

The last image is `pymcnp check files/inp/todo_13.inp`, an input of the repository with a lattice card that PyMCNP cannot parse
yet; `check` names its line. `docs/make_images.py` makes all the images.

(mcnp-versions)=
#### MCNP versions

`--target-version` names the MCNP version the file is for:

| Version | Widest line | Also an error |
|---|---|---|
| `6.1` (default) | 80 columns | |
| `6.3` | 128 columns | dose factors built into `df`, e.g., `df5 ic=10`, which MCNP 6.3 no longer has |

A file that is clean for 6.1 fits both versions, except for those dose factors. For a project that only uses MCNP 6.3, set the
version in the `pyproject.toml` in the directory of the input files or one above it; `pymcnp check` and `pymcnp lsp` read it:

```toml
[tool.pymcnp]
target-version = "6.3"
```

The closest `pyproject.toml` with a `[tool.pymcnp]` table counts, and the option overrides it. In Python, use
`Check(path, target_version='6.3')`, `inp.to_mcnp('6.3')` and `inp.to_file(path, '6.3')`; `to_mcnp` and `to_file` do not read
`pyproject.toml`. Output files need no version: PyMCNP reads those of both.

#### Cards PyMCNP cannot parse

By default, one data card PyMCNP cannot parse stops the check, and `--fix` leaves the file as it is. If the card is
correct, `--pass-through` copies it unchanged, with a warning that names its line, and checks and fixes the rest of the
file. The exit code is then that of the rest. Read the warnings: a misspelled card, e.g., `spd1` for `sp1`, is copied, too.
Cell and surface cards must always parse. `pymcnp run` has the same option. For what you can change in such an input in
Python, see [Cards PyMCNP cannot parse](#cards-pymcnp-cannot-parse).

#### What `--fix` writes

`--fix` writes the file as PyMCNP prints it, which is equivalent but not identical: shorthands such as `511i` become
explicit values. It writes UTF-8, also for a file that was not UTF-8 and was read as Latin-1. Commit or copy the file
first, or write the fixed file elsewhere with `--output`; the line numbers of lines it cannot shorten are then those of
the output.

### Visualize

    pymcnp visualize example_00.inp
    pymcnp visualize -s 2,3 example_00.inp
    pymcnp visualize --cells-skip=777,999 --pdf example_00.inp

Without options, `pymcnp visualize` shows all cells and then all surfaces in a [PyVista](https://pyvista.org) window.
The options take comma-separated numbers. With `--pdf`, it writes a PDF next to the input instead of opening a window,
named after the option: `example_00-surface_2_3.pdf`, `example_00-cells-skip.pdf`, `example_00-cells.pdf`, and so on.
It exits with 2 if a listed cell or surface does not exist or an option is not a list of numbers, and with 1 if PyMCNP
cannot visualize the geometry. If PyMCNP cannot parse the input, it exits with 3, as `pymcnp check` does: for a data
card, it warns with the card's line number and draws the cells and surfaces; for a cell or surface card, or an input
that is not valid, it draws nothing.

### Run

    pymcnp run example_00.inp
    pymcnp run -c mcnp6.3 -p runs sphere-*.inp

`pymcnp run` needs MCNP. It runs the given inputs in parallel, at most one per CPU, with the command given by `-c` (default
`mcnp6`, found on `PATH`; MCNP finds its data through `DATAPATH`). `-p` names the directory for the runs (default: the
current directory). It creates `<path>/pymcnp-<timestamp>/` with one directory per input, `run-00000`, `run-00001`, ...,
each holding `run-0000N.inp`, `.outp`, `.ptrac`, `.runtpe`, and `.log` (the standard output of MCNP); files such as
`meshtal` keep MCNP's default names. It exits with 1 if a run failed or the MCNP command is not found, and with 2 if an
input does not exist or cannot be read. If PyMCNP cannot parse an input, e.g., a card, whose cards from there on would be
missing from the run, it warns, with the card's line number, runs nothing, and exits with 3; `--pass-through` copies data
cards it cannot parse unchanged instead. For more control, e.g., run names or hooks, use [`pymcnp.Run`](pymcnp.md) in Python.

### Convert

    pymcnp convert outp --csv example_00.outp
    pymcnp convert ptrac --parquet example_02.ptrac
    pymcnp convert meshtal --csv meshtal.msht

`pymcnp convert` writes a CSV or parquet file next to the input, e.g., `example_00.outp.csv`. For OUTP files, it writes all
parsed tallies; for PTRAC files, one row per event; for MESHTAL files, the rows of all mesh tallies, with a `number`
column for the tally number. A tally in an OUTP layout PyMCNP cannot parse yet is left out, and PyMCNP issues a warning
naming it. If PyMCNP cannot parse part of an OUTP or PTRAC file, it writes what it parsed before that part, warns
with the line where parsing stopped (for PTRAC, the start of the history that holds the bad line), and exits with 3,
as `pymcnp visualize` does. If there is nothing to convert, it writes no file and exits with 1, or with 3 if that is
because PyMCNP cannot parse the tallies or the file, e.g., a file of another kind. For an OUTP file of a run MCNP
stopped with a fatal error, which has no tallies, it names the error, e.g., "MCNP stopped with a fatal error: illegal
entry: xdmf". Large PTRAC files are better streamed in Python with `Ptrac.to_parquet`.

### Plot

    pymcnp plot example_00.outp 1
    pymcnp plot --pdf example_00.outp 1

`pymcnp plot` plots one tally of an OUTP file, given by its number, with one figure per combination of the other bins
(e.g., surface facet and angle bin). With `--pdf`, it writes all figures to `example_00.pdf` instead of showing them.
It exits with 2 if the tally is not in the file, and with 3 ("Tally not parsed.") if it is in a layout PyMCNP cannot
parse yet. If PyMCNP cannot parse part of the file, it plots the tally if it was parsed, warns, and exits with 3.

For tally 1 of `example_00.outp`, these are six figures, the three facets of surface 2 times the two angle bins (shown
here side by side):

![The six figures of pymcnp plot example_00.outp 1](images/do_plot.png)

### Editors

    pymcnp lsp

`pymcnp lsp` is a [language server](https://microsoft.github.io/language-server-protocol/) for MCNP input files. Editors
start it themselves; you only tell yours to use it. While you type, it marks

* what the [MCNP version](#mcnp-versions) rejects, e.g., lines wider than 80 columns, as errors, and
* data, cell and surface cards PyMCNP cannot parse, as warnings: all of them, while `pymcnp check` stops at the first.

The editor's "format document" command writes the file as `pymcnp check --fix --pass-through` does: long lines are wrapped,
shorthands are written out, and cards PyMCNP cannot parse stay unchanged. It fails, and changes nothing, if a cell or
surface card does not parse.

`pymcnp` must be on the `PATH` of the editor; otherwise give its full path, e.g., `/home/me/venv/bin/pymcnp`. The examples
use the extensions `.inp`, `.mcnp` and `.i`; change them to yours.

**Neovim** (0.11 or newer), in `init.lua`:

```lua
vim.filetype.add({ extension = { inp = 'mcnp', mcnp = 'mcnp', i = 'mcnp' } })
vim.lsp.config('pymcnp', { cmd = { 'pymcnp', 'lsp' }, filetypes = { 'mcnp' } })
vim.lsp.enable('pymcnp')
```

`:lua vim.lsp.buf.format()` formats the file.

**Helix**, in `~/.config/helix/languages.toml`:

```toml
[language-server.pymcnp]
command = "pymcnp"
args = ["lsp"]

[[language]]
name = "mcnp"
scope = "source.mcnp"
file-types = ["inp", "mcnp", "i"]
comment-token = "c"
language-servers = ["pymcnp"]
```

**Emacs** (29 or newer, with its built-in Eglot), in `init.el`; start it with `M-x eglot`:

```elisp
(define-derived-mode mcnp-mode prog-mode "MCNP")
(add-to-list 'auto-mode-alist '("\\.\\(inp\\|mcnp\\|i\\)\\'" . mcnp-mode))
(with-eval-after-load 'eglot
  (add-to-list 'eglot-server-programs '(mcnp-mode . ("pymcnp" "lsp"))))
```

If Emacs says "untrusted content" and marks nothing, add the directory of your inputs to its `trusted-content` option, e.g.,
`(setq trusted-content '("~/mcnp/"))`.

For MCNP 6.3, set the version in `pyproject.toml`, or add `--target-version=6.3` after `lsp`.

**Visual Studio Code** starts language servers only from an extension. PyMCNP does not have one yet; an extension that runs
any language server can start `pymcnp lsp`.

## Manual Pages

The manual page for `pymcnp`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/main.py
   :language: text
   :start-after: """
   :end-before: """
```

### pymcnp check

The manual page for `pymcnp check`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/check.py
   :language: text
   :start-after: """
   :end-before: """
```

### pymcnp convert

The manual page for `pymcnp convert`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/convert.py
   :language: text
   :start-after: """
   :end-before: """
```

### pymcnp plot

The manual page for `pymcnp plot`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/plot.py
   :language: text
   :start-after: """
   :end-before: """
```

### pymcnp lsp

The manual page for `pymcnp lsp`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/lsp.py
   :language: text
   :start-after: """
   :end-before: """
```

### pymcnp run

The manual page for `pymcnp run`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/run.py
   :language: text
   :start-after: """
   :end-before: """
```

### pymcnp visualize

The manual page for `pymcnp visualize`:

```{eval-rst}
.. literalinclude:: ../../src/pymcnp/_cli/visualize.py
   :language: text
   :start-after: """
   :end-before: """
```
