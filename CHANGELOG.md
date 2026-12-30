# Changelog

All notable changes to py_maze are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the version is a [PEP 440](https://peps.python.org/pep-0440/) pre-release
counter: `1.0.0aN`, counting up to the first published release. Every entry
from `## [3.0.4]` down is a
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) number, which is
what the project numbered itself with until 2026-10-09, and those numbers are
left as they were written.

**The old scheme reached `1.0.0` first**, on 2025-12-25, so that entry is
headed `## [1.0.0 under semver]` rather than `## [1.0.0]`. The counter is
climbing to a `1.0.0` of its own, and a reader and the pattern the suite
reads these headings with both have to be able to tell the two apart. The
entry below that heading is unchanged; only the heading says which scheme
its number belongs to.

Work that earns no version at all - documentation and repository chores - is
recorded under a dateless `## [Unreleased]` heading above the entries, which
is where Keep a Changelog puts it, and folds into the next version's entry
when one is written.

**The two lines below are the changelog roll's own, and name files this
repository does not carry.** Entries older than the window the roll keeps are
moved into a `CHANGELOG-<year>.md` beside this file, one per year, and a line
counting each is written here. `.gitignore` names those files, so each is
written beside a working copy the roll has run in rather than into the
repository: in a clone the entries they count are in this file's history
rather than in a document on disk.

> 44 earlier entries in `CHANGELOG-2026.md`, newest first.

> 1 earlier entry in `CHANGELOG-2025.md`, newest first.

## [Unreleased]

### Added

- **The site's pages carry their own navigation.** Every heading gains an
  anchor beside it, so a reader can hand somebody the paragraph they mean
  rather than the page it is on; a page over 200 lines gains a contents panel
  built from its own level 2 headings, standing in the 200px the 1280px shell
  leaves beside the 76ch measure past 1200px and folded above the text under
  that width; every code block gains a copy control; and the side menu gains a
  search over the pages. All four are built by `docs/assets/js/site.js` rather
  than shipped in the page doing nothing, so the site keeps the promise that
  script's first comment makes: with it left out there is no control to press
  and nothing to explain, and the build gives every heading an id either way,
  so a paragraph stays linkable from a page that never ran a line of it. Which
  pages ask for a contents panel is a `toc: true` in their front matter, read
  against their length by the suite rather than decided by eye
- **The search reads an index the site publishes, not a service.** The Pages
  workflow runs `docs/_build/search_index.py` before Jekyll builds, writing
  `docs/search-index.json`: one entry a page, carrying its title, its summary
  and its own level 2 and 3 headings. That is 9,730 bytes against the 194,160
  the pages are as Markdown, which is what makes it a file to fetch on the
  first key a reader presses rather than a page's worth of prose to download
  before the first query. It is generated rather than committed because a
  committed index is one that can fall behind the pages it indexes, and
  `.gitignore` keeps it out for the same reason. The script also holds the one
  reading of what anchor a heading answers to, and the suite reads every link
  on the site through that function rather than writing a second copy of it
- **A page of worked examples**, `docs/examples.md`, with three whole jobs on
  it rather than one option at a time: a maze piped through another tool, a
  maze drawn by a script and played by py_maze, and a maze read out of a
  document. Every one of them is run by the suite as it is written, the page's
  own scripts executed rather than read - the pipeline's reporting script, the
  script that draws a comb no carving algorithm would produce, and the
  hand-written document, each held to the output the page shows character for
  character
- **The two styles a browser reads worst are drawn rather than typed.** The
  `box` and `block` pictures on `docs/options.md` are there to be judged by
  eye, and the characters they are made of are the one thing a page cannot
  show: the light cross is meant to join into a lattice and the full block to
  read as one solid wall, and the line height the prose around them uses seams
  both. `docs/_build/maze_images.py` draws the shapes those characters stand
  for - a bar across a cell and a bar down it, or the whole cell filled - in
  the one tone of the palette that carries a graphic on both grounds, so
  nothing is set in a font and one file reads on both themes. Those two are
  committed rather than built, so the repository and the site show the same
  maze, and the suite redraws both from the commands the page shows and takes
  each drawing apart again to hold it against the maze py_maze printed. The
  characters stay folded under each picture, which is what a screen reader
  reaches and what a reader copies
- **Four checks that hold the pages to the package.** Every option
  `build_parser` defines is tabled on `docs/options.md`, with the short form
  the parser takes beside it; every status code `py_maze.cli` exports is
  tabled on `docs/scripting.md` in the words the module states beside the
  definition; every link between pages names a page the build writes and an
  anchor the page carries a heading for; and the site's address is read out of
  `docs/_config.yml` and held against the manifest's Documentation URL and the
  README's link to the site, which is the three places that address was
  written separately
- **The build is asked whether it wrote the anchors the pages link.**
  `docs/_build/check_anchors.py` reads every built page's heading ids against
  what `heading_anchor` makes of that page's own headings, and the Pages
  workflow runs it between the build and the upload, so a disagreement stops
  the deploy rather than publishing pages whose own links land at the top of
  themselves. It exists because the suite cannot ask that question: every
  link, every contents entry and every search result is aimed at an anchor
  that function computes, and the suite reads those links through the same
  function, so both sides of that check agree with each other whatever it
  says. kramdown is the one reader that can disagree, and the only place to
  ask kramdown is after a build

### Changed

- **The site's address is recorded in one place.** `docs/_config.yml`'s `url`
  and `baseurl` are the record, being the two lines the site is actually built
  from; the manifest and the README carry a copy and the suite holds both to
  that join. The suite had been a fourth copy - two tests asserted the address
  and the base path as literals - and derives them now
- The comment beside each `EXIT_` code in `py_maze/cli.py` is the sentence
  `docs/scripting.md` tables that code under, word for word. Two of the five
  were near-paraphrases of their row and `EXIT_OK` had no comment at all
- `TestRepositoryTextShape` reads the scripts under `docs/_build/` for their
  width and their blank lines, to the same numbers the package is held to.
  They are Python the repository carries, and the walk over `py_maze/` says
  nothing about them
- **A page gets its own contents past 150 lines rather than 200**, which puts
  one more page behind a panel: `docs/examples.md`, 190 lines of three whole
  jobs a reader picks between rather than reads down. The number was chosen
  for a gap that the same turn closed - the pages over 200 carried four
  sections apiece and the longest page under it was 130 lines with no heading
  in it at all, which stopped describing `docs/saving.md` the moment the
  examples page was added. At 150 the gap is back, 130 under the line against
  190 over it, and the comment stating it is read back by the suite: the count
  of pages over the line, the fewest sections any of them carries, and the
  page named as the longest under it, at the length and with the headings it
  is said to have

### Fixed

- **Two links on the published site answered 404.** `docs/_config.yml` says
  links between pages are written as `.md` so they resolve on GitHub as well
  as on the site, and that `jekyll-relative-links` rewrites them to `.html`
  when the site is built. That plugin reads the text in brackets with a
  pattern matching no newline, so the two links whose text wrapped onto a
  second line were published with the `.md` they were written with:
  `/py_maze/analysis.md` from the cheat sheet and `/py_maze/save-format.md`
  from the scripting page, both 404 at the deployed site while all 41 other
  `.md` links were rewritten. Both texts are on one line now, and
  `TestEveryLinkOnTheSiteLands.test_every_link_between_pages_is_one_the_build_rewrites`
  reads every page for the shape, which the walk beside it could not: that one
  resolves a `.md` target against the source file, which exists, so the link
  it reported as landing was the link the build left pointing nowhere
- **The refused-row message names a remedy that works.** `save_lines` ended
  its refusal "Only the JSON document carries a maze with such a row", and a
  picture carries it too: the row draws as whitespace under the pair that
  drew it and not under every pair, so the maze whose row is all open cells
  goes out whole under `--open-char .` and `--load` reads it back identical.
  Read off a document whose grid is
  `[[T,T,T,T,T],[F,F,F,F,F],[T,T,T,T,T]]`, which `1.0.0a31` sent to
  `--format json` while `--open-char .` wrote and reloaded it. The message
  names the pair and the document now, and `docs/options.md`,
  `docs/scripting.md`, the `write_save` docstring and the door test that
  said the same thing of its own maze no longer say a refused maze has no
  picture form. The refusal itself is unchanged - measured over every grid
  up to four by three against five pairs, it refuses exactly the pictures
  `parse_save` would not read back
- **A heading a reader is sent to is no longer hidden behind the header.**
  `.header` is fixed at the top of the window, so a browser that scrolls a
  heading to the top of the viewport puts it under the bar: measured on the
  deployed site at 1280px, the `h2` is 40px tall against a bar whose bottom
  edge is at 59px, so the heading went under it whole and 19px of the
  paragraph with it, and `document.elementFromPoint` at the heading's own
  corner answered the header. It was every route to an anchor - the `#`
  beside a heading, a contents entry, a search result and a fragment pasted
  into a fresh tab - at 1280px, 1100px and 390px alike. The targets now carry
  `scroll-margin-top: calc(var(--header-height) + var(--space-3))`, written
  off the header's own token so the two cannot drift, and the suite holds the
  offset of every heading level the script anchors to the height of the bar
  and the rule along its bottom edge
- **The search field was offered before the index was known to be
  readable.** It was revealed as soon as the script had the form, which is
  before anything is fetched - the index was read on the first focus - so an
  index that 404s left a visible field that took `quest` and answered "The
  search index could not be read.". The script's own comment one line above
  said the field "is revealed last, once there is something behind it to
  answer with", and it does that now: the index is read when the page loads
  and the reveal waits on it, so a form that cannot be answered stays hidden
  and the messages that had nowhere to be read are gone with it. The live
  index serves 200 and the search itself was never at fault
- **The drawer stayed open over a search result on the page being read.**
  The search form ships inside the drawer, so every result is a link in
  there, and the handler that closes the drawer behind a link matched
  `.menu-link` alone. A result pointing at another page reloaded and took the
  drawer with it, which is why this was invisible most of the time; a result
  pointing at the page already open is a same-document fragment, nothing
  reloads, and the drawer and its veil stayed over the section the reader had
  just been sent to - reachable from the published index, `quest` answering
  `options.html#quest-mode` for a reader already on the options page. Narrow
  screens only, the drawer existing below 900px. The handler closes behind a
  result as well now, and the suite reads the selector against the class the
  script gives a result rather than for its text, a selector naming a class
  nothing wears being exactly what a reading of the file would pass
- **`heading_anchor` dropped the letters kramdown keeps.** It kept
  `[^a-z0-9_\-\s]`, so every letter outside ASCII was dropped, while
  kramdown's GFM parser keeps any Unicode letter: a heading `Café au lait`
  anchors as `café-au-lait` on the built page and was read here as
  `caf-au-lait`. No page carries such a heading, so nothing was broken - but
  the suite could not have reported it either, `TestEveryLinkOnTheSiteLands`
  being built from this same function, so both sides of that check agreed
  with each other and disagreed with the build. The pattern keeps what
  kramdown keeps now, folding only a space or a tab into a hyphen and
  dropping every other whitespace character as kramdown does, and the
  docstring names the characters instead of claiming to be "GitHub's own
  reading of a heading": Python's word class and Ruby's part company on a
  bare combining mark, which is the one divergence left and is written down

## [1.0.0a31] - 2026-12-26

The `# py_maze save` header is the claim that the format decides a file's
characters, and `1.0.0a30` made that claim good for every pair a run can
name while leaving it false for the one pair a run cannot. A maze with a row
of nothing but open cells draws that row as a line of spaces, which the
reader skips as blank, so the picture went out under the header and came
back a row short - both runs exiting `0`, and nothing at either end saying a
row had gone. The row is refused now, whichever pair drew it, and it is
refused off the drawn lines rather than out of a reading: the format's own
pair is still never read back, and a save still pays for no reading it was
not already paying for. No maze py_maze carves has such a row, its left and
right columns being wall, so the mazes this reaches are the ones a loaded
document or a caller of the library built - and `--format json` carries
them, a row being a grid entry there whether or not a picture could draw it.

The paragraph saying which code page the legacy stdio writer reads has now
been corrected three times, and this is the first correction a machine
found rather than a reader. `windows-latest` read `cp437` on Python 3.13
where the paragraph promised `cp1252`, at `f45d91b`, on the same console
and the same ANSI code page that gave `cp1252` on 3.10, 3.11 and 3.12. The
fix for [CPython gh-86427](https://github.com/python/cpython/issues/86427)
has the writer name the console's output code page rather than the process's
ANSI one, so which of the two a run reads belongs to the interpreter and not
to this project. The paragraph names both, and the behaviour test that was
asserting one of them asserts the pair.

### Changed

- **A save refused for the maze no longer names two options a default run
  never passed.** The command line reported every `ValueError` out of
  `write_save` as `--wall-char and --open-char`, and the refusal above
  reaches a run drawing in the format's own pair, which normally names
  neither. A run drawing with any other pair still reads it against the two
  options; one drawing in the format's own reads it against `--save`, the
  option it did pass
- **The options page, the save-format page and the scripting page say the
  row is refused.** The save-format page said a line of nothing but open
  cells "cannot be written" while py_maze wrote one, which is the sentence
  that was nearly right; it now says what happens instead, and the other two
  carry the row beside the pairs that are refused for the characters

### Fixed

- **The save header no longer stands over a picture that reads back as a
  different maze.** `blank_drawn_row` reads the lines `maze_lines` has just
  drawn for one the reader would skip as blank - the same `str.strip()` on
  the same strings, with no reading paid for - and `save_lines` raises
  `ValueError` naming the row before a header or a seed line is put above
  it. The command line exits `EXIT_USAGE` with nothing on disk. Verified
  against `f45d91b`, where a document whose grid is
  `[[T,T,T,T,T],[F,F,F,F,F],[T,T,T,T,T]]` saved as a picture and loaded
  back drew two rows and exited `0` twice
- **The scripting page shows a picture its own command draws.** The command
  under `Writing a Maze for Something Else to Read` named no size and no
  seed, so it drew the `normal` preset - nineteen characters across and
  twenty-three down - under a seven-by-three picture that no size the
  options take can produce. It names `-w 3 -H 2 --seed 2024` and shows what
  that draws, writes to a file of its own rather than to the loading
  section's input two headings up, and is run by the suite, which compares
  the file it writes with the block the page shows
- **The legacy-writer reading asserts the pair the paragraph is about.** It
  asserted `cp<GetACP()>` alone, which fails on an interpreter carrying the
  gh-86427 fix - the `Python 3.13 on windows-latest` job at `f45d91b`,
  whose failure is what raised this - and would also have failed where
  `GetACP()` is `65001`, a page CPython spells `utf-8` and not `cp65001`.
  It reads the answer against both code pages now and skips that one ANSI
  page, whose spelling is the control's answer and so tells nothing apart
- **The save handler answers for the one `ValueError` it names.** It caught
  every `ValueError` `write_save` raises, which includes a format no form
  answers to and whatever `json.dumps` raises over a document, and reported
  all of them against the two character options. The format is settled
  before the call and a document's error goes up as it is, the way a
  `TypeError` out of the same call already did

## [1.0.0a30] - 2026-12-24

`--wall-char` and `--open-char` named the characters a picture was read with
and nothing about the one py_maze wrote, so a maze drawn for another tool
could be played here and never handed back in the characters it arrived in.
They name both ends now. What that costs is the header: `# py_maze save`
says the format decides a file's characters, so it can only ever stand over
a file drawn with the format's own pair, and a picture drawn with any other
is written without one. That is said in those words on the options page, the
scripting page, the save-format page and the saving page rather than left for
a reader to find out from a refused `--load`.

The pairs that cannot work are refused rather than written. Which pairs those
are depends on the maze as much as on the characters - a whitespace wall
loses a row of nothing but wall and keeps every maze that has no such row -
so the picture is read back before it is written, with the characters
`--load` would be given, and a run whose maze does not survive the trip exits
`2` with nothing on disk. The format's own pair is never read back: a save
file is readable by construction, and the cost of asking falls on the run
that wanted something unusual.

The paragraph saying which code page the legacy stdio writer reads has been
corrected twice for naming the wrong half of the fallback, and the suite
pinned the sentence's wording rather than its truth, so a third misreading
would have passed exactly as the first two did. The behaviour is pinned now,
on the `windows-latest` runner the matrix already has.

### Added

- **`--wall-char` and `--open-char` draw the picture `--save` writes.**
  `save_lines` and `write_save` take the pair, defaulting to the format's
  own, and a run that names one writes its maze in it: out in one run and
  back in the next under the same two options, which is the round trip the
  options never closed. Only the lattice moves - a collectible is still
  drawn with the character the reader looks for, and a document written with
  `--format json` is the same document whatever the pair, carrying the grid
  as JSON rather than as characters
- **A pair this maze could not be read back from is refused.**
  `picture_unreadable` reads the picture back through `parse_save` with the
  characters `--load` would be given and compares the maze that comes back
  with the one that went in, so a wall or a cell drawn with `$` and a
  whitespace wall over a row of nothing but wall are both an option error
  before anything is opened. The command line reports it against the two
  options and exits `EXIT_USAGE`; `save_lines` raises `ValueError` for a
  caller writing one itself
- **What the legacy stdio writer's code page actually is, measured rather
  than quoted.** `TestTheLegacyWriterReadsTheAnsiCodePage` puts the
  console's output code page somewhere `GetACP()` is not, runs a child over
  that console with `PYTHONLEGACYWINDOWSSTDIO=1` and reads
  `sys.stdout.encoding` back out of a file - `cp<GetACP()>` where the
  Drawing Styles paragraph is right and `cp<the console's>` where it is
  wrong. A second child over the same console without the variable is the
  control that keeps a reading which refused everything from passing: it
  names `utf-8`, CPython writing to a console through `WriteConsoleW`. It
  skips off Windows and where no console is attached, so the other eleven
  matrix combinations are untouched

### Changed

- **The save header is written where it can be true and left off where it
  cannot.** A picture drawn with any pair but `*` and the space carries no
  `# py_maze save` line, that line being what tells a reader the format
  fixes the characters: written over a picture drawn with something else it
  names a file `parse_save` reads with the wrong characters and turns down.
  The seed comment goes the same way where the pair could have drawn the
  line itself - a picture drawn with `#` has no comment lines in it - and is
  written and read back as usual under any other pair
- **The documentation says what a named pair costs rather than that a maze
  is always written in `ascii`.** A `What a named pair costs` section on the
  options page carries the header, the seed line, the two refused pairs and
  why the second of them is about the maze; a `Writing a Maze for Something
  Else to Read` section on the scripting page is the worked example beside
  the loading one; and the save-format and saving pages send a reader to the
  first of those rather than repeating it. The cheat sheet's two rows say
  what the pair is for instead of `headerless files only`

### Fixed

- **The wrapped-statement reading reports no readable credited version rather
  than raising on it.** `claim_out_of_reach` answers "in reach" on two paths
  that leave nothing of the claim readable - a checkout holding every rolled
  file, and a credited version standing inside the window - so `ANCHOR`
  crediting an entry nothing has written yet ended
  `test_a_wrapped_statement_is_read_as_one` in `IndexError: list index out of
  range` on the first readable version it took. `1.0.0a29` gave
  `test_the_entry_the_anchored_claim_credits_states_it` the check that there
  is one and left its sibling without it; both carry it now, and the sibling
  fails on the line that found none

## [1.0.0a29] - 2026-12-21

The one claim this file's comments make about how long a constant is was
credited to an entry the roll had already moved out of `CHANGELOG.md`, so
the three readings held to it skipped in every clone: `1340 tests, OK
(skipped=3)` in a `git clone` of the `1.0.0a28` release, with the pairing
those readings exist to hold checked nowhere CI runs and staying that way
with every release after it. The skips were honest and the `1.0.0a28` entry
says so; what nothing said is that the check had stopped happening. The
claim is credited to the entry recording it and to an entry the changelog
still holds, so the three run against whichever of the two a checkout can
read: `1355 tests, OK` in a clone of this tree, no reading skipped. Where
the roll leaves none of a claim's entries in the file, the suite now fails
rather than falling quiet.

The reader that answered for those skips could not tell an entry the roll
had moved from one nobody ever wrote, so the same comment failed in a
working copy holding its rolled files and skipped in a clone. It reads the
bottom of the changelog's own window now: below it the roll could have
taken the entry, and at it or above it an entry that cannot be read was
never written.

The comment over the named-page sweep made a claim about sections that the
pages do not bear out, for the fourth release running. The claim is
measured rather than restated this time.

### Added

- **The suite is held to crediting an entry the changelog still carries.**
  `test_the_anchored_claim_credits_an_entry_still_in_the_file` fails on the
  first run after the roll moves every entry the anchored claim credits out
  of the file, and says which entries the file still holds and what to do
  about it. The roll takes the oldest entries into a `CHANGELOG-<year>.md`
  that `.gitignore` keeps out of the repository, so an anchor below that
  window is readable in the working copy the roll ran in and in no clone -
  and a reading that skips for a true reason is indistinguishable, in a
  passing run, from one that is checking something. This run earned the
  test twice over: it was written against `1.0.0a7`, and the archive at the
  end of the same run rolled `1.0.0a7` out and the test failed
- **`version_order` and `predates_the_changelog`, the one version
  comparison this suite makes.** A number carrying no pre-release counter
  sorts below every number that carries one, because this project numbered
  itself with semver until 2026-10-09 and reached `3.0.4` there, while the
  counter started at `1.0.0a1` the month after: a core comparison alone
  would put the whole of the older history above the newer. `settling_entry`
  still reads the changelog's own order rather than these, and its comment
  says why
- **`oldest_changelog_entry`, the bottom of the window the roll keeps.** It
  reads the last entry of `CHANGELOG.md` that carries a version, passing
  over the dateless `## [Unreleased]` heading, which stands above the dated
  entries rather than below them
- **`TestAClaimTheRollHasOvertaken`, which reads the two checkouts against
  each other.** A version below the window with a rolled file absent is a
  skip naming that file; the same version with every rolled file on disk is
  not; a version above the window is reported wherever it is read. None of
  the three had a test, and the reader was only ever exercised through the
  claim this file happens to carry
- **What the named-page sweep's word test turns away is measured.**
  `test_the_word_turns_away_the_sections_the_comment_names` names the
  sections that carry a backticked `#` and say nothing about a quest, and
  asserts their pages are in the derived set anyway. The comment over the
  sweep has been corrected in three releases running and was wrong again
  each time, because nothing read it

### Changed

- **The claim the version readings are anchored on is the plain controls
  line's.** `CONTROLS_LINE` is 60 characters, which `1.0.0a7` records and
  this entry restates, and the comment credits both - so the readings run
  against whichever of the two the checkout they are run in can read. One
  version would not have been enough for long: the quest line's claim is
  credited to `1.0.0a6`, which the `1.0.0a28` archive rolled out, and this
  run's own archive took `1.0.0a7` with it before the suite was run again.
  A claim credited to a single entry is readable for as long as the roll's
  window holds that entry and no longer, and the entry recording a change
  only ever gets older. The comment carrying the claim sits over the test
  that asserts both controls lines fit the console they were cut to
- **The sweep's section reading is a method of its own.**
  `marker_sections` answers one `(page, heading, quest)` per section
  carrying the backticked marker, and `pages_naming_the_door` is the set of
  pages with a `quest` among theirs. Splitting them is what lets the
  comment's claim about sections be read by a test rather than restated

### Fixed

- **A comment crediting a version that never existed is reported in a clone
  as well as in a working copy.** `claim_out_of_reach` answered on absence
  alone, so with any rolled file missing it read `1.0.0a99` as an entry the
  roll had overtaken. It compares the credited version with the oldest
  entry `CHANGELOG.md` carries now, and answers only for versions below it.
  The two checkouts agree, which is the one thing a reading about the roll
  has to do
- **The comment over `pages_naming_the_door` describes the gate it has.**
  It said "every section the backticked marker stands in names a quest as
  well, so dropping the word test returns the same pages": the conclusion
  holds and was measured again, the premise does not. The word test turns
  away the Comment Lines section of `docs/save-format.md` and the Save file
  section of `docs/CHEATSHEET.md`, both of which write the save format's
  comment character backticked, and both pages reach the set through
  another section of their own - which is why a false premise reached a
  true conclusion and nothing reported it. The sentence after it called the
  word test a guard against "a page added later that writes a backticked
  `#` in a section about neither", and sections of exactly that shape are
  under `docs/` today, so the guard was described as waiting for something
  that had already arrived. It names those two sections instead, and
  `test_the_word_turns_away_the_sections_the_comment_names` holds it to them

## [1.0.0a28] - 2026-12-19

The sweep that holds the named-page list to account read its pages as
prose, so a fenced `## ` heading could split the section it was looking in
and fenced content could fill one. The first of those hides the omission
the sweep exists to report: a page drawing a quest door in prose, with a
fenced example in the same section, is split so that the marker lands in
one piece and the words in the other, the page is absent from the derived
set, the set equality still holds, and the suite passes. Nothing under
`docs/` fences a `## ` line or a backticked `#` today, which is why this
was queued from a reading rather than from a failure.

The second half of the release was not queued at all. Archiving this run's
items rolled the `1.0.0a6` entry out of this file, and three readings
anchored on that entry read this file alone - so a roll the tool makes on
its own turned a green suite red, and would have done so in a clone where
the rolled file is not even on disk. The changelog is read across its
rolled files now, and a claim whose entry has gone somewhere a checkout
does not hold is skipped with that file named rather than failed.

### Added

- **How the sweep reads a page is pinned on pages a test writes.**
  `test_a_fenced_example_neither_splits_a_section_nor_fills_one` writes a
  page whose quest prose carries a fenced heading, and a page whose only
  backticked `#` and only `quest` stand inside a fence, and asserts the
  first is found and the second is not. Read as prose the sweep answers
  that backwards on both: it misses the page that draws a door and finds
  the page that only shows a reader how one is written. This repository's
  own pages show neither half, the way `CHANGELOG.md` carries no fence and
  leaves `changelog_entries`'s fenced reading visible only in the
  changelog written for it
- **`pages_naming_the_door` takes the checkout and the pages to read**,
  defaulting to this repository, which is what lets the reading be pinned
  without writing a fence into a published page. `changelog_entries(path)`
  already took its path for that reason
- **The changelog is readable across the files its roll has moved entries
  into.** `changelog_history` reads `CHANGELOG.md` and every
  `CHANGELOG-<year>.md` named in it that is on disk, in the order the
  entries were written, so an entry older than the roll's window is still
  an entry. `rolled_changelogs` names them, off the `> N earlier entries
  in ...` lines the roll writes, and answers in two lists: the files that
  are there and the ones that are not. In a clone that second list is all
  of them, since `.gitignore` keeps them out of the repository, and a
  reading can then say an entry was out of reach rather than report it
  missing

### Changed

- **The sweep reads the fences rather than searching through them.** It
  builds a page's sections from the lines `fenced_lines` reports as
  outside a fence, so a fenced `## ` opens no section and fenced content
  supplies neither the marker nor the word. Every other document reader in
  the suite already went that way, and the comment over
  `changelog_statements` records that reading the fences on one side only
  was worse than reading them on neither
- **The word half of the gate reads for `quest` alone.** `box` was in it
  as well, and no section needs the word: reading for `quest` by itself
  returns the pages `quest` or `box` returned

### Fixed

- **The comment over the sweep no longer credits the word half of its gate
  with narrowing it does not do.** It said the word test "keeps this from
  answering the whole site" and that "a section about a box or a quest is
  the narrowest reading that finds all three pages above". The backticked
  marker is what narrows the sweep: alone it returns the same pages the
  gate returned, so dropping the word test entirely changes nothing the
  sweep answers today, and the test is a guard against a page added later
  that writes a backticked `#` in a section about neither. The opening
  line was wrong in a second way - it said the section must be about "a
  quest or a style", and no reading tests for `style`, so an editor
  grepping the gate for that word found nothing. It names the word the
  code reads instead, and says that the fences are read, which is the
  sentence a reader meets first
- **The drawing styles charter accounts for the test that opens no page.**
  It opens "every page of the site is opened here, for four readings", and
  the reading added above opens two pages a test wrote and none of the
  site's. The four readings are still the four, and the charter now says
  which test stands outside them and why
- **A reading anchored on an entry the roll has moved reaches it again,
  and says so where it cannot.** This run's archive rolled the `1.0.0a6`
  entry into `CHANGELOG-2026.md`, and the three readings anchored on it
  read `CHANGELOG.md` alone: one raised `KeyError`, one found the pair
  stated by no entry, and the third named `1.0.0a12` as the entry that
  records a change `1.0.0a6` records - which is the one failure mode
  `settling_entry` exists to prevent, an entry that only restates a
  pairing answering for it. All three read the history now, and skip with
  the file named where the roll has put the entry somewhere this checkout
  does not hold. `claim_out_of_reach` is the one reader of that, and it
  answers only where no version a claim credits can be read and the
  changelog names a rolled file that is absent, so a checkout holding its
  rolled files still fails a comment crediting a version that never
  existed. A clone has no rolled file to tell that comment apart from one
  the roll has overtaken, and skips it with the rest

## [1.0.0a27] - 2026-12-17

The list of pages read for the quest door's pair of glyphs is held against
the pages that name the door, so a page the list leaves out fails rather
than passes. Three releases running, a page drawing a quest door in prose
was left off that list and a code review reading the pages found it; the
suite reported none of the three, because an omission from a list of names
is the one fault a list of names cannot report.

### Added

- **Every page naming the quest door is read or accounted for.**
  `test_every_page_naming_the_door_is_read_or_accounted_for` derives the
  pages whose prose carries a backticked `#` in a section that is also
  about a box or a quest - every Markdown page under `docs/` plus
  `README.md`, with whatever stands above a page's first heading counted as
  a section of its own - and holds that set against the three pages read
  for the pair above it, the options page whose reading those three borrow,
  and the four pages that carry the marker for a reason of their own. A
  page added later that draws a quest in prose falls into none of the
  three sets and fails, and so does a page that stops naming the door while
  its name stays in a set. The narrowing is what makes it readable: `#` is
  a heading, a wall and a comment character, so the marker is read for
  backticked, and a backticked `#` alone still finds a save page's comment
  line
- **The exceptions are a named list, and the comment above them says so.**
  A sweep narrow enough to tell a marker table from a sentence would have
  to read the table, which is a longer reader than the four names it would
  save, so `docs/saving.md` and `docs/save-format.md`, which carry the save
  format's comment character, and `docs/CHEATSHEET.md` and
  `docs/library.md`, which give the door a column of a table or a word
  beneath one, are named rather than derived. A page added to that list is
  at least an assertion somebody has to look at

### Fixed

- **The comment over the three named-page readings no longer reports an
  uncaught omission as the price of a short list.** It closed "A page added
  later is caught by neither, which is the cost of naming them and the
  reason the list is short enough to read", which was the state of things
  when it was written and is not the state of things now. It says what the
  naming cost instead - a page in each of three releases, every one of them
  found by a reader rather than by the suite - and sends an editor to the
  reading the list is held by
- **The drawing styles charter counts no pages.** It opened "five pages are
  read here, for three readings", and the reading added above opens
  whatever `docs/` holds rather than five files named in the class, so
  there is no figure left to keep in step. Four readings is what the class
  is, and the fourth is listed beside the three

## [1.0.0a26] - 2026-12-15

The third place a quest door is named in prose is the README, which
1.0.0a25's survey counted two of and left out, and the comment over the
pages that are read for it stops counting three where five are opened. The
README names the dark shade beside the `#` now, in the shortest form the one
document under a size check can carry, and the suite reads it for the pair
through the helper the two docs pages already go through.

### Added

- **The README's How to Play section is read for both door glyphs.**
  `quest_door_is_named_both_ways` took a page's path and name and asserted
  `options.html#drawing-styles` on every call, which is the anchor a docs
  page links rather than anything the README carries: its quest paragraph
  ends at [game modes](docs/modes.md), and it draws a quest under
  `## [How to Play](docs/playing.md)` rather than in a `## Quest Mode`
  section of its own. The pointer and the heading are arguments now, both
  defaulting to what the two docs pages pass, so the third reading is
  `test_the_readme_names_the_quest_door_both_ways` and three lines rather
  than a second helper. Stripped of the clause below, it fails on the dark
  shade in the section it pulls

### Changed

- **The README names the quest door both ways.** The page said a door
  (`#`) stays closed until you are carrying what opens it, with no caveat
  and nothing joining it to the **Drawing Styles** bullet 123 lines above,
  so a reader who met quest mode there and played
  `python -m py_maze --mode quest --style block` looked for a `#` that run
  draws `▓` - the failure 1.0.0a25 fixed on `docs/modes.md` and
  `docs/playing.md`, in a version whose own entry reports reaching "the two
  places that name a quest door in prose of their own" where there were
  three. It is a parenthetical rather than the clause those pages carry,
  because the README is the one document under a size check and the
  paragraph already ends at [game modes](docs/modes.md), which carries the
  reason in full

### Fixed

- **The drawing styles charter names the five pages the class reads.** The
  comment over `TestDrawingStylesDocumented` said `--style` "is tabled on
  two pages and named on a third, and the names have to be the registry's
  in all of them", which stopped being what the class does at 1.0.0a24,
  when the first reading of `BLOCK_STYLE.door` joined a class about names.
  Six of its tests read nothing about a style's name: three read the
  Drawing Styles paragraph for the silent fallback, the legacy writer's
  code page and the block door, and three read the quest door - the two
  1.0.0a25 added and the README's above - none of which an editor would
  have found from that sentence. It gives the three readings the class
  holds now, and names the pages each one opens

## [1.0.0a25] - 2026-12-13

The clause saying which style draws a quest door reaches the two pages
1.0.0a24's sweep left, and two comments in `py_maze/rendering.py` stop
describing the eight-field style a style has not been since that version.
Both are prose, and prose is what went stale, so the two pages are read for
the pair of glyphs now rather than left to the next sweep.

### Added

- **The two pages that draw a quest in their own prose are read for both
  door glyphs.** `test_the_section_says_which_marker_a_style_re_picks`
  reads the options page alone, which is how the modes page and the
  playing page went a version without the clause. `quest_section` pulls a
  page's `## Quest Mode` section the way `section` pulls the options
  page's Drawing Styles, and `quest_door_is_named_both_ways` reads it for
  `DOOR_MARKER`, `BLOCK_STYLE.door` and the
  `options.html#drawing-styles` the clause points at. The pages are named
  rather than swept for: a backticked `#` is the save format's comment
  character as well, so `docs/saving.md` and `docs/save-format.md` carry
  it without drawing a quest, and the two pages that do name the door
  carry the pair in forms of their own - `docs/CHEATSHEET.md` names the
  dark shade in words under its marker table, and `docs/library.md` gives
  the door a column of that table per style. A page written later is
  caught by neither reading, which is the cost of naming them

### Changed

- **Two more pages say which marker a style re-picks.** 1.0.0a24's sweep
  reached the options page, the cheat sheet and the **What Each Mode
  Draws** section of the modes page, and left the two places that name a
  quest door in prose of their own. The Quest Mode section of
  `docs/playing.md` said a door is drawn `#` and reads heavier than the
  `*` wall beside it, on a page carrying the word "style" nowhere at all;
  the Quest Mode section of `docs/modes.md` said a door is drawn `#` with
  no caveat, 45 lines below the caveat its own earlier section now
  carries. A reader meeting quest mode at either place and playing
  `--mode quest --style block` looked for a `#` that run draws as the
  dark shade. Both sections now say those are the default style's glyphs,
  that `--style block` draws the door with the dark shade instead, and
  point at `options.html#drawing-styles` for the reason, the way the
  quest paragraph of the options page already did

### Fixed

- **Two comments in `py_maze/rendering.py` stop describing an eight-field
  style.** The comment above the `can_display` call in `drawable_style`
  read "one question for the eight of them" where `''.join(style)` has
  been twelve characters since 1.0.0a24, and that sentence is the only
  prose saying what the single call covers - so an editor adding a
  thirteenth field read that the join reaches eight of them. It is worded
  off the fields instead and states no count, which is one figure fewer
  for the next field to leave stale; the counts worth pinning are pinned
  in `TestEveryFieldOfAStyleDraws`, which holds four literals for them.
  The paragraph 1.0.0a24 added above `DOOR_MARKER` opened "All four of
  the markers above" from inside the comment block that introduces three
  of the four, so a reader sent up the file found `CHASER_MARKER` alone;
  it names the chaser above it and the door, the box and the guide the
  block introduces

## [1.0.0a24] - 2026-12-10

A style now carries every character a picture is made of, a mode's own four
included, and the one glyph a new wall broke is re-picked for it: a
`--style block --mode quest` run drew its shut doors with a `#`, which
reads lighter than the full block it is set against and so said the
opposite of what a shut door means. The JSON document says which style the
run drew in, the library page tables the styles at last, and the pictures
the options page shows for each one are run as written. The three entries
under **Fixed** are the comment work that had been waiting under
`## [Unreleased]`, which this version drains, and they describe the comment
on `FALLBACK_MARKER_NAMES` as that work left it rather than as this version
leaves it: the style work above took `MODE_MARKERS` out, so the comment is
back to four literals rather than the five the first of those entries gives
it, and the sentence above `len(named)` holds for any of the eleven glyphs
`MARKERS` already carries rather than splitting them four from seven. The
first entry under **Changed** is where that is recorded.

### Added

- **A style carries a mode's own markers, and `--style block` draws a
  door of its own.** The chaser, the door, the box and the guide were
  module constants no style reached, so a `--mode quest --style block`
  run drew every shut door with `#` - a glyph picked to out-weigh the
  `*` wall, which nothing does beside a full block, so the door arrived
  lighter than the wall it is set against and a cell that reads lighter
  than a wall reads as more passable than one. `MazeStyle` holds twelve
  fields instead of eight, `ASCII_STYLE` names those four module
  constants so the arguments their glyphs won are made once rather than
  per style, and `BLOCK_STYLE` re-picks the door alone as the dark
  shade: a filled cell where a corridor is empty, so it reads as a piece
  of the wall rather than as a gap in one, and still reads apart from the
  wall so a player can see which cell the door is. It sits in the same
  code pages as that wall - cp437 and cp850 carry both, cp1252 neither -
  so `drawable_style` still carries or refuses the whole style together.
  `box` re-picks nothing: its light cross is lighter than the asterisk,
  so `#` out-weighs that wall as well. `quest_overlay` takes a `style`
  the way the other two overlay builders do, and a game draws its chaser
  from `style.chaser`. The `--quest-stages` help text says its two glyphs
  are the default style's, a parser being built before any style is
  settled, and the quest paragraph of `docs/options.md` says the same of
  the three it names
- **The JSON document says which style the run drew in.** A `style` key
  holding the name `--style` answers to - `null` for a style a library
  caller built itself, which has none to give - and one key for every
  field of `MazeStyle`, holding the single character that field draws.
  The field names are read off the object with `_asdict`, so a style that
  grows a field carries it here the same run. It is the one key a
  document always writes: a maze is drawn in some style or other whatever
  a run was asked for, so there is no absent-key question for it to
  answer as there is for `stats` and `quest`. What it records is what was
  drawn rather than what was asked for, the fallback to `ascii` having
  already happened by the time a document is written. `save_json` and
  `write_save` take the style, `style_document` lays it out, and a text
  save is unchanged - a picture is written with the characters the format
  fixes whatever the run drew in
- **`style_name` names a style already in hand.** The other direction
  from `named_style`: the key of `STYLES` a style answers to, and `None`
  for one built outside the registry. The document's `name` is read
  through it, so a fallen-back run names the style it drew rather than
  the one it was given
- **`docs/library.md` tables the drawing styles.** A **Drawing styles**
  block naming `MazeStyle`, `STYLES`, `STYLE_NOTES`, `DEFAULT_STYLE`,
  `named_style`, `drawable_style` and `style_name`, the three shipped
  styles with the wall and the door each draws, and a `>>>` example the
  page's own suite runs. The `style` argument is written into the row of
  every drawing and overlay call that takes one, and `style_document`
  into the save-file table. Every one of those names has been exported
  since `--style` shipped - `py_maze` re-exports each module's `__all__`
  - so the page was the whole of what was owed
- **`TestCarvingSectionExamples` runs the picture every style
  documents.** The `box` and `block` pictures on the options page were
  shown and compared against nothing, and `ascii` had no picture of its
  own, so the page shows all three and the loop runs all three.
  `test_every_style_there_is_has_a_picture_among_them` holds the
  examples against `STYLES`, so a fourth style shipped without a picture
  fails rather than going quietly undrawn

### Changed

- **The suite reads one list of marker names where it read two.**
  `MODE_MARKER_NAMES` and `MODE_MARKERS` existed to take a mode's four
  markers out of a play screen before the screen was read against the
  style it was drawn in. The four are fields of a style now, so nothing
  is subtracted and `FALLBACK_MARKER_NAMES` holds all twelve, one to a
  field. `test_the_mode_markers_leave_seven_characters_behind` is
  `test_the_twelve_fields_fall_back_to_eleven_characters`, and the
  class states four literals rather than five - 12, 11, 11 and 12 -
  `len(MODE_MARKERS)` having gone with the set it counted.
  `test_a_mode_draws_its_own_four_markers_from_the_style` is what
  replaces the subtraction: it finds each of the four on the cell the
  mode put it on, where the subset check on its own passed for a screen
  drawing all four from the module constants
- **Three pages say which marker a style re-picks.** The options page,
  the modes page and the cheat sheet each said that everything laid over
  the maze is drawn the same way in every style, which was true of the
  eight fields a style had and is not true of the door. All three now
  say which marker moves and why, the options page at length beside the
  pictures, and `test_the_section_says_which_marker_a_style_re_picks`
  holds that page to the glyph rather than to prose about it

### Fixed

- **The comment on `FALLBACK_MARKER_NAMES` counts the literals its own
  next paragraph counts.** It opened "Four literals hold the figures this
  class states in prose" and named `len(MazeStyle._fields)` at `8`,
  `len(MARKERS)` at `11`, `len(fallbacks)` at `7` and `len(named)` at
  `12`. There are five. `len(self.MODE_MARKERS)` at `4` is a literal of
  the same test, and the thirteenth-marker paragraph two paragraphs below
  already counted it among "the literals", so the comment contradicted
  itself inside one comment block. It now says five and names it. And "all
  four literals, every one of which moves" was wrong in both halves: it
  now names the four of the five a ninth style field moves -
  `len(MazeStyle._fields)`, `len(MARKERS)`, `len(fallbacks)` and
  `len(named)` - and says `len(MODE_MARKERS)` is the one a style field
  leaves where it is, because `MODE_MARKERS` is built from
  `MODE_MARKER_NAMES` and a style field is not a name on that list
- **Both enumerations name the comment above `len(named)`.** The comment
  `1.0.0a23` added there states two figures of its own, `len(MARKERS)` at
  `11` and `len(MODE_MARKERS)` at `4`, and was named in neither list of
  the prose a figure sends an editor to - which is the whole of what those
  lists are for. A ninth field takes the `11` to `12`; a fifth mode marker
  drawn with a new glyph takes the `11` to `12` and the `4` to `5`, so it
  belongs in both. Every other figure-bearing comment in the class was
  named, so it was the one miss, and it was the comment the same turn wrote
  while rewriting the lists a figure sends an editor to
- **The sentence above `len(named)` is narrowed to the glyphs it holds
  for.** It said a fifth mode marker "drawn as a character `MARKERS`
  already holds leaves `len(MARKERS)` at 11 and `len(MODE_MARKERS)` at 4,
  and every other count in this class with it", which holds for the four
  glyphs `MODE_MARKERS` already holds and for none of the other seven.
  Measured by defining `DOORWAY_MARKER = COLLECTIBLE_MARKER` in
  `py_maze/rendering.py`, re-exporting it and listing it in
  `MODE_MARKER_NAMES`: `len(self.MODE_MARKERS)` fails `5 != 4` beside
  `len(named)`'s `13 != 12`, where the same plant written
  `DOORWAY_MARKER = DOOR_MARKER` leaves `len(named)` the single failure.
  The sentence now says four glyphs and says what the other seven do, so
  it states what it was written to state - that `len(named)` is the only
  reading holding four of the eleven

## [1.0.0a23] - 2026-12-06

The figure `test_the_twelve_named_markers_are_every_marker_the_module_defines`
is named for, held by a literal at last. The check compares a set of names
against a set of names, so the twelve in its own title was read by nothing,
and `1.0.0a22`'s rewrite of the comment above `FALLBACK_MARKER_NAMES`
defended three literals on the ground that "each holds a figure a comment
states in prose" while leaving that one unpinned. All of this is the suite's
own text and its own counts; nothing a run of `py_maze` does changes here.

### Added

- **`test_the_twelve_named_markers_are_every_marker_the_module_defines`
  pins the figure its name states.** `len(named)` at `12` is the fifth
  literal of that class, beside `len(MazeStyle._fields)` at `8`,
  `len(MARKERS)` at `11`, `len(MODE_MARKERS)` at `4` and
  `len(fallbacks)` at `7`, and it is the only one that reads the
  hand-written name lists rather than the characters they hold. That
  matters twice over. A thirteenth marker drawn with a new glyph moved
  two of the four old literals and nothing else: update them and the
  suite was green with a check named for twelve markers asserting
  thirteen, which is what `1.0.0a22`'s own entry measured and left. A
  thirteenth marker drawn with a glyph `MODE_MARKERS` already holds
  moved none of them at all - `MODE_MARKERS` is a frozenset built from
  `MODE_MARKER_NAMES`, so a fifth mode marker written as `#` leaves
  `len(MARKERS)` at `11` and `len(MODE_MARKERS)` at `4`. Measured by
  defining `DOORWAY_MARKER = DOOR_MARKER` in `py_maze/rendering.py` and
  listing it in `MODE_MARKER_NAMES`: every other check of the class passes
  and the new literal is the single failure, `13 != 12`

### Changed

- **The comment on `FALLBACK_MARKER_NAMES` names the prose a ninth field
  costs, not just the lists.** It said six edits, all of them in that
  class: the field in `STYLE`, a line in the list, a character in
  `MARKERS`, and the three counts pinned as literals. The three literals
  exist to make a stale sentence fail rather than merely read wrong, which
  means every sentence they hold is an edit of its own, and the six left
  all of them out - this class's opening comment, the comment on
  `MODE_MARKERS`, the comments in
  `test_no_shipped_style_can_tell_a_field_from_its_marker` and
  `test_every_mode_draws_its_whole_play_screen_from_the_style`, the
  sentence inside `test_the_mode_markers_leave_seven_characters_behind`,
  and the two test names carrying a figure. The comment now names each of
  them, for a ninth field and for a thirteenth marker separately, and
  gives neither case a total: a total is one more figure stated in prose
  and held by nothing, and this comment has already had two of them wrong
- **The sentence in `test_the_mode_markers_leave_seven_characters_behind`
  says where its twelve is held.** It states five figures - eleven
  characters, twelve module markers, four of them a mode's, seven over
  eight fields - and four of the five are pinned in the test it sits in.
  The fifth is pinned in the check above it, because nothing where the
  sentence stands reads the names at all

## [1.0.0a22] - 2026-12-04

The two readings `1.0.0a21` added, each held to the claim its own comment
made. One read `dir(py_maze)` for markers a module defines, which is the
exported half of what it was written to catch; the other reads
`.gitignore` while the comment naming it said the files were untracked.
Both are the suite's own text rather than the package's, so nothing a run
of `py_maze` does changes here.

### Changed

- **`test_the_twelve_named_markers_are_every_marker_the_module_defines`
  reads the modules rather than the package.** `dir(py_maze)` holds what
  `py_maze/__init__.py` re-exports, and the comment above the check opens
  on the case that reading does not cover - a marker added to a module and
  left off both hand-written lists. Measured by defining
  `DOORWAY_MARKER = '%'` in `py_maze/rendering.py` and leaving it out of
  `rendering.__all__`: the suite stayed green at 1321 tests and the check
  never saw it, because an unexported name is absent from the package's
  own `dir()`. A `modules()` helper on the class now imports every module
  the tree carries and the check reads the union of their `*_MARKER`
  attributes, so the same plant fails by name with `'DOORWAY_MARKER'`.
  The modules come from `package_modules()` rather than from
  `PACKAGE_MODULES`, so `__init__.py`, `__main__.py` and a module added to
  the package and to nothing else are all read -
  `test_the_width_is_read_for_every_module_the_package_carries` holds the
  tuple to the tree in one direction only
- **The comment on `FALLBACK_MARKER_NAMES` says what a ninth style field
  actually costs.** It read "a ninth field is one line here on top of
  `STYLE`", where the same class pins `MARKERS` as a hand-written
  `frozenset('* o.?~$X#&@')` and
  `test_the_mode_markers_leave_seven_characters_behind` holds
  `len(MazeStyle._fields)` at `8`, `len(MARKERS)` at `11` and
  `len(fallbacks)` at `7` as literals: six edits, all of them in that
  class. The `1.0.0a21` entry named all six and the comment named two, so
  the comment is the half that moved. The three literals stay deliberate -
  each holds a figure a comment states in prose, and `1.0.0a19`'s comments
  said eight characters where there were seven, which is what pinning them
  caught - and reading them off the lists instead would make the claim
  cheap and leave the prose unheld
- **The comment above `GENERATED_DOCUMENT` says what its check reads.** It
  said the two generated documents are untracked, that `.gitignore` names
  both, and that
  `test_the_generated_documents_are_the_ones_gitignore_leaves_out` "is what
  holds all four to it" - four paragraphs including the untracked claim.
  The check reads `.gitignore` and not the index, so the untracked claim is
  the one thing it does not hold: `git add -f CHANGELOG-2026.md` with
  `.gitignore` left alone puts the year file in the index and passes.
  `CONTRIBUTING.md`, `docs/development.md` and the `1.0.0a21` entry were
  all written to that limit in the same turn; the comment that names the
  check was left making the strongest of the four claims, and now says the
  same thing they do

## [1.0.0a21] - 2026-12-02

Two readings the suite had never had, both of claims it was already making.
Four documents say the changelog's year files and the completed-items
archive are untracked, and nothing read the one file all four name as the
reason; two tests spelled the module's twelve marker names out by hand, and
nothing held either list against the module that defines them. The
documentation and chore work waiting under `## [Unreleased]` ships here,
which is what that heading is for.

### Added

- **`test_the_generated_documents_are_the_ones_gitignore_leaves_out` reads
  the `.gitignore` that four documents give as their reason.** `1.0.0a20`
  rewrote the preamble of this file, the shape paragraph in
  `CONTRIBUTING.md`, the same paragraph in `docs/development.md` and the
  comment above `GENERATED_DOCUMENT` and `ROLLED_CHANGELOG` to say
  `TODO-archive.md` and the `CHANGELOG-<year>.md` files are untracked, each
  written beside a working copy its roll has run in rather than carried by
  the repository. Nothing exercised any of them: `root_documents()` matches
  the year files away by pattern whether they are tracked or not, and
  `TestDevelopmentFileTree.EXPECTED` names `.gitignore` as a file the root
  carries rather than reading what is inside it - so
  `git add -f CHANGELOG-2026.md`, or dropping the `CHANGELOG-*.md` line,
  made all four false and failed nothing. That is what `6a3fa34` and
  `1fdd8e2` did between them on 11-23-26, and three of the paragraphs
  stated the old state for two days with the suite green. The check reads
  the patterns in file order and lets the last match win, the way git reads
  them, so a `!` line below a pattern undoes it rather than counting as a
  second pattern, and it wants no subprocess and no checkout. Measured both
  ways: dropping the `CHANGELOG-*.md` line fails naming
  `CHANGELOG-2026.md`, and appending `!TODO-archive.md` fails naming
  `TODO-archive.md`
- **`test_the_twelve_named_markers_are_every_marker_the_module_defines`
  holds the suite's two marker lists against the package.** The names are
  written out by hand and `MARKERS` is the characters they hold, so a
  thirteenth marker - the glyph a style field or a mode the road map still
  owes would arrive with - was read by nothing: the loop over the names
  walks the list it was given, and the counts beside it hold the lists
  against each other rather than against `py_maze`. What the package
  exports is now read back, so a marker left off is named rather than
  reported as a count that moved. Measured by defining a
  `DOORWAY_MARKER` on the package: the failure reads `'DOORWAY_MARKER'`

### Changed

- **`TestEveryFieldOfAStyleDraws` names the eight fallback markers once,
  rather than spelling them out in two tests.**
  `test_the_style_shares_no_character_with_a_module_marker` listed all
  twelve marker names and
  `test_the_mode_markers_leave_seven_characters_behind`, added by
  `1.0.0a20`, listed the eight fallbacks again. They were the one thing two
  of the class's tests shared that it had not hoisted to a constant -
  `STYLE`, `MARKERS`, `MODE_MARKERS`, `PICKUPS` and `HINTS` all are - and
  each had to be kept in step with `MazeStyle._fields` and `MODE_MARKERS`
  by hand. `FALLBACK_MARKER_NAMES` and `MODE_MARKER_NAMES` now hold them,
  the twelve-name list is written as the two added together, `MODE_MARKERS`
  is built from the second rather than from four `py_maze.` attributes
  spelled out beside it, and the eight names are held against
  `len(MazeStyle._fields)`. The character counts the test already pinned are
  unchanged - `len(MARKERS)` at eleven, `len(MODE_MARKERS)` at four and
  `len(fallbacks)` at seven - so a ninth style field is one line in that
  list rather than a line in two, on top of `STYLE`, `MARKERS` and those
  three figures, and the test above says which marker went unlisted
- **`CONTRIBUTING.md` and `docs/development.md` say the `.gitignore` claim
  is read back.** Both paragraphs gave `.gitignore` as the reason the two
  generated documents are left out of the shape count and left it there;
  each now says the file is read back for both patterns, so a run that drops
  or negates either one fails a test. What the index holds is a different
  claim and is not read, so a `git add -f` that leaves `.gitignore` alone
  still passes - the sentences are written to say what the check reads. The
  comment above `GENERATED_DOCUMENT` names the check that holds all four
  paragraphs

### Fixed

- **The chore item `1.0.0a20` queued counted one check twice.** Under
  `## Documentation and Chores`, *"Say in `.claude/constants.md` that the
  override branch's flag promotion is correct and unexercised here"* said
  three checks had been written to wait for the state that branch needs, and
  listed `Deferred GUI Test 2`'s agent note from 10-09-26 and *"the section
  retired on 11-24-26 after 46 days and 42 observed lines"* as two of them.
  The same release's own archived found issue records those as one section:
  written 10-09-26, named stale on 11-24-26 at 46 days against a limit of 30,
  and closed on that ask - 10-09 plus 46 days is 11-24. Two checks were
  written, that section and the live check re-aimed on 11-25-26, so the item
  offered the operator a count one too high for the thing it asks them to
  decide. It now says two, with the retirement a clause on the section it
  retired. The title still reads "a fourth time", which counts raisings
  rather than checks - the 10-09-26 note, the found issue that retirement
  raised, and the item itself - and is left as written

## [1.0.0a20] - 2026-11-25

Every claim this entry corrects is a claim about the repository rather than
about the code: a marker count stated in two comments and checkable in
neither, and four places describing the changelog's year files as documents
a clone carries. The suite gained the one test that makes the count
checkable.

### Added

- **`test_the_mode_markers_leave_seven_characters_behind` pins the partition
  both `MODE_MARKERS` comments describe.** `MARKERS` is
  `frozenset('* o.?~$X#&@')` - eleven characters for the twelve markers the
  modules define - and `MODE_MARKERS` holds four of them, so what the eight
  style fields fall back to is the other seven. The figure was stated in two
  comments and in the `1.0.0a19` entry and checkable in none of them: it now
  reads the sets, holding `len(MazeStyle._fields)` at eight, `len(MARKERS)`
  at eleven, `len(MODE_MARKERS)` at four, and `MARKERS - MODE_MARKERS`
  against the eight fallback constants themselves, which are seven
  characters. Measured by moving that last count to the eight the comments
  had: the test fails

### Fixed

- **The two comments on `MODE_MARKERS` counted seven characters as eight.**
  `test_py_maze.py` said "the other eight of MARKERS are exactly what a
  style field falls back to" where `MODE_MARKERS` is defined, and
  "subtracting the whole of MARKERS instead takes the eight characters a
  style field falls back to out of the set as well" in
  `test_every_mode_draws_its_whole_play_screen_from_the_style`.
  `len(MARKERS - MODE_MARKERS)` is seven, `FRONTIER_MARKER` and
  `HINT_MARKER` both being `?`; eight is the count of the style's fields,
  which is the distinction the `1.0.0a19` entry drew one commit earlier and
  these two comments dropped. Both now say seven characters over eight
  fields
- **Four places described the changelog's year files as documents this
  repository carries.** `.gitignore` names `CHANGELOG-*.md` and
  `TODO-archive.md`, so a `git clone` gets neither, while the two
  `> N earlier entries in CHANGELOG-<year>.md` pointers above the entries
  here name them as though it did. Those pointer lines are the changelog
  roll's own output and are rewritten by every roll, so the four places a
  person writes are what changed: the preamble of this file, the shape
  paragraph in `CONTRIBUTING.md`, the same paragraph in
  `docs/development.md`, and the comment on `ROLLED_CHANGELOG` in
  `test_py_maze.py`. Each now says the year files are written beside a
  working copy the roll has run in, with the entries they count in this
  repository's history rather than in a document it holds. The
  `ROLLED_CHANGELOG` comment no longer dates their absence to before
  2026-11-23, which is still the state of every checkout but the one the
  roll ran in

## [1.0.0a19] - 2026-11-23

Three readings of the style work, and the one of them that was a test
passing for the wrong reason. The mode screen's subset assertion took the
whole marker table off the screen before comparing it against the style,
which is every fallback that assertion existed to catch; nothing settled a
style against the one half of `can_display` a real console was measured
refusing on; and the sentence corrected in `1.0.0a18` still told a reader
on a `cp437` console that the code page decided a fallback it does not
decide.

### Fixed

- **The mode screen subtracts the four markers a mode draws, not all
  twelve.** `test_every_mode_draws_its_whole_play_screen_from_the_style`
  closed with
  `assertLessEqual(set(''.join(rows)) - self.MARKERS, set(self.STYLE))`.
  Eight of the twelve markers in `MARKERS` - seven distinct characters
  among them, `FRONTIER_MARKER` and `HINT_MARKER` both being `?` - are
  exactly what a style field falls back to, so every fallback the reading
  exists to catch came off the set before the comparison ran. Measured
  against the eleven mutations the `1.0.0a18` entry lists and the wall read
  beside them: the test caught one of those twelve, `self.style.player`,
  and passed both `maze_lines` reads and the other two of
  `MazeGame.frame`'s. It now subtracts `MODE_MARKERS` alone -
  `CHASER_MARKER`, `DOOR_MARKER`, `BOX_MARKER` and `GUIDE_MARKER`, the four
  a mode lays over the maze itself - and the screen it reads carries five
  of the eight fields rather than three, the pickups arriving with the game
  and the hint cells set the way `show_hint` sets them. Re-measured, it
  fails on five of the twelve: both `maze_lines` reads and all three of
  `MazeGame.frame`'s. The seven it still passes are the overlay and solver
  reads, which a mode's play screen does not go through, and each of those
  is read by a test of its own
- **The legacy stdio writer names the process's ANSI code page, and the
  Drawing Styles section now says so.** The paragraph corrected in
  `1.0.0a18` closed "and there `cp437` and `cp850` carry both of these
  walls while `cp1252` carries neither", which is true of a stream
  redirected under such a locale and misleading about the other
  destination the same sentence named. Read off a real console: at
  `chcp 437` with `PYTHONLEGACYWINDOWSSTDIO=1`, `sys.stdout.encoding` is
  `cp1252` and both `--style box` and `--style block` fall back to `*`,
  though `cp437` carries both walls - and the same run on a `chcp 1252`
  console reports `cp1252` as well, so the console's output code page is
  not being read at all. The child reported `isatty` true in both, so the
  handle really was a console rather than a reopened descriptor. The
  fallback is the right answer either way, the writer being what cannot
  encode the wall, but a reader was told `chcp` decided it one paragraph
  after being told `chcp` decides nothing on a console. The section now
  separates the two destinations, keeps the `cp437` and `cp850` clause for
  the redirected one it is true of, and says the writer reads the ANSI code
  page rather than the console's. The `drawable_style` docstring said "a
  stream naming a code page of its own" and needed no change

- **The checks that read the repository root for documents leave a rolled
  changelog out, the way they already left the TODO archive out.** This
  run's archive step moved 26 changelog entries older than the retention
  window into `CHANGELOG-2026.md` and `CHANGELOG-2025.md` beside
  `CHANGELOG.md`, and three tests failed on them at once: both subtests of
  `TestDevelopmentFileTree.test_it_lists_the_files_the_repository_carries`,
  because a new root document has to be drawn on the project structure map,
  and
  `TestRepositoryTextShape.test_the_prose_read_here_is_every_document_the_root_carries`,
  because `DOCUMENTS` is held against what the root carries. `root_documents`
  already excluded `TODO-archive.md` for the reason that covers these word
  for word - a document a tool writes holds text verbatim under a heading
  the tool wrote, so its shape is the roll's and not this repository's to
  keep - so the exclusion is now the two of them, the changelog's matched on
  `CHANGELOG-<year>.md` rather than named. Naming them would be a list that
  falls behind on a January 1st, and what it would fail is the check holding
  the root against `DOCUMENTS`: the new year would be reported as an unread
  document rather than as a list wanting a line. Putting them on the map
  instead fails the other way round, since
  `test_every_entry_it_draws_is_really_there` holds every entry to being on
  disk and a year file need not be. The claim both `docs/development.md` and
  `CONTRIBUTING.md` make - that the list is every Markdown document the root
  carries - now says "that a person writes" and names the two the rolls
  write

### Added

- **A style settled against a console, which is the half of
  `can_display` the fallback was never driven through.** Every stream in
  `TestDrawableStyle` came from `stream_with`, a mock whose `fileno()` is
  not a descriptor, so `is_a_terminal` answered False and the whole class
  settled on the encoding half. Measured at `chcp 437`, `1252` and
  `65001`, that is the half that never fires: `sys.stdout.encoding` is
  `utf-8` on all three and `can_encode` passed everything asked of it,
  while the only refusal in 18 console runs was the cell half turning down
  the win banner's party popper on every one of the three code pages.
  `TestCanDisplay` covers that branch for `can_display` itself and nothing
  paired it with a style. Two tests now do: a style holding a character
  above the basic multilingual plane falls back to `ascii` against a
  console stand-in reporting `utf-8`, built the way
  `TestCanDisplay.on_windows` builds one, with `can_encode` asserted to
  pass the same style so the refusal is read as the cell half's; and the
  same console keeps every shipped style, which is the control a stand-in
  that refused everything would have passed without reading a style at
  all. Both are stdlib-only and run wherever the suite runs, unlike the
  console harness that measured this. The first is the only test of the
  1,318 that catches `drawable_style` asking `can_encode` in place of
  `can_display`
- **The corrected sentence is pinned where it was rewritten.** The
  Drawing Styles section has now been corrected twice for saying the
  console's code page decides something it does not, so the shape of the
  mistake - naming the legacy writer without naming the code page it reads
  - is held by a test: the section names `PYTHONLEGACYWINDOWSSTDIO` and
  names the ANSI code page. Reverting the paragraph to either earlier
  wording fails it

### Changed

- **`TestRedrawInAStyle.LINES` counts the widths the class actually
  takes.** Its comment read "rows enough that `fit_frame` never cuts the
  frame, at either width" while `WIDTHS` holds three - `WIDE = 100`,
  `NARROW = 40` and `TIGHT = 15`. The substance was right and only the
  count was wrong: `frame_height` of the `seed=2024` play frame is 18, 19
  and 22 rows at those widths against `LINES = 24`, so `fit_frame` hands
  all 18 lines back untouched at every one of them and the pin compares
  two screens rather than two windows. The comment now says that, with the
  three figures, so a reader checking whether the tightest width was
  allowed for is not told it was never considered

## [1.0.0a18] - 2026-11-16

What `--style` says about its own fallback, corrected against a real
console, and the seven fields of a style that nothing was reading. The
fallback itself is sound and was measured firing; what was wrong is the
trigger every one of its five prose locations named. Beside that, a style
whose eight fields are eight distinct characters, which is the first thing
in the suite that can tell a field being read from a field being ignored.

### Fixed

- **The `--style` fallback is read off the stream's encoding, not off the
  console's code page.** The Drawing Styles section of `docs/options.md`
  said "A Windows console on a legacy code page is the usual case:
  `cp437` and `cp850` carry both of these walls and `cp1252` carries
  neither", the `drawable_style` docstring said "a console on a legacy
  code page cannot carry the light cross", and `--help` told every reader
  that "A style the terminal cannot draw falls back to ascii". Read back
  off a real console, none of the three holds: at `chcp 1252` both
  `--style box` and `--style block` draw their own wall, every cell of
  the maze holding U+253C or U+2588 and none holding U+FFFD. CPython
  writes to a Windows console through `_WindowsConsoleIO`, which is
  `WriteConsoleW` and UTF-16, so `sys.stdout.encoding` is `utf-8` on
  every code page and `can_encode` is never asked the question the
  documentation described. What does fire the fallback is a stream whose
  encoding really is a legacy code page - output redirected to a file or
  a pipe under such a locale, or a run with
  `PYTHONLEGACYWINDOWSSTDIO=1`, which puts the legacy writer back in
  front of the console - and both were measured doing it, silently and
  exit 0. All three locations now name that, and the one-line summaries
  in `README.md`, `docs/index.md` and `docs/CHEATSHEET.md` say "where the
  destination cannot carry them" rather than naming the terminal: a
  bullet of that length does not owe the distinction, but it must not
  name the wrong half of it. The `box` note `--help` prints beside the
  corrected sentence is reworded with it, for the same reason
- **The win banner's paragraph in `docs/playing.md` tells the same story
  about the same two cases.** It opened "A legacy code page cannot encode
  the glyph at all; a classic console window ... encodes it perfectly
  well and still cannot draw it", which reads as a console at `chcp 1252`
  being the first of the two when it is always the second. The paragraph
  now says which destination is which and why a console cannot be the
  first. What the banner prints is unaffected either way: the party
  poppers are above the basic multilingual plane, so a classic console
  falls back on the cell half whatever its code page carries

### Added

- **A style whose eight fields are eight distinct characters, so the
  seven that were unexercised stop being unexercised.** All three shipped
  styles are `ASCII_STYLE._replace(wall=...)`, so `open_cell`, `player`,
  `solution`, `frontier`, `visited`, `hint` and `collectible` hold the
  same character in every one of them, and every test that read a field
  compared it against `BLOCK_STYLE.<field>` - which is that same ASCII
  constant. Measured by mutation before the change: reverting
  `style.open_cell` in `maze_lines`, `style.solution` in
  `solution_overlay`, `style.collectible` in `collectible_overlay`,
  `style.frontier` and `style.visited` in `animate_search`'s overlays,
  those two and `style.solution` in its legend, and `self.style.player`,
  `self.style.hint` and `self.style.collectible` in `MazeGame.frame`,
  each to the constant it replaced, left the whole suite green.
  `TestEveryFieldOfAStyleDraws` draws the fixed `seed=2024` maze with a
  `MazeStyle` of eight characters no module defines, through
  `maze_lines`, both overlays, `animate_search` and `MazeGame.frame` in
  every mode, and asserts each field's character lands in the cells that
  field draws. Re-run against it, all eleven of those mutations now fail
  at least one test. Two of its tests are guards rather than readings -
  that the style shares no character with any module marker, and that no
  shipped style could have done this job - because without the first
  every assertion holds whether the field was read or not
- **The redraw pinned against a style in the suite's own screen.** No
  test walked a game through a move in a style at all: the style tests
  read `maze_lines`, the overlays, the solver's legend and which style a
  game was handed, and every redraw test ran in `ascii`, so the one
  thing a style could break about the redraw was checked only by a
  harness needing a Windows console. `TestRedrawInAStyle` plays a fixed
  dozen moves - two turns and a backtrack among them, every one landing
  on a new cell - once per style, at the three widths the console
  reading was taken at, and asserts the block screen with U+2588 put
  back to `*` equals the `ascii` screen row for row. 100 columns wraps
  nothing, so a move writes the rows it changed; 40 and 15 carry the
  controls line onto the row below, so every frame is drawn whole. A
  third test holds the two widths to being those two halves, since a pin
  taken at one of them says nothing about the other. `PlaySession` takes
  a `style` to make this possible, passing it to the `MazeGame` it
  builds the way a run hands one over

### Changed

- **The two style tests that read wider than they are say so.**
  `test_the_overlays_draw_what_the_style_they_are_given_draws` and
  `test_the_solver_names_the_markers_its_frames_were_drawn_with` both
  pass against code that ignores the style it was handed, because the
  fields they compare are `BLOCK_STYLE`'s and `BLOCK_STYLE`'s are the
  constants. Both are kept - they pin the shape of what an overlay and
  a legend return - and each now carries a comment saying what it cannot
  tell apart and where those fields are actually read

## [1.0.0a17] - 2026-11-14

What a maze is drawn with is a choice now. The eight markers a picture is
made of are one object, three styles are built out of it, and `--style`
picks between them, with the two that leave ASCII giving way wherever the
terminal cannot draw them. A bare run draws exactly what it drew before the
option existed. The comment correction that was waiting under
`## [Unreleased]` ships here as well, written reviewing `1.0.0a16` after it
was tagged.

### Fixed

- **The comment on the heading pin says what both of its subtests do.**
  The `1.0.0a16` entry below records that the block swap keys each of the
  two statement shapes under the older entry, and the comment on
  `test_a_heading_below_a_statement_keys_it_under_the_entry_above` still
  read the other way: that the loop fails the two shapes differently, a
  paragraph by the order alone and a bullet by its own opener, and that
  one shape passing said nothing about the other. Both subtests report
  the same keying failure under the reordering the pin names - the
  `version = heads[number]` assignment lifted over the flush - and under
  the `statements.setdefault(heads.get(number, version), [])` keying
  mutation, because a bullet's opener flushes the statement above it
  rather than the one it starts, so an entry carrying one statement
  never flushes early and the heading is what reaches both shapes. The
  comment names the second mutation too, exchanging the two blocks
  whole, which carries the append up as well and does key the bullet
  correctly: that edit is the one the earlier wording was describing, and
  leaving the two unnamed is what let the rationale be rewritten twice.
  Both shapes are kept: the pin holds, and its rationale was what was
  wrong. The `1.0.0a16` wording stands as released; this entry is the
  correction to it
- **The usage block on the options page is the usage the parser prints.**
  It showed `--mode {plain,chase}` and no `--quest-stages` at all, so it
  had been stale since quest mode shipped. Nothing read it: the examples
  the suite runs as written are named one at a time on the generating and
  scripting pages, and this block is on neither
- **The README counts the options there are.** It said twenty-one and
  listed ten of them as "the rest", leaving `--quest-stages` out of both
  the count and the list while the options page tabled it. With `--style`
  there are twenty-three, which is what it now says

### Added

- **The markers a maze is drawn with are one object.** `MazeStyle` is a
  named tuple of the eight the picture is made of - the wall, the open
  cell, the player, the solution, the frontier, the visited cell, the hint
  and the collectible - so a second way of drawing a maze is a second
  object rather than a branch inside `maze_lines`. The chaser, the door,
  the box and the guide stay module constants: each belongs to one mode
  and was picked to say something a glyph had to argue for, the door
  having to read heavier than the wall beside it, so a style re-picking
  them would be making those arguments again against a wall it knows
  nothing about
- **The markers py_maze has always drawn with are a style under a name.**
  `ASCII_STYLE` is built out of `WALL_MARKER` and the seven beside it
  rather than repeating their characters, so a marker a caller imports by
  name and the style that draws it cannot drift apart. It is what
  `DEFAULT_STYLE` names and what every drawing function falls back on
  when it is handed no style, which is why a run with no options draws
  what it drew before and the suite's fixed mazes still match
- **A box-drawing style, drawn only where it can be.**
  `BOX_DRAWING_STYLE` draws its wall with the light cross: a wall here is
  a whole cell rather than the edge of one, and that is the one character
  in the set that joins to the cell beside it on all four sides, so a run
  of them reads as the lattice a maze is. `drawable_style` settles a name
  against the stream before the maze is drawn and hands back
  `ASCII_STYLE` where the destination cannot draw every character of the
  one asked for, the way `win_banner` falls back to its plain wording.
  The whole style gives way rather than the character that failed, so a
  picture is never half in one style and half in another
- **A block style, for a font the asterisk reads poorly in.**
  `BLOCK_STYLE` draws a full block for a wall and leaves the cell a
  space, so the maze reads as one wall with the corridors cut out of it
  rather than as a grid of characters. Both of these walls are in `cp437`
  and `cp850` and in neither `cp1252` nor ASCII, so the fallback is a
  measurement of the destination rather than a rule about Unicode
- **`--style` picks between them**, defaulting to `ascii`, with the names
  and what each draws listed in its help text the way `--algorithm` lists
  its own. It has no short flag, both `s` letters being spoken for. The
  style is settled once for the run and handed to the picture, the
  solver's frames and the play screen alike, so a fallback reaches all
  three or none of them, and every mode names it rather than reading it
  out of the settings a mode reads one each of. A maze is saved in
  `ascii` whatever it is drawn in: the format fixes the characters a
  picture is read back from, so `save_lines` passes no style at all
- **The option is documented where the others are.** A `Drawing Styles`
  section on the options page draws the same maze in all three and says
  the two things a terminal hides - the silent fallback, and the save
  file being written in `ascii` regardless - with the option tabled on
  the options page and the cheat sheet and a feature line in the README
  and on the site's front page. The style names are on the public surface
  as `STYLES`, `STYLE_NOTES`, `named_style` and `drawable_style`; the
  table `docs/library.md` owes them is still queued

## [1.0.0a16] - 2026-11-10

Four of the pins `1.0.0a15` added or reworded held less than they named: a
block order nothing read, an empty entry reported as the wrong failure, a
blank-line rule the Python files stood outside, and a fixture whose own
margin was recorded nowhere. Found reviewing `1.0.0a15` after it was tagged.

### Added

- **A statement is pinned to the heading it was written below.**
  `changelog_statements()` flushes the statement it is holding before it
  moves to the heading it has just reached, and nothing read that order.
  Every changelog the suite reads puts a blank line above a heading, which
  flushes the statement a line earlier and leaves the order making no
  difference, so the shape that reads it is the one none of them writes. A
  heading directly below a paragraph keys that paragraph under the entry the
  heading opens once the two blocks are swapped, which is the newer entry's
  prose answering for the older entry. Both statement shapes are written,
  and the swap keys each of them under the older entry: a bullet's own
  opener flushes the statement above it rather than itself, so where an
  entry carries one statement the heading is what reaches both shapes
- **A run of three blank lines is reported in the Python files.** `1.0.0a15`
  records a run of three before a class becoming two, and nothing held that.
  The pair check reads the Markdown documents and the published pages, so
  the run could come back to either Python file unreported. PEP 8 asks two
  blank lines between top-level definitions and names no shape that takes
  three, so the Python files are read for the run where the documents are
  read for the pair: `test_py_maze.py` and every module under `py_maze/`,
  both already in reach of the width checks beside it

### Changed

- **Every entry carrying a version is read for prose, not every dated
  one.** The dateless `## [Unreleased]` heading is the one this project adds
  by hand between releases, and an empty one was the single shape the check
  could not see, so the keying pin failed in its place and reported the
  order of the entries when what was wrong was an entry missing from them.
  The check named for an entry read as no prose reports it now
- **The keying pin fails for the order alone.** It compared the versions
  keyed against every version the file heads, so an entry read as no prose
  was a list the wrong length rather than prose nobody could read. Only the
  versions that were keyed are compared now, and the check above reports the
  rest

### Fixed

- **The split-statement test's own margin was recorded nowhere.** The test
  fails under the span widening it was rewritten for only because its two
  statements, once joined, stand 71 characters apart, which is inside a
  spread of 120 characters. The margin is 49 of them: a first statement 49
  longer still pairs once joined and 50 longer does not, so a rewording of
  that size would send the test back to passing for the span being too
  narrow while it still read as a test of the statement boundary. The joined
  pair is asserted in the same test, which holds the fixture's own gap
  inside the spread

## [1.0.0a15] - 2026-11-08

One of the pairing tests added in `1.0.0a14` could not fail for the rule it
named, and the order the entries they read are keyed in was held by nothing.
Found reviewing `1.0.0a14` after it was tagged.

### Added

- **The order `changelog_statements()` keys its entries in is pinned where it
  is produced.** The earliest entry to state a pairing is read off the end of
  that dict, so its keys have to run in the order the file writes its entries.
  Both ends of that were already held - the file's own order through
  `changelog_entries()`, and the reader of the dict against a dict written by
  hand - and the reader between them was held by nothing. Keying its entries
  by a text sort of the version left the whole suite passing, because the
  three versions this file carries reach the right answer under a text sort by
  luck. Reversing the order was caught, so what was missing was the general
  pin rather than any pin at all

### Fixed

- **The test naming the one-statement span could not fail for it.** A pair
  split across two statements is no claim, and neither statement the test
  passed held the constant at all - so the reader answered no because the name
  was absent rather than because the span is one statement. Widening the span
  to the joined statements left every test passing, which is to say the span
  the class comment opens by describing was exercised by nothing. One
  statement now names the constant and the next carries the count, near enough
  to pair once joined, and the widening fails here
- **A comment credited another test with catching a lowered span figure.** The
  test it named reads the one pairing this file really carries, and that
  statement writes its two ends a handful of characters apart, so it fails
  only for a span narrower than that handful. Most of the range below the
  figure is caught by the equality the comment was attached to, and the
  comment read that equality as guarding one direction where it guards both
- **Three blank lines stood before a class.** Every other top-level definition
  in the suite is preceded by two, and that run of three was the only one in
  the file

## [1.0.0a14] - 2026-11-06

What settles a claim about a constant's length, the fenced example that could
have answered for one by accident, and tests for the three pairing rules this
project's own prose never reached. Found reviewing `1.0.0a13` after it was
tagged, alongside the two corrections that were already waiting here for a
number.

The reader added in `1.0.0a13` held a comment's credited version against that
version's entry and took any entry stating the pair as an answer. Three
entries here state the one pairing the suite credits, because a length gets
restated whenever new wording is written to fit inside it and again whenever a
correction has to quote it - so the check could be satisfied by re-dating the
comment to an entry that records no change to the constant at all, which is
the failure the reader exists to catch.

### Added

- **The three rules the pairing check rests on are exercised.** The pattern
  reads the count written before the constant as well as after it; the two
  have to stand within a fixed span of each other inside one statement; and
  the entries stating a pair are reported in the changelog's own order. A
  passing run reached none of the three - every statement in this file names
  the constant first, nothing in it stands anywhere near the edge of that
  span, and the list of entries is only built once a claim has already failed.
  Each was taken out in turn and the whole suite still passed. The span's own
  figure is held to its value as well, since the boundary tests read the
  constant and would otherwise follow it anywhere
- **The changelog reader is tested against changelogs written for the
  purpose.** `changelog_entries()` and `changelog_statements()` take the path
  they read, defaulting to this file, so a test can write a synthetic entry
  the way the comment reader's tests already write synthetic Python. This file
  carries no fenced block anywhere, which is why the reading below could be
  pinned no other way

### Changed

- **The entry that settles a credited claim is the one recording the change**,
  not every entry that mentions the pairing. The earliest entry stating it is
  the one held to, and a comment crediting a later one is reported even though
  that entry does say the words. Earliest is read off this file's own order,
  which runs newest first and is already held to that, rather than by sorting
  the version strings. A text sort reaches the right entry for the three
  versions this file happens to carry and the wrong one for any two whose
  counters are a single digit, so what is held is the order rather than one
  answer it produced. The entry's own `### Added` or `### Fixed` section was
  the other candidate and is wrong here: the entry recording the shortening
  writes it under `### Changed`, which is where a constant losing a word
  belongs, while both entries that only restate it write it under
  `### Fixed`. What the rule chosen cannot see is a constant reaching the
  same length twice, and the class comment says so rather than leaving the
  limit to be discovered in a green run

### Fixed

- **A figure a sentence wrapped onto a line of its own split the entry it
  was in.** Found reviewing `1.0.0a13` after it was tagged.
  `changelog_statements()` read every line opening with a number and a full
  stop as a numbered list item, and the `1.0.0a9` entry ends a sentence on a
  column count that the wrap carried onto a line by itself, so one paragraph
  of that entry was reported as two statements broken mid-sentence. The join
  is what the reader exists for: a constant named on one side of such a break
  and its count written on the other reads as unpaired, and an unpaired read
  is reported as a comment crediting the wrong version, which would be a
  correct comment called wrong. Markdown lets a numbered item interrupt a
  paragraph only where it is numbered 1, and that is the rule the reader
  keeps now: inside a list any number opens the next statement, inside a
  paragraph only a bullet or a `1.` does. The entries are otherwise read
  exactly as before, that one paragraph being the only statement anywhere in
  the file whose span changed
- **The note on reading comments described the join backwards.** The
  `1.0.0a13` entry said the four labels written from the ends of the
  tree-drawing constant lines would otherwise open the comment block below
  them. Two blank lines and a `def` stand below them; what they would have
  joined is the block above, as its closing lines, and that block introduces
  the constants rather than labelling any one of them
- **An example inside a fenced block was read as the prose of the entry round
  it.** `changelog_statements()` did not know where the fences were, unlike
  the `changelog_entries()` it keys off, which skips a fenced `## ` heading on
  purpose. Reading them on that side only was worse than reading them on
  neither: in a worked entry of the shape `CONTRIBUTING.md` shows a
  contributor - a fence holding a version heading with a bullet under it - the
  heading was skipped while the bullet was appended to the entry the fence
  sits inside, so that entry answered for a count no entry here ever stated. A
  fence now closes the statement running into it and none of its lines joins
  one
- **Two comments described the comment join backwards.** The note on reading
  comments and the test holding it both said the four labels written from the
  ends of the tree-drawing constant lines would otherwise be read as the
  opening lines of the block below them. Two blank lines and a `def` stand
  below those four; the block they would have joined is the one above them,
  which introduces the constants rather than labelling any one of them. The
  `1.0.0a13` entry said it the same way round and is corrected above, so these
  two were the places left

## [1.0.0a13] - 2026-11-04

A reader for the one claim the suite's comments make that the repository can
check itself, and the two corrections to 1.0.0a12 that were waiting for a
number.

The comment corrected below was found by reading the prose, after 1.0.0a12
was tagged and with the wrong pairing already shipped inside it. Nothing in
the suite read a claim of that shape, and the claim is mechanically
checkable: the count is in the module and this file holds one entry per
version. What stopped a reader being kept the first time was scope - one
written against a block of prose failed on the entry that had to restate the
wrong pairing in order to correct it, and was dropped rather than narrowed.

### Added

- **A comment that dates a constant's length is read against the entry it
  credits.** A sentence of a `#` comment in `test_py_maze.py` that names one
  of the package's string constants, counts its characters and names a
  version is a claim about that version's entry here, and the entry has to
  state the same count for the same constant. The shape is one count and one
  constant to a sentence: a count that cannot be tied to one name is a claim
  nothing can check, and the answer to one of those is to write it as two
  sentences rather than to have a reader guess which number belongs to which
  name. Several versions are allowed and one of them carrying the claim is
  enough, which is what lets a comment say what a wrong pairing was by naming
  the right version beside it. The comments come from the tokenizer rather
  than from lines whose first character is a `#`, because a line of a string
  can open with one and say everything a comment says. Only the suite's
  comments are read: a correction here necessarily restates the wrong
  pairing, which is what sank the reader written during the fix for it
- **The sentence is the span, rather than the comment.** The comment on
  `TestPlayScreenOnANarrowTerminal` counts `CONTROLS_LINE` in its first
  sentence and dates a different change in its last, and the one on
  `TestAFrameLineAsWideAsTheConsole` reads its widths off a real console at a
  version without counting characters at all. Both are the shape from a
  distance and neither is a claim, so both are left alone. A line of nothing
  but `#` ends a paragraph rather than joining the two either side of it,
  the suite ending most of its paragraphs without a full stop, and a comment
  with code in front of it stands alone and joins nothing - the four that
  label the tree-drawing constants from the end of their own lines would
  otherwise be read as the closing lines of the block above them, which
  introduces the constants rather than labelling any one of them
- **The entries here are read as statements rather than as lines.** One
  bullet or one paragraph, its wrapped lines joined back into a line, ending
  at the next bullet, the next blank line or the next heading. The file wraps
  at the width it is read to, so a constant and its count are as likely to
  straddle a break as not, and the two have to stand within 120 characters of
  each other inside one statement to read as the same claim - the two ends of
  a long bullet say nothing about each other

### Fixed

- **A test comment credited the wrong version with the quest line's
  shortening.** Found reviewing `1.0.0a12` after it was tagged. The class
  comment on `TestTheGuideAnswerLeavesTheFrameAlone` named `1.0.0a7` as where
  `QUEST_CONTROLS_LINE` lost the word "Press" to reach 79 characters, which is
  the 1.0.0a6 change - 1.0.0a7 is where `CONTROLS_LINE` went from 66
  characters to 60, and its entry says as much in as many words. A reader sent
  to 1.0.0a7 for the precedent the guide's answer follows found the plain
  line's change instead. The comment now names 1.0.0a6 and says "the quest
  controls line", the two being the same claim from either side.
  `KNOWN_BUGS.md` and the `1.0.0a12` entry had the pairing right already, so
  the comment was the one place the repository disagreed with itself about it
- **The sentence introducing the quest API table read as the tail of the
  paragraph above it.** Found reviewing `1.0.0a12` after it was tagged.
  Markdown joins consecutive lines into one paragraph, and `docs/library.md`
  had no blank line between the note on which lines of the foot wrap and
  "`place_quest` is the call behind quest mode's entry, and `Quest` is the
  inventory the player fills:", so the line that says what the table below
  it holds was published as the last clause of a paragraph about wrapping.
  The missing break predates `1.0.0a12`: the paragraph on the guide's answer
  added there landed above it rather than causing it, and only moved which
  text the table's own introduction was joined to

## [1.0.0a12] - 2026-10-31

The guide's answer held to the length of the line it is written over, and
taken down by the end of the game.

Both are what six seconds of reading time exposed. 1.0.0a11 gave the answer
long enough to be read, and both of these had been there all along at a
length nobody could catch: a 0.56 second flicker became a sentence a player
sits and looks at. The first is the fourth round of the wrapped-foot family -
a line of the play screen's foot whose rows nothing counted - and the second
is a sentence about an errand outliving the errand, and the game.

**The answer took the controls line's row but not its row count.**
`GUIDE_LINE` said of itself that asking a question "never changes the height
of the frame". The quest controls line is 79 characters and the answer about
a box was 104, so on a console narrow enough to break the answer further the
frame stood a row taller while it was up, and `fit_frame` paid for that row
out of the maze. `fit_to_terminal` reserves rows for the lines it is handed
and is handed the controls line, never the answer. Read off a real Windows
console at seed 2024, `--mode quest`, pressing `n`: at 80 columns the maze
went from 19 rows to 18, the `end` marker read `end 1 row below`, and 6.1
seconds later both came back. 57 of the widths from 15 to 200 columns did the
same, the bands 39 to 51 and 79 to 103 among them, which hold 44, 80 and 100.

**And the answer was still up when the game was over.** No ending cleared
`quest_message`, so `print_ending` redrew the frame with the guide still
naming the box on the row the keys belong on - under a summary for a quest
the player had just quit. That foot is 2 rows at 80 columns against the
controls line's 1, so the ending gave up a maze row for it as well.

### Fixed

- **The guide's answer cost the maze a row for as long as it was up.** Every
  answer is now written to fit inside `QUEST_CONTROLS_LINE`'s 79 characters -
  the box wording is 73, 74 once the item number reaches two digits - so
  there is no console on which the sentence needs a row the controls line did
  not already have. Shortening the wording is what the controls line's own
  wrap was fixed with in 1.0.0a7, and it is the reading that costs no maze
  row anywhere: reserving against the taller of the two lines would have been
  correct at every width too, and would have left a quest maze permanently a
  row shorter than a plain one at 80 columns, which is the asymmetry that
  work removed. The reword is fixed with it - the door wording was 68
  characters against the box's 104, so finding the box gave the maze row back
  halfway through the answer, and both wordings are now inside the controls
  line
- **An ending drew the guide's answer on the row the keys belong on.**
  `print_ending` takes the answer down before it redraws the frame, which is
  the one place a quit, the exit and the chaser all print through, so a
  summary is printed under the keys whatever is left of the six seconds. A
  game that is over has no errand left for a sentence to be about
- **A step that finished the errand drew the sentence saying it had not.**
  `play` aged the answer before the key was dispatched and not after, so the
  move that opened the door the answer pointed at drew one more frame reading
  `you are carrying item 1, and it opens the door ahead` with the door open
  behind it. The answer is aged on both sides of the key now. The call before
  it stays where it is rather than moving down: the turn nothing was pressed
  on returns from its own branch without reaching anything below, and the two
  hint keys draw a frame from inside their own handler
- **The note and `docs/playing.md` both named one width where the padded
  break still parts a field, and there are two.** Found reviewing `1.0.0a11`
  after it was tagged. A run of spaces early enough in the row to cost it a
  row is passed over at 17 columns and at 18, which is the set the sweep over
  `wrap_on_spaces` pins and what the entry below says in its own opening,
  where `moves` is parted from its count at 17 and 18, before the `Fixed`
  note called 17 the only one. The figure is now 17 and 18 in both places

### Added

- `MazeGame.clear_guide_answer`, the one method the ageing and the ending
  both take the answer down with, so the reading it was given at and the
  errand it was given about always come down with the sentence rather than
  being left for a later turn to age an answer that is no longer up

### Changed

- `Quest.task` records why its wordings are the length they are, and
  `GUIDE_LINE`'s comment no longer claims the height of the frame is safe
  without saying what keeps it so. Taking a line's row is not the same as
  taking its row count, and that distinction is the whole of both faults
- `TestTheGuideAnswerLeavesTheFrameAlone` sweeps 15 to 200 columns rather
  than the five widths a console is usually set to, since one width inside a
  band is as good as the band: no answer longer than the line it replaces, no
  answer needing a row the controls line did not, the reword leaving the
  sentence on the row it was on, and the end-to-end one - a maze carved by
  `fit_to_terminal` for a quest console still fitting that console when the
  controls line's row carries the answer instead. The last is what would
  catch a future wording change reopening this, and it fails at 81 of the
  swept widths with the old wording restored
- The tables in `TestFrameHeight` and the console the padding in
  `TestWrapOnSpaces` is measured on both read off `guide_answers`, a helper
  that walks a real quest through its three states, rather than off a copy of
  the sentence. The copies are how those tables came to describe a 104
  character answer the game had stopped saying, and `TestWrapOnSpaces` came
  down from a 100 column console to a 60 column one with the wording: there
  is no longer a width wide enough for the controls line and too narrow for
  the answer, which is the point of the fix
- `docs/modes.md` and `docs/playing.md` record that every answer is written
  to fit inside the controls line it replaces and why, that the reword
  happens on the row the sentence is already on, and that the end of the game
  takes the answer down. `docs/library.md` names the answer as the third line
  of the foot that can wrap and says why `fit_to_terminal` is handed two
  lines rather than three. `KNOWN_BUGS.md` carries both faults as the console
  readings they were found on
