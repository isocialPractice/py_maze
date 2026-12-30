---
title: Development
summary: >-
  The repository as a map, what each module owns, where the version lives,
  how the tests are run and how this site is built.
toc: true
---

The project structure:

```
py_maze/
├── py_maze/                # The package itself
│   └── algorithms/         # The ways a maze can be carved, one to a module
├── docs/                   # This site, one Markdown page to a file
│   ├── _build/             # The scripts the site is generated and checked with
│   ├── _layouts/           # The one layout every page is drawn in
│   ├── assets/             # The stylesheet, the one script and the marks
│   └── save-format.md      # The save file, for a tool that writes one
├── .github/
│   ├── instructions/       # Editor instructions for this repository
│   └── workflows/
│       ├── tests.yml       # The suite, on every platform and version
│       └── workflow.yml    # This site, built and deployed to Pages
├── py_maze.bat             # Windows launcher, no install needed
├── py_maze.sh              # POSIX launcher, no install needed
├── test_py_maze.py         # Unit tests
├── pyproject.toml          # Packaging and project metadata
├── .gitignore              # Ignored build, cache and editor artifacts
├── CHANGELOG.md            # Version history
├── CONTRIBUTING.md         # The test command and the conventions
├── DESIGN_LANGUAGE.md      # The site's palette, type and spacing
├── KNOWN_BUGS.md           # Defects a review found, and their state
├── LICENSE                 # The MIT text the manifest declares
├── TODO.md                 # Planned work, and what has been done
└── README.md               # The front door, and the way to this site
```

## The Package Layout

Each module owns one job, and `__init__.py` re-exports every public name, so
`import py_maze` reaches all of them whichever module they live in:

```
py_maze/
├── __init__.py         # Re-exports the public names
├── __main__.py         # python -m py_maze
├── grid.py             # The grid, and the helpers that build and read it
├── algorithms/         # The ways a maze can be carved, one to a module
│   ├── __init__.py     # The registry --algorithm reads its names from
│   ├── backtracker.py  # Recursive backtracking, the default
│   ├── prim.py         # Randomized Prim's algorithm
│   └── division.py     # Recursive division
├── generation.py       # Carving a maze, braiding it, scattering its pickups
├── solving.py          # Breadth-first search over a grid
├── analysis.py         # Measuring a maze that already exists
├── rendering.py        # Drawing a maze, and measuring the terminal
├── saves.py            # Reading and writing save files
├── keys.py             # Single keypresses, and the terminal imports
├── game.py             # Playing a maze at the terminal
├── chase.py            # The antagonist chase mode sets on the player
├── quest.py            # The doors quest mode shuts, and what opens them
├── modes.py            # The registry --mode reads its names from
├── cli.py              # The options, the parser and main()
└── version.py          # The version number, on its own
```

One type is passed between them all: a maze is a **grid**, a list of rows of
booleans with `True` for a wall and `False` for a cell the player can stand
on, addressed as `grid[y][x]`. A maze carved by `generation` is the same
object `solving` walks, `rendering` draws and `saves` writes out, so nothing
is converted along the way. Every module and public name carries a docstring,
so `help(py_maze)` and `help(py_maze.solve_maze)` describe the surface.

`keys.py` is the only module that imports terminal machinery, so `msvcrt`,
`tty` and `termios` stay out of the way of anything that only wants to
generate or solve a maze.

`modes.py` is the same idea as `algorithms/` a level up: it maps the name
`--mode` takes to the function that builds that game, so a mode is an entry
there and a function beside it rather than a branch in `cli.py`. Every mode
is handed every mode setting and reads the ones that belong to it, which is
what lets a mode be added without touching the modes already listed.

`algorithms/` is the one subpackage, and every module in it is the same
shape: one carving function taking a width, a height and a random number
generator and returning a carved grid. `algorithms/__init__.py` maps the name
`--algorithm` takes to the function that carves it, so a fourth algorithm is
a module there and an entry in that map, with nothing in `generation.py` to
change. `pyproject.toml` lists the subpackage beside the package, which is
what installs it.

## The Version Number

The version is a [PEP 440](https://peps.python.org/pep-0440/) pre-release
counter, `1.0.0aN`, counting up to the first published release. py_maze is
published to no registry, so the number says where it is going rather than
where it has been.

The semantic-versioning scheme this one replaced reached `1.0.0` on
2025-12-25, so the entry for it is headed `## [1.0.0 under semver]` in
`CHANGELOG.md`, and the plain `## [1.0.0]` is left for the release the counter
is climbing to.

It lives in one place, `__version__` in `py_maze/version.py`, which
`py_maze/__init__.py` re-exports as `py_maze.__version__`. The manifest reads
it from there, so a version change only ever touches that one string:

```toml
# pyproject.toml
dynamic = ["version"]

[tool.setuptools.dynamic]
version = { attr = "py_maze.__version__" }
```

The same value backs the `--version` flag, and the test suite checks that the
newest dated entry in the changelog is that version. Work that earns no
version at all - documentation, repository chores - is recorded above those
entries under a dateless `## [Unreleased]` heading instead, which the suite
reads and never accepts as the version's own entry.

Those two headings and the `## [1.0.0 under semver]` above are the whole
vocabulary the suite accepts, so a label it does not know fails by line
number rather than passing as a third shape. The dated entries descend by
date, which is the order the version check reads the newest entry from and
the order the suite holds the file to.

A pre-release segment holds exactly one number, so there is no patch, minor or
major to move: the counter advances by one for any change that earns a version,
whatever the size of it, and the size is recorded in that run's changelog entry
instead. The `1.0.0` core stays where it is until the project releases.

## Line Endings

Every text file in the repository is stored and checked out with LF endings.
`.gitattributes` says so in one line, and it applies to the whole tree:

```
* text=auto eol=lf
```

LF is the choice because the package is published to PyPI and its sources
are read on every platform. On Windows, git checks the same bytes out that it
stores, and every editor and tool in this project's toolchain reads LF
without complaint.

The rule exists because the repository once held both. A release that
rewrote 22 files from LF to CRLF, while the files it did not open stayed LF,
reported 25,113 insertions against a real 2,746 - a diff that could not be
read without `--ignore-cr-at-eol`, and a release that could not be reviewed.

The renormalization itself is in `v1.0.0a6`, alongside that release's own
changes, because a run of this project's automation records one commit rather
than two. So `v1.0.0a5` and `v1.0.0a6` are the two tags whose diffs want
`--ignore-cr-at-eol`, and every tag after them reads straight.

If you find a file with CRLF endings, normalise it rather than working around
it:

```bash
# what git thinks, for one file
git check-attr text eol -- py_maze/rendering.py
```

## Running the Tests

The tests use only the standard library, so no test dependencies are
needed:

```bash
python -m unittest discover -v
```

The suite runs on any platform. Both the Windows and the POSIX keyboard
branches are exercised through fake terminals, so neither is skipped for
running on the other operating system.

That same command is what CI runs. `.github/workflows/tests.yml` runs it on
Windows, Linux and macOS across every supported Python version on each push
and pull request, so the cross-platform promise is checked rather than
asserted.

## This Documentation Site

Every page of this site is a Markdown file in `docs/`, so the same file reads
on GitHub and here. There is no generator to install: GitHub Pages' own
Markdown processing builds it, under the one layout in `docs/_layouts/` and
the stylesheet in `docs/assets/css/`.

`.github/workflows/workflow.yml` builds and deploys it on every push to
`main`. Editing a page is editing its Markdown file, and adding one means
adding the file and a line in `docs/_data/nav.yml`, which is the side menu.

The palette, the type scale and the spacing are recorded in
`DESIGN_LANGUAGE.md` in the repository root, with the contrast ratio measured
for each text and background pair. That file and `docs/assets/css/site.css`
are meant to agree: a value changed in one is changed in the other.

The marks the header draws sit beside them in `docs/assets/`: a wordmark and
an icon in each of the two inks, and the icon again as the tab's favicon. A
file added there and drawn by nothing, or drawn by the layout and missing
from there, fails the suite.

### What the Pages Gain From the Script

`docs/assets/js/site.js` is the one script the site runs, and nothing in it
is needed to read a page. It draws the menu groups and the drawer, the theme
toggle, the anchor beside each heading, the contents panel a long page
carries, the copy control on each code block, and the search. Every one of
those is built by the script rather than shipped in the page doing nothing,
so with the script left out there is no control to press and nothing to
explain. The build gives every heading an id of its own either way, so a
paragraph is linkable from a page that never ran a line of it.

A page asks for its own contents by setting `toc: true` in its front matter,
and the panel is built out of that page's own level 2 headings: beside the
text past 1200px and folded above it under that width. Which pages ask is
read against their length by the suite rather than decided by eye, so a page
that grows past 150 lines and does not ask fails a test.

The search field ships hidden and is revealed once the index has been read,
not before: until then there is nothing behind it to answer a query with, and
an index that cannot be read leaves the form hidden rather than taking a
query it has no answer for. A heading a reader is sent to is held clear of
the fixed header by the stylesheet, whichever route sent them - the anchor
beside the heading, an entry in the contents panel, a search result, or a
fragment pasted into a fresh tab.

### The Two Generated Files

Two things the site publishes are generated rather than written, and the
scripts that write them are in `docs/_build/`. Jekyll leaves a folder opening
with an underscore out of the build, and `docs/_config.yml` names it as well,
so nothing in there is published.

`search_index.py` writes `docs/search-index.json`, which is what the search
reads: one entry a page, carrying its title, its summary and its own level 2
and 3 headings, which is 9,730 bytes against the 194,160 the pages are as
Markdown. The Pages workflow runs it before Jekyll builds, so the index is
written at build time and cannot fall behind the pages it indexes;
`.gitignore` keeps it out of the repository for the same reason. It also holds
the one reading of what anchor a heading answers to, and the suite reads every
link on the site through that function rather than writing a second copy of it.

`maze_images.py` draws the two mazes on [the options page](options.md) that
are shown as pictures rather than as characters. Those two are the `box` and
`block` styles, whose characters are the point of the example and are what a
browser reads worst: the light cross is meant to join into a lattice and the
full block to read as one solid wall, and the line height the prose around
them uses seams both. The tool draws the shapes the characters stand for, in
the one colour that reads on both themes, so nothing is set in a font. Those
pictures are committed rather than built, so the repository and the site show
the same maze, and the suite redraws both from the commands the page shows and
holds the files to what comes out. Regenerating one is:

```bash
python -m py_maze -d easy --seed 2024 -q --style box \
    | python3 docs/_build/maze_images.py --out docs/assets/mazes/style-box.svg
```

The characters stay under each picture, folded, which is what a screen reader
reaches and what a reader copies.

### Holding the Anchors to the Build

A third script in that folder generates nothing. `check_anchors.py` reads the
built site against the anchors the pages are linked by, and the Pages
workflow runs it between the build and the upload, so a disagreement stops
the deploy instead of publishing it.

It is there because the suite cannot ask that question. Every link between
pages, and every result the search offers, is aimed at an anchor
`search_index.heading_anchor` computes out of the heading's own text, and the
suite reads those links through that same function - so both sides of the
check agree with each other whatever the function says. kramdown is the one
reader that can disagree with it, and the only place to ask kramdown is after
a build. Run by hand against a site built into `_site`:

```bash
python3 docs/_build/check_anchors.py --site _site
```

### What the Suite Reads Here

The suite reads these pages as well as the code. The worked example on
[the library page](library.md) is executed and its output compared character
for character, every command line the carving, braiding and scripting pages
show is run, the name tables are checked against `__all__`, and the project
tree above is resolved against the repository. Documentation that drifts from
the package fails the suite rather than a reader's terminal.

The shape of those files is read too. No two blank lines in a row stand in
`CHANGELOG.md`, `README.md`, `TODO.md`, `CONTRIBUTING.md`,
`DESIGN_LANGUAGE.md`, `KNOWN_BUGS.md` or any page here - the pair
markdownlint MD012 names, which renders as one. That is every Markdown
document in the repository root a person writes, and the root is read back to
hold it so - a document added there and to nothing else fails the suite rather
than being left unread. The ones a tool writes are left out, those being
`TODO-archive.md`, where finished `TODO.md` items roll, and the
`CHANGELOG-<year>.md` files older changelog entries roll into: each holds text
verbatim under a heading the roll writes, so its shape belongs to the roll
rather than to this repository. Neither is in the repository at all -
`.gitignore` names both - so each is written beside a working copy its roll
has run in, and a fresh clone carries neither. That `.gitignore` is read back
for both patterns, so a run that drops or negates either one fails a test
rather than leaving this paragraph and the three others that say the same
thing wrong.
That is what the
`> N earlier entries in CHANGELOG-<year>.md` lines above the entries in
`CHANGELOG.md` are: the changelog roll's own output, naming files of that
kind, with the entries they count held in this repository's history rather
than in a document it carries. What sits inside a fenced code block is left
out of the count the way MD012 leaves it out, so an example can be spaced the
way PEP 8 asks.
A fence is read inside a blockquote as well as outside one, closing at the
depth it opened at, and every document is held to closing every fence it
opens: one that never closes reads to the end of its document and takes the
count with it.

Width is read on both sides of the repository: every line of every module
under `py_maze/` stays under the 80 characters the package is written to,
and no line of `test_py_maze.py` runs past the 85 that file keeps to, a
wider number for a file whose test names are sentences. Both are things
only a reader had been catching: a collapsed line continuation arrives as
whitespace and leaves Python that still passes.

Those same files are read for their blank lines, to the rule PEP 8 states
rather than the one MD012 does. Two in a row is what stands between
top-level definitions and is correct there, so what is reported is a third:
a run of three or more in `test_py_maze.py` or in any module under
`py_maze/`. The documents above are read for the pair and the Python files
for the run, which is one check written to each file's own standard - and
the Python side was reading nothing until a run of three was taken out of
the suite by hand.

The suite's own comments are read for one claim in particular. A sentence of
a comment that names a string constant of the package, counts its characters
and credits a version for that count is held against that version's entry in
`CHANGELOG.md`. A comment dating a change that way is a claim about the
history the changelog keeps, and the only reader such a claim had was a
person reading the prose. The span is the sentence rather than the comment,
so a count in one sentence and a version in another are not paired, and the
comments are the only prose read: a correction in the changelog has to
restate the wrong pairing in order to say what it was, which makes that file
evidence of nothing.

What settles the claim is the entry that records the change, not every entry
that mentions it. A length gets restated for all sorts of reasons - new
wording written to fit inside the line, or an entry quoting the pair in order
to correct the version credited for it - so an entry mentioning a count is
usually not the entry that gave the constant that count. The earliest entry
stating the pair is the one held to, and a comment crediting a later entry is
reported even though that entry does say the words. The limit of reading it
that way is a constant that reaches the same length twice: the entry
recording the second return states a pair an earlier entry already stated, so
a correct comment crediting it would be reported wrong. A failure names every
entry stating the pair, which is what a reader needs to tell the two apart.

An entry's prose is read without its fenced blocks, on both sides of the
reader. A fenced heading opens no entry and a fenced bullet joins none, so
the worked entry `CONTRIBUTING.md` shows a contributor stays an example if
that shape is ever written here - rather than putting the example's prose in
the mouth of the entry the fence sits inside.

Both ends of that reading are held where a reader would go looking. Every
entry the file heads is read for prose, the dateless `## [Unreleased]`
heading included, so an entry with nothing recorded under it yet is reported
as no prose rather than as the keying order being wrong - two failures that
used to be one, and the one that spoke named the order. The order itself is
pinned where it is produced as well as where it is read: a statement is
keyed under the heading it was written below even where no blank line
separates the two, which is the one shape the file does not already carry.
