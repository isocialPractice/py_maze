# Contributing to py_maze

Thanks for taking an interest in py_maze. It is a small project with a
small number of rules, and all of them are here.

## What the Project Is

A command-line maze generator, solver and game written against the standard
library alone. There are no runtime dependencies and no test dependencies,
and a change that would add either needs a reason that could not be met
without it.

One type runs through the whole package. A maze is a **grid**: a list of
rows, each row a list of booleans, with `True` for a wall and `False` for a
cell the player can stand on. `grid[y][x]` addresses row `y`, column `x`,
and a cell is always the pair `(x, y)`. A maze carved by
`py_maze.generation` is the same object `py_maze.solving` walks,
`py_maze.rendering` draws and `py_maze.saves` writes out, so nothing is
converted along the way. New code reads and writes that grid rather than a
format of its own.

## Getting Set Up

Clone the repository and run it in place. Nothing needs installing to work
on it:

```bash
git clone https://github.com/isocialPractice/py_maze.git
cd py_maze
python -m py_maze --help
```

An editable install is only needed to exercise the `py_maze` console
script, and it wants pip with setuptools 61 or newer:

```bash
python -m pip install -e .
```

The project supports Python 3.10 and newer. `requires-python` in
`pyproject.toml` is the floor, and the classifiers beside it list every
version the suite is run on.

## Running the Tests

From the repository root:

```bash
python -m unittest discover -v
```

That is the whole test command. It is what the GitHub Actions workflow in
`.github/workflows/tests.yml` runs on Windows, Linux and macOS across every
supported Python version, so a suite that passes locally on one platform is
still checked on the other two.

The suite runs on any platform without skipping. Both the Windows and the
POSIX keyboard branches are driven through fake terminals, as is the console
mode switching, so no test is passed over for running on the wrong operating
system. Timing is driven through a fake clock rather than a real one, so a
test that measures a duration measures an exact one.

A single test, or a single class, while working on it:

```bash
python -m unittest test_py_maze.TestMazeGenerator -v
python -m unittest test_py_maze.TestMazeGenerator.test_every_maze_is_solvable -v
```

Every change lands with tests. A bug fix gets a test that fails before the
fix, a new option gets tests for what it does and what it refuses, and a
new public name gets a test that reaches it through `import py_maze`.

## The Comment and Docstring Convention

The two are not interchangeable here, and which one a piece of code takes
depends on whether the name is public:

- **Public names take docstrings.** Every module, class and function that
  is exported carries one, because `help(py_maze.solve_maze)` and any
  generated reference are built out of them. Functions use the `Args:`,
  `Returns:`, `Raises:` and `Yields:` sections already in use across the
  package, and describe the maze in the reader's terms rather than the
  implementation's.

  ```python
  def solve_maze(grid, start=None, end=None):
      """Find the shortest way through a maze with breadth-first search.

      Args:
          grid: 2D list of booleans (True = wall, False = path)
          start: Cell to solve from, defaulting to the entrance
          end: Cell to solve for, defaulting to the exit

      Returns:
          list: Cells from start to end inclusive, or None when the exit
          cannot be reached
      """
  ```

- **Internal helpers take comments.** A helper that is not exported keeps
  the existing lowercase comment style: a line or two above the definition
  saying what it is for, and the same `Args:` and `Returns:` wording in
  comment form where the shape is worth spelling out. Test helpers follow
  the same rule, since none of them are public.

  ```python
  def terminal_size(columns, lines):
      # build a terminal size for fit_to_terminal to measure against
      #
      # Args:
      #     columns: Characters across
      #     lines: Rows down
      #
      # Returns:
      #     os.terminal_size: The same type shutil.get_terminal_size returns
  ```

- **Comments say why, not what.** A comment that restates the line under it
  earns nothing. The ones worth writing record the reason a thing is done
  the way it is, such as `-h` being reserved by argparse, or a grid being
  carved fresh so a second call does not carve over the first.

A public name also goes in two more places: the `__all__` of the module it
lives in, and the re-export list in `py_maze/__init__.py`, so
`import py_maze` reaches it whichever module it lives in. There is a test
that checks the two agree.

Beyond that, follow the surrounding code: four-space indentation, lines
under 80 characters, `%` string formatting as the package already uses, and
no em dashes in prose or comments.

`TestRepositoryTextShape` reads that width back, on both sides of the
repository: every module under `py_maze/` is held under 80 characters, which
is the rule above, and `test_py_maze.py` itself to 85, which is a wider
number for a file whose test names are sentences. The two are separate
constants in the suite because they are separate numbers. The scripts under
`docs/_build/`, which generate and check the documentation site's published
files, are read to the package's number: they are Python the repository
carries and the walk over `py_maze/` says nothing about them.

Either one is a backstop rather than another rule about width: a line
continuation that arrives as whitespace leaves valid Python which still
passes, so the shape of the file is the only thing it changes and the only
thing left to read it by.

## Adding a Carving Algorithm

Every way of carving a maze lives in its own module under
`py_maze/algorithms/`, and every one is the same function to call:

```python
carve(width, height, rng) -> grid
```

A size and a random number generator in, a carved grid out, with the
entrance and the exit already opened by `open_ends`. Nothing is carried
between calls, which is what makes a seeded run repeatable: the carver reads
its size and its random numbers and touches nothing else.

A fourth algorithm is four small edits and nothing in `MazeGenerator`:

1. Write `py_maze/algorithms/<name>.py` with the carving function in it, its
   own `__all__` and a module docstring saying what kind of maze it carves.
2. Add it to `ALGORITHMS`, `ALGORITHM_NOTES` and `__all__` in
   `py_maze/algorithms/__init__.py`. The note is what `--algorithm --help`
   shows, so write it for a player choosing between them, and the `__all__`
   entry is what `from py_maze.algorithms import *` reads.
3. Re-export the function from `py_maze/__init__.py`, as any public name is.
4. Add the module to `PACKAGE_MODULES`, `TERMINAL_FREE_MODULES` and
   `TestLibrarySection.TABLED_MODULES` in `test_py_maze.py`, and give it a
   row in the `Carving` table on `docs/library.md`. `TestCarvingAlgorithms`
   then holds the new algorithm to every promise the others keep, without a
   test of its own being written.

An algorithm has to leave a maze that is solvable, that seals its border,
that leaves every cell standable, and that has exactly one route between any
two cells. `--braid` is what opens a maze up beyond that, and it works on
whatever a carver hands back.

## Adding a Way to Write a Maze

`--format` chooses between the picture py_maze draws and the JSON document
it writes, both of which live in `py_maze/saves.py`. A third form is:

1. A writer taking `(grid, collectibles, seed, solution)` and returning the
   whole file as one string, beside `save_lines` and `save_json`.
2. A reader taking `(text, source)` and returning
   `(grid, collectibles, seed)`, beside `parse_save` and `parse_json_save`,
   with a way for `parse_save` to recognize the form from the text in hand.
3. An entry in `FORMATS`, a branch in `write_save`, and the name in
   `saves.__all__` and `py_maze/__init__.py`.
4. A section in `docs/save-format.md` specifying it, a row in the
   `Save files` table on `docs/library.md` for every new name, and a refusal
   in `TestSaveFormatDocument.REFUSALS` for everything the reader turns down.

A reader hands back the grid and nothing more interpreted than that. The
entrance, the exit and a route through are read out of the grid every time,
which is what lets a maze from any of the three be played, solved and saved
as any other.

## Working on the Documentation

The documentation is a site, and its pages are Markdown files in `docs/` -
one page to a file, so the same file reads on GitHub and on the site.
`README.md` is the front door to it and nothing more: what it keeps is what
py_maze is, how to install it, the options a run reaches for most, and a
short stand-in for each page with that heading linking the page.

Nothing needs installing to work on it. GitHub Pages' own Markdown
processing builds the site, under the one layout in `docs/_layouts/` and the
stylesheet in `docs/assets/css/`, and
`.github/workflows/workflow.yml` deploys it on every push to `main`.

- **Editing a page** is editing its Markdown file. Detail belongs on the
  page rather than in the README, which is kept under 300 lines.
- **Adding a page** is the file, plus an entry in `docs/_data/nav.yml`, which
  is the side menu, plus a line in the README's documentation table.
  `TestDocumentationSite` fails on a page that is published without being
  reachable, and on one that carries no front matter, since a page without
  it is downloaded rather than read.
- **Changing how the site looks** means changing `DESIGN_LANGUAGE.md` and
  `docs/assets/css/site.css` together. `TestDesignLanguage` recomputes every
  contrast ratio the document writes down, holds each to 4.5:1, and fails on
  a colour that appears in one file and not the other.

The suite reads the pages as well as the code: the worked example on
`docs/library.md` is executed and compared character for character, every
command line the carving, braiding and scripting pages show is run, the name
tables are checked against every `__all__` they cover, and the project tree
on `docs/development.md` is resolved against the repository. Documentation
that drifts from the package fails the suite rather than a reader. It reads
them for their shape as well: this file, `CHANGELOG.md`, `README.md`,
`TODO.md`, `DESIGN_LANGUAGE.md`, `KNOWN_BUGS.md` and every page carry no two
blank lines in a row, which is the pair markdownlint MD012 names and which
renders as one. That is every Markdown document the repository root carries
that a person writes, and the root is read back to hold it so: a document
added there and to nothing else fails the suite rather than being quietly
left unread. What a tool writes is left out - `TODO-archive.md` and the
`CHANGELOG-<year>.md` files the two rolls move finished items and older
entries into - because the shape of those is the roll's rather than this
repository's. `.gitignore` names both, so neither is a document the
repository carries: each is written beside a working copy its roll has run
in, and a clone has neither. That `.gitignore` is read back for both
patterns, so a run that drops or negates either one fails a test rather than
leaving this paragraph and the three others that say the same thing wrong.
`CHANGELOG.md` opens with what that means for the two pointer lines the
changelog roll writes above its entries.

What is inside a fenced code block is left out of that count, as MD012
leaves it out: the blank lines in there belong to the code rather than to
the prose around it. Two of them between top-level definitions is what
PEP 8 asks and what every module of the package already does, so a page
showing a module - the `__all__` and the carving function of the new
algorithm above, say - is written in the repository's own style rather than
around the check.

The Python files are held to that PEP 8 rule directly rather than through
the exemption. Two blank lines in a row is correct between top-level
definitions, so `test_py_maze.py`, every module under `py_maze/` and every
script under `docs/_build/` are read for a run of three or more instead -
the length PEP 8 names nowhere.
Leave two where two belong and one between methods, and nothing here will
have anything to say about it.

A fence is read inside a blockquote as well as outside one, which matters
here because quoted prose is what this repository writes most of. The depth
a fence opened at is the depth that closes it, and a block ends with the
quote that held it. Every document is also held to closing every fence it
opens: an opening fence with nothing to close it reads to the end of its
document, and the blank lines below it would then be read as code and
reported by nobody while the suite stayed green.

### What the suite cannot tell you about the site

It reads the stylesheet and the layout as text. That catches a rule that
was deleted, renamed or contradicted by a second rule, and it is why the
table rules are pinned to the width each one belongs to rather than to the
declarations alone. What it cannot catch is what a browser then does with
them: `display: block` on a `<table>` reads as correct and wraps the rows
in a box no selector reaches, which is how a fix for the phone rendering
once cost every table on a desktop screen its width.

**The project takes no browser test dependency for this.** A rendered check
means Playwright and the browser binaries it downloads, on three operating
systems and every Python version in the matrix, for a static site of a
dozen-odd pages - against a project that installs nothing to run, nothing to
test and nothing to build its documentation. The cost is not worth the
coverage, and the decision is recorded here rather than left to be
rediscovered.

So a change to a layout rule is checked by rendering it, by hand, at the
three widths the rules are written for: **360px**, where the menu is a
drawer and the wide name table on `docs/library.md` has to scroll while the
page does not; **1100px**, where a long page's contents are folded above
the text rather than beside it; and **1280px**, where two tables of
different widths on one page both have to end at the paragraph edge and that
same contents panel stands in the column beside them. Say in the pull
request that you did it and what you saw.

## The Version Number

The version is a [PEP 440](https://peps.python.org/pep-0440/) pre-release
counter, `1.0.0aN`, counting up to the first published release. py_maze is not
published to any registry, so the number says where it is going rather than
where it has been, and the `1.0.0` core does not move until it actually
releases.

**That destination was spent once already.** The semantic-versioning scheme
this one replaced reached `1.0.0` on 2025-12-25, so the entry for it is headed
`## [1.0.0 under semver]` in `CHANGELOG.md`, and the plain `## [1.0.0]` is
left for the release the counter is climbing to. Nothing else takes that
heading.

It lives in exactly one place, `__version__` in `py_maze/version.py`.
Everything else reads it from there:

- `py_maze/__init__.py` re-exports it as `py_maze.__version__`
- `pyproject.toml` reads that attribute, so the manifest carries no number
  of its own:

  ```toml
  dynamic = ["version"]

  [tool.setuptools.dynamic]
  version = { attr = "py_maze.__version__" }
  ```

- the `--version` flag prints the same value
- the test suite checks that the newest **dated** entry in
  `CHANGELOG.md` is that version, so a run that bumps the counter and
  forgets the entry fails rather than matching some older heading

So a version change edits that one string and adds the matching changelog
entry. Do not add a version number anywhere else, and do not edit the version
as part of a feature change: versioning is its own step.

**A pre-release segment holds exactly one number**, which is the thing to know
before reaching for a bigger step. There is no patch, minor or major to move:
the counter advances by one for any change that earns a version at all,
whatever the size of it, so `1.0.0a7` becomes `1.0.0a8` whether the change was
a typo fix or a new command-line option. Write the normalized spelling,
`1.0.0a8` - `1.0.0-alpha.8` is the same version to the tooling and a different
string to a reader. Never reach for a `.dev`, `.post` or `+local` segment to
carry what the counter cannot hold: each already means something specific, and
a version with a local segment cannot be published at all.

## Changes and Pull Requests

- **`CHANGELOG.md`** follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
  and the version is the [PEP 440](https://peps.python.org/pep-0440/) counter
  described above. A user-visible change gets an entry under `Added`,
  `Changed`, `Fixed` or `Removed`, written for someone using py_maze rather
  than someone reading the diff.
- **Version weight goes in the entry, not in the number.** A bug fix that
  changes no interface, a new option with the current behaviour unchanged, and
  a change to how py_maze is run or imported are three different sizes of
  change, and all three advance the counter by exactly one - so say which it
  was in the entry, where a reader can see it.
- **Documentation and repository chores advance nothing at all.** They go
  above the version entries, under the dateless heading Keep a Changelog
  reserves for work that has no number yet:

  ```markdown
  ## [Unreleased]

  ### Changed

  - What the chore changed, written for a reader rather than for the diff.
  ```

  That heading carries no version and no date, where every entry below it
  reads `## [x.y.z] - YYYY-MM-DD`, and its content folds into the next
  version's entry when one is written. The suite reads both shapes and holds
  `__version__` against the newest **dated** entry, so an `Unreleased`
  heading is never what satisfies that check.
- **Those two shapes and `## [1.0.0 under semver]` are the whole vocabulary.**
  The suite holds a heading to that list rather than to being in brackets, so
  `## [TBD]`, `## [next]` and a version entry whose date was forgotten all
  fail it by line number. A label beyond the three is written down in the
  suite first, which is the step that keeps there being only three.
- **The dated entries are written newest first**, which is where the version
  check reads the newest entry from, and the suite holds the file to that
  order. An entry appended at the bottom, or two swapped anywhere down the
  file, is reported by the line it is on rather than by a version check
  failing somewhere else.
- **The documentation** is updated in the same change as the behaviour it
  describes, not afterwards. An option that is not on its page is an option
  nobody finds, and a name that is not in the tables on `docs/library.md`
  fails the suite outright.
- **`TODO.md`** holds the road map. Planned work is grouped into themed
  sections there, and the next few items are listed under `## Current`. Each
  section's opening paragraph says what finishing one of its items does to the
  counter - advances it by one - and what the entry should say the size of the
  change was. The suite reads those paragraphs and fails on one that weighs a
  section as a version step instead, because they are the standing instruction
  a run reads before it writes a version. Every themed section is held to
  carrying one, and so is every subsection under one: a paragraph that went
  missing, or was rewritten as a blockquote or indented under its heading,
  fails by its own title rather than leaving the weight check nothing to read
  and passing. A section cannot borrow the paragraph of a subsection it keeps.
- Keep a pull request to one thing. A fix and a refactor in one diff is two
  reviews wearing one hat.

## Reporting a Bug

Open an issue with the command that was run, what happened, what was
expected, and the Python version and platform. A maze that misbehaves is
worth including as a seed, since the seed reproduces it exactly:

```bash
python -m py_maze --seed 2024 -d hard
```

If it came from a save file, the file itself is better still: the format is
plain text and is specified in [docs/save-format.md](docs/save-format.md).
`python -m py_maze --load maze.txt --format json` prints the same maze as
one line, which pastes into an issue without an attachment.
