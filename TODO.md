# TODO

Planned work for py_maze, a command-line maze generator and game. Items are
grouped into themed roadmap sections below; the items to work on next are
listed under `## Current`, up to the number this folder's
`.claude/constants.md` allows. Completed items are archived automatically
into a `## Complete` section at the bottom of this file.

## Current

- [ ] Draw how close the chaser is on the status line, so standing still
  has a cost a player can read rather than one they only find out about
  - `Chaser.step` already solves the whole route from itself to the player
    and keeps only `path[1]`, so the gap is `len(path) - 1` of a search the
    mode is paying for already
  - `status_line` names a tally only when the mode has one, the way it
    names `items 2/3` for a quest, so a plain game's line is unchanged
  - It is drawn only once the chase has begun, as `CHASER_MARKER` is, so
    the maze reads as the plain game until something is following
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Chase Mode
- [ ] Add a `--chase-sight` option bounding how far the chaser can see, so
  a chase can be broken rather than only outrun: out of sight it walks to
  the cell it last saw the player on
  - The gap the search already measures is what decides it, so a player
    more steps away than the option allows is out of sight and the mode
    needs no second search and no line of sight across walls
  - It reads its number through `chase_setting` as `--chase-point` and
    `--chase-speed` do, so the range holds wherever the number came from
    rather than only off the command line
  - The default leaves the chaser seeing the whole maze, so a run that does
    not pass it plays exactly as chase mode plays today
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Chase Mode
- [ ] Say when the chase begins rather than letting the chaser appear
  unannounced, so the one moment the mode turns on is a moment the player
  is told about
  - `Chaser.start` is the single place that knows the chase has just begun,
    and it already answers once: `started` is set there and never cleared
  - The line takes the controls line's own row for `GUIDE_SECONDS`, as
    `GUIDE_LINE` does for the guide's answer - it is a sentence too, and
    read at the same speed - so announcing the chase never changes the
    height of the frame
  - It is drawn into the frame rather than printed under it: the chase is
    beginning rather than ending, so `MazeGame.ending` is not involved
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Chase Mode
- [ ] Say which item a shut door wants when the step onto it is refused,
  so walking into a door reads differently from walking into a wall
  - `Quest.unlock` already knows the item and already answers False
    without saying anything, which `MazeGame.move_player` turns into a
    step that counts no move
  - The answer takes the controls line's own row for `GUIDE_SECONDS`, as
    the guide's answer does through `GUIDE_LINE` - it is a sentence too,
    and read at the same speed - so the frame keeps its height and the
    refusal still costs no move
  - A door already opened and an ordinary wall both stay silent, so the
    line is only ever drawn for the one refusal a player cannot see the
    reason for
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Quest Mode
- [ ] Report the chase on the end-of-game summary: the steps the chaser
  took and the share of the maze it started at, so a run that was followed
  says how hard it was rather than only how it ended
  - `Chaser.moves` is counted on every step that moved the chaser and is
    read nowhere but the suite, which is the summary the comment beside it
    was kept for
  - `summary_lines` already carries a line only for a mode that has one -
    `Items` for a quest, `Outcome` for a chase - so the chase tallies go in
    beside them rather than onto a screen of their own
  - A plain game carries neither, exactly as a maze with no pickups carries
    no collectible tally
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Chase Mode
- [ ] Report a quest laid with fewer stages than `--quest-stages` asked
  for, so a maze with nowhere left to hide a box says so rather than being
  played as a shorter quest nobody chose
  - `place_quest` already drops the door it could not hide a box for and
    every door after it, and `Quest.stages` counts what it did lay, so the
    two numbers to compare are both in hand
  - `notice` is how a run says what it carried on past, as `--chase-point`
    already uses it for a value it could not read, and standard error
    keeps a quiet run's output the maze and nothing else
  - A quest that fitted says nothing, and `docs/modes.md` gains the
    sentence saying what a small maze does with a long chain
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Quest Mode
- [ ] Check that a door shuts something before it is laid, so a quest
  carved with `--braid` is either a quest or reported as not one
  - `reachable` is the flood fill that answers it: a door whose cell, held
    shut, still leaves the exit in the set it returns is a door with a way
    round it, and the maze has a second route through
  - `door_cells` picks its cells off the route alone, which holds for a
    carved maze having one route between any two cells and stops holding
    once `--braid` has opened a dead end
  - The combination stays legal, as `docs/modes.md` says it is: what
    changes is that the run says the chain gates nothing rather than
    leaving a player to find that out at the first door
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Quest Mode
- [ ] Draw a door whose item is being carried differently from one whose
  item is still in its box, so a player can see which door is theirs to
  open rather than counting the stages off the tally
  - `Quest.closed_doors` hands every shut door over as one set and
    `Quest.carried` already says which items are in hand, so the split is
    a second set rather than a second reading of the maze
  - `quest_overlay` takes the doors, the boxes and the guide in the order
    they are drawn, so a fourth marker beside `DOOR_MARKER`, `BOX_MARKER`
    and `GUIDE_MARKER` is an entry in the same list
  - The new marker is refused by a picture exactly as the other three are,
    and `docs/modes.md` tables it with them
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Quest Mode
- [ ] Say in `.claude/constants.md` that the override branch's flag promotion
  is correct and unexercised here, so the next reader of that block does not
  raise it a fourth time
  - **Issue**: under `## Code Review Conditions` `->` `### Initial Prompt`,
    the override branch's **On complete** splits on whether a deferred review
    name is on disk. Its *either flag is there* half has never been observed
    running in this repository, and the reason is the turn cycle rather than
    the rule: an override turn ends by writing a fresh
    `.claude/code-review.skipped`, so its reviewer stands down and queues
    nothing; the turn after finds that name, takes the `Else` branch, promotes
    it and exits without touching the queue; the reviewer answers the promoted
    request and deletes it; so the override turn that reviewer queues always
    arrives with no review name on disk. The pair needs an override header to
    survive its own turn, which happens only on a partially applied override
    run or behind a paused override item. Two checks have now been written
    to wait for it: `Deferred GUI Test 2`'s agent note from 10-09-26, which
    was retired on 11-24-26 after 46 days and 42 observed lines, and the
    found issue that retirement raised, worked on 11-25-26 by re-aiming the
    live check at the invariant the cycle does produce - a deferred name
    written, found unchanged, promoted, and gone the turn after
  - **Goal**: `.claude/constants.md` is the user's file and no run edits it,
    so this item cannot write the note itself. One sentence under the override
    branch's **On complete** is what it asks for: that the *either flag is
    there* half is correct and unexercised here, that an override header
    surviving its own turn is what would exercise it, and that the invariant
    is watched in `.claude/agent-note.md` instead. Working this item is one
    read of `.claude/constants.md`: check it off either way, and say in the
    run's output whether that branch now carries the sentence, so the operator
    hears about this once per raising rather than once per run
  - From: Documentation and Chores

### UI/UX Override - the heading anchors and the search on the live site

#### Resolve Issues

- [ ] Anchor Landing 1
  - **Issue**: every route to a heading anchor leaves the heading itself
    hidden behind the fixed header, so the reader who asked for a section
    lands on prose beginning mid-sentence with that heading nowhere on
    screen. `.header` is `position: fixed` with
    `height: var(--header-height)` (`docs/assets/css/site.css:48,123-130`,
    56px), and neither `scroll-margin-top` nor `scroll-padding-top` appears
    anywhere in the 912-line stylesheet, so the browser puts the target at
    viewport top `0` and the bar covers it. Measured on the deployed site at
    1280px with Playwright: the `h2` is 40px tall and the header's bottom
    edge is at 56px, so the heading is covered whole and 16px of what
    follows it with it, and `document.elementFromPoint` at the heading's own
    top-left corner returns `HEADER.header` rather than the heading.
    Confirmed on all three routes this turn added - a `.heading-link`
    clicked in the page (`options.html#game-modes`), a contents-panel entry
    (`options.html#drawing-styles`) and a search result
    (`playing.html#quest-mode`) - and on a URL pasted into a fresh tab
    (`options.html#difficulty-presets`), at 1280px, 1100px and 390px alike.
    The ids and the fixed header are both older work; what this turn changed
    is that following an anchor is now the ordinary way to read the site
    rather than something only a reader who guessed the fragment ever did
  - **Goal**: give the anchor targets a scroll offset the header's own
    height drives rather than a repeated `56px` -
    `scroll-margin-top: calc(var(--header-height) + var(--space-3))` on the
    `h2[id], h3[id], h4[id]` inside `.page` - so the offset moves with
    `--header-height` if that ever changes. Pin it in the suite beside the
    other stylesheet checks: a test that reads `docs/assets/css/site.css`
    and asserts that, `.header` being `position: fixed`, the heading targets
    carry a `scroll-margin-top` resolving to at least the header's height,
    which fails today and passes on the fix
  - From: The Documentation Site

#### Found Issues

- [ ] The search field is offered before the index is known to be readable
  - **Issue**: `docs/assets/js/site.js` sets `search.hidden = false` as soon
    as it has the field, the results element and a resolvable `data-index`,
    which is before anything is fetched - the index is only read on the
    first focus or keystroke. Its own comment one line above says the field
    "is revealed last, once there is something behind it to answer with",
    and the 12-28-26 request asked that the form stay hidden if the index
    404s "rather than offering a search that cannot answer", so the code
    does not do what either of them says. Verified against the deployed site
    with the index route fulfilled as a 404: the form is visible
    (`form.search.hidden === false`), it accepts `quest`, and it answers
    "The search index could not be read." with no results. The live index
    serves 200 and the search itself is correct - three results at
    `modes.html#quest-mode`, `options.html#quest-mode` and
    `playing.html#quest-mode` - so this is the failure path only, and no
    reader meets it while the build keeps writing the file
  - **Goal**: move the reveal to where the index arrives. Leave
    `search.hidden` alone at startup, set it to `false` in the `.then` that
    assigns `index`, and read the index once on load rather than on first
    focus, since a field nobody can see cannot be focused to trigger the
    fetch. The `catch` then leaves the form hidden and the status message
    for a reader who never sees it can go. Worth a suite check that the
    script sets `hidden` only after the fetch resolves
  - From: UI/UX Override - the heading anchors and the search on the live site
- [ ] The drawer stays open over a search result that lands on the page
  being read
  - **Issue**: the layout ships the search form inside
    `<nav class="menu" id="menu">`, so every `.search-result` the script
    builds (`docs/assets/js/site.js:392`) is a link inside the drawer. The
    handler that closes the drawer on the way out of it matches
    `.menu-link` alone (`docs/assets/js/site.js:126-131`), whose own
    comment says a link followed from inside the drawer "leaves it open
    behind the new page", so a search result is the one link in there that
    does not close it. A result pointing at another page reloads and the
    drawer goes with the page, which is why this is invisible most of the
    time; a result pointing at the page being read is a same-document
    fragment, nothing reloads, and `.menu.is-open` and the veil at
    `inset: var(--header-height) 0 0 0` stay over the section the reader
    was just sent to. The state is reachable from the index the site
    publishes now: `quest` matches `options.html#quest-mode` for a reader
    already on the options page, and `modes.html#quest-mode` and
    `modes.html#saving-a-quest` for one on the modes page. Narrow screens
    only - the drawer exists below 900px
  - **Goal**: close the drawer for a search result as well, which is one
    selector: `event.target.closest('.menu-link, .search-result')`. Check
    it the way the 12-28-26 turn checked the rest of the script, by driving
    the handler against the DOM stub rather than by reading the file, since
    a text assertion would pass on a selector that matches nothing. The
    same stub is wanted for the reveal item above, so the two are worth
    doing in one pass
  - From: UI/UX Override - the heading anchors and the search on the live site
- [ ] `heading_anchor` drops the letters kramdown keeps, and says it does
  not
  - **Issue**: `docs/_build/search_index.py:72` keeps
    `[^a-z0-9_\-\s]`, so every letter outside ASCII is dropped from an
    anchor. kramdown's GFM parser keeps them: its `generate_gfm_header_id`
    strips `NON_WORD_RE = /[^\p{Word}\- \t]/`, and `\p{Word}` is every
    Unicode letter. Run against the gem's own rule, a heading
    `## Café au lait` is `café-au-lait` on the built page and
    `caf-au-lait` here, and `## Naïve carving` is `naïve-carving` against
    `nave-carving`. Nothing is broken today - no page carries a non-ASCII
    heading - but the moment one does, its index entry and every link to
    it land on the page top with no anchor, and **the suite cannot report
    it**: `TestEveryLinkOnTheSiteLands.anchors` is built from this same
    function, so both sides of the check agree with each other and
    disagree with the build. The docstring is what makes that easy to
    trust - it says the reading "is GitHub's own reading of a heading too",
    which for these headings it is not
  - **Goal**: keep what `\p{Word}` keeps, which in Python is `\w`:
    `re.sub(r'[^\w\s-]', '', heading.lower())`, `\w` on a `str` pattern
    being Unicode-aware already. Say in the docstring which characters are
    kept rather than claiming parity with GitHub, since Python's `\w` and
    Ruby's `\p{Word}` part company on a bare combining mark. Then prove it
    against the build rather than against itself: give one page a heading
    carrying a letter outside ASCII and read the published `id` back, which
    is the only check here that is not circular
  - From: UI/UX Override - the heading anchors and the search on the live site
- [ ] The line the contents threshold is justified by is no longer true
  - **Issue**: the comment over `SITE_TOC_MIN_LINES` in `test_py_maze.py`
    (lines 116-121) says "the ten pages over it carry four sections apiece
    or more, and the longest page under it is 130 lines with no heading in
    it at all". The first half holds. The second described
    `docs/saving.md`, and the same turn that wrote the comment added
    `docs/examples.md`, which is 190 lines with three level 2 headings - so
    the longest page under the threshold is now 10 lines under it, not 70,
    and it has sections to list. A reader checking whether 200 is still the
    right number is told there is a 70-line gap where there is a 10-line
    one
  - **Goal**: decide the number first and write the comment to match,
    rather than the other way round: either `examples.md` is long enough to
    want a panel, in which case the threshold moves under 190 and the page
    gains `toc: true`, or it is not, in which case say why a 190-line page
    with three sections is still found by the menu's one entry. Either way
    the sentence should name the page it is actually describing, so the
    next page added does not quietly falsify it again
  - From: UI/UX Override - the heading anchors and the search on the live site

## Fixes and Hardening

Bug fixes and robustness improvements to the existing game. Completing an
item here advances the version counter by one, and the changelog entry says
the change fixed a fault without touching an interface.

No items are currently queued in this section.

## Project Infrastructure

Tooling, packaging, and documentation groundwork. Completing an item here
advances the version counter by one, and the changelog entry says the change
was groundwork rather than anything a player sees.

No items are currently queued in this section.

## Gameplay Enhancements

New player-facing features from the README's future-enhancements list.
Completing an item here advances the version counter by one, and the
changelog entry says the change added a feature with the current behaviour
unchanged.

- [ ] Add more than one player character to choose between, so the marker
  walking the maze is not always `o`
- [ ] Add obstacles that block or slow the way through, scattered like the
  collectibles are and reported in the end-of-game summary

### New Game Modes

Ways of playing a maze that are not the plain walk from the entrance to the
exit. Each mode is the game that is already there played differently: the
same grid, the same solver, the same renderer and the same key loop, with a
bare run naming no mode playing exactly as it does today. Completing an item
here advances the version counter by one, and the changelog entry says the
change added a mode with the current behaviour unchanged.

No items are currently queued in this section.

### Existing Game Modes Improvements

Chase mode and quest mode are built and shipped, and this is where each
one is sharpened rather than replaced: what the screen says while a mode
is played, and what it reports when the run is over. Completing an item
here advances the version counter by one, and the changelog entry says
the change improved an existing mode with every other mode unchanged.

#### Chase Mode

The plain walk with something behind it: a `Chaser` waits on the entrance
until the player has walked the share of the route `--chase-point` names,
then steps after them at one of the `CHASE_SPEEDS` presets. An item here
changes what a player is told about the chase, or what the chaser knows.
All four of them were queued into `## Current` on 12-28-26, so the section
stands empty until one of them comes back or a new one is written.

#### Quest Mode

The same maze with the way on shut: `place_quest` spaces `--quest-stages`
doors along the route, hides what opens each one in a box behind the door
before it, and puts a guide inside the entrance. An item here is about
what a player is told of the chain, and about a chain that holds. All four
of them were queued into `## Current` on 12-28-26, so the section stands
empty until one of them comes back or a new one is written.

### Further Game Modes

Modes proposed but not yet specified, held apart from the two above so that
"queued and worked out" does not read the same as "an idea worth having".
Each is the game that is already there under a different rule, reachable
through the same `--mode` option and playable with the same keys, and each
names what it reuses so none of them is a second engine. An item here is
worked up into its own items before it is built. Completing one advances the
version counter by one, and the changelog entry says the change added a mode
with the current behaviour unchanged.

- [ ] Add a time attack mode: the run is against a clock rather than
  against the maze, and the clock running out ends it the way the exit does
  - The timer and the move counter are already drawn on the status line and
    already summarized on the win screen, so what is new is a limit to count
    down to and a second way for the run to end
  - The limit is read off the maze rather than fixed, the solution length
    the breadth-first solver already computes being what a fair one is
    measured from, with an option overruling it as `--chase-point` overrules
    its own reasonable point
  - The summary says which of the two happened, as chase mode's does
- [ ] Add a fog of war mode: only the cells within a few steps of the player
  are drawn, so the maze is walked rather than read
  - `maze_lines` draws every cell it is given, so the mode is a filter on
    what it is handed rather than a second renderer
  - The distance is counted through the maze rather than across it, so a
    wall between two cells hides what is behind it and the solver's own
    breadth-first walk is what measures it
  - Cells already visited stay drawn, so the mode reveals a map rather than
    forgetting one, and `--solve` and the hint are refused rather than
    quietly defeating it
- [ ] Add a collect-all mode: the exit stays shut until every collectible
  has been picked up, so the pickups are the game rather than a tally
  - Collectibles, the tally and the end-of-game summary all exist; what is
    new is the exit refusing to open and saying why
  - The shut exit is drawn with its own marker until the last pickup is
    taken, so a player can see the rule rather than being told it once
  - `place_collectibles` already picks open cells, so every maze it makes is
    winnable in this mode without a second check
- [ ] Add a memory mode: the maze is drawn in full for a few seconds, then
  hidden, and the player walks it from what they remember
  - It is fog of war with the fog arriving late rather than a mode of its
    own, so it is built on whatever that one leaves behind
  - How long the maze is shown is read off its size, with an option
    overruling it, and the countdown is drawn on the status line
  - A wall walked into is reported rather than silently refused, that being
    the only feedback a player has once the drawing is gone
- [ ] Add an endless mode: finishing a maze carves the next one instead of
  ending the run, with the score carried across
  - Each maze is seeded from the one before it, so a whole run is repeatable
    from the seed of its first maze and can be reported as one number
  - The size, or the algorithm, or the braiding steps up as the run goes on,
    so the tenth maze is not the first one again
  - The summary counts the mazes finished, the moves and the pickups across
    the whole run rather than the last maze of it
- [ ] Add a ghost mode: a run recorded to a file is replayed beside the
  player, so a maze can be raced against an earlier attempt
  - The recording is the moves and the times they were made at, written the
    way a save file is written and refused the way one is, so it is a format
    another tool can produce
  - The ghost is drawn with its own marker and walks into nothing, its route
    having already been walked
  - It is the same maze or it is refused: the recording carries the seed and
    the grid it was made on, and a mismatch is reported rather than replayed
    over the wrong maze

## Maze Solver and Visualization

Algorithmic features around solving and displaying mazes. Completing an item
here advances the version counter by one, and the changelog entry says the
change added a feature with the current behaviour unchanged.

No items are currently queued in this section.

## Library Packaging and Public API

Turning the flat module into an importable package with a documented
surface. `python py_maze.py` gives way to `python -m py_maze`, so completing
an item here advances the version counter by one, and the changelog entry
says the change breaks the way py_maze is run or imported.

No items are currently queued in this section.

## Generation Algorithms

More than one way to carve a maze, selectable from the command line. New
options with the current behaviour unchanged, so completing an item here
advances the version counter by one and the changelog entry says the change
added an option.

No items are currently queued in this section.

## Machine-Readable Output and Interop

Letting another program call py_maze and read what comes back, with no
dependencies and no network service. New options with the current output
unchanged, so completing an item here advances the version counter by one and
the changelog entry says the change added an option.

No items are currently queued in this section.

## UI/UX and Screen Drawing

How the game looks while it is being played: the redraw, the status line and
everything a player watches move. Verifying an item here means watching the
screen rather than reading a test, and completing one advances the version
counter by one, with the changelog entry saying the change fixed how the
screen draws without touching an interface.

- [ ] Pin the partial redraw against a real Windows console, not against the
  suite's own `TerminalScreen`, so the model and the thing it models are
  checked against each other rather than the model being trusted alone
  - The verification of the 2.2.6 redraw fix drove a console allocated with
    `AllocConsole`, sized to exactly 100x28 with `SetConsoleScreenBufferSize`
    and `SetConsoleWindowInfo`, spawned the game into it with `CONIN$` and
    `CONOUT$` as its streams, pushed keys in as `KEY_EVENT` records through
    `WriteConsoleInputW`, and read the screen back with
    `ReadConsoleOutputCharacterW`. It passed on the fix and failed on the
    code before it, at 28 rows and at 24
  - What it would assert, on a console the frame fills exactly: `start` on
    row 1 and the controls line on the bottom row; exactly one `start`, one
    `end`, one status line and one controls line on screen; exactly one `o`
    on the maze; no `?` left once a hint has gone; and at most two maze
    cells differing between consecutive frames, which is all a step can
    account for
  - It cannot go into `test_py_maze.py` as it stands: that file is 574
    stdlib-only tests running in under a second on ubuntu, windows and macos
    across four Python versions, and this is Win32-only, takes about half a
    minute per size and allocates a console window. It needs either a
    `skipUnless` guard and an opt-in environment variable, or a second
    suite of its own that CI runs on the windows leg only
  - Reading the console back is only half of it, and the 2.3.0 verification
    had to add the other half. A repaint that writes the same characters
    over the same characters leaves a screen indistinguishable from one
    nothing touched, so a screen readback cannot tell a loop that draws once
    a second from one that draws four times a second - which is exactly what
    the timed redraw has to be held to. What decides it is watching the
    writes rather than the screen: run the game under a launcher that wraps
    `sys.stdout` in a passthrough journalling every write with its time,
    leaving `fileno` and `isatty` answering for the console handle so
    `ansi_enabled` still sees a terminal and `sys.__stdout__` still measures
    the real console. Then a write can be read as the rows it addressed, and
    "an idle second wrote the status line and nothing else" becomes an
    assertion. A pseudoconsole cannot stand in for this: ConPTY keeps its
    own screen buffer and emits its own repaints, so it would report the
    wasteful redraw as no output at all
  - The 2.4.0 verification added the event that separates this from anything
    the suite can model: the console is resized while the game is running on
    it. That is `SetConsoleWindowInfo` in, `SetConsoleScreenBufferSize`, then
    `SetConsoleWindowInfo` back out, so a resize is three calls and the game
    can measure the console part way through them; nothing may be asserted
    until the resize has settled and a frame has been drawn on the size that
    was asked for. What it would assert, at 22, 8 and 3 rows and back up to
    28: the controls line whole and alone on the bottom row with the spacer,
    the tally and `end` on the three above it, exactly one `o` on the maze
    rows however few of them there are, no row holding two of the frame's
    lines run together, and no row painted past the last one - the last of
    which is a claim about writes rather than about the screen, since a row
    addressed past the bottom is clamped onto the bottom
  - A route pushed into the console on a timer loses keypresses, and loses
    them silently: 59 keys sent at 0.16s intervals left the player on maze
    row 11 of 23, and the screen afterwards is a perfectly good screen of
    the wrong position. A walk has to wait for the move tally to count each
    step before sending the next, which matters most for the scenario that
    needs the player standing below the fold
  - The driver, its tap and its checker were left at `.tmp/ui-ux/` on the
    machine that ran the verification, and the runs are written up in the
    UI/UX agent's log under 09.07.2026, 09.08.2026 and 09.09.2026
- [ ] Pin both POSIX key readers against a real terminal rather than against
  the suite's `FakeStdin`, so the buffering the 2.4.0 fix reasons about is
  measured on the thing it reasons about
  - 2.4.0 moved `read_key_posix`, `read_key_timed_posix` and `read_response`
    onto the descriptor `select` polls, because reading through `sys.stdin`
    left a second key typed inside one tick in a wrapper the wait cannot
    see. The fault was measured on a pipe and the fix is measured against a
    `FakeStdin` that chunks the way a wrapper does; no POSIX console has
    been driven, the machine that found it and fixed it being Windows
  - What it would assert, on a pseudoterminal opened with `pty.openpty` and
    the child running the game: two movement keys written to the master
    inside one tick move the player twice; a key held down and repeated is
    read press by press; an arrow key written as its three characters is one
    move rather than three; and the terminal is left out of raw mode when
    the run ends, however it ended
  - It cannot go into `test_py_maze.py` as it stands, for the reason the
    Windows item above gives: `pty` is POSIX-only and the suite runs on
    ubuntu, windows and macos. It wants the same `skipUnless` guard and
    opt-in variable, or the second suite that item proposes, with the
    windows leg running one and the ubuntu and macos legs the other

## Runtime and Portability Fixes

Faults found while evaluating the finished project, none of which change an
interface. Completing an item here advances the version counter by one, and
the changelog entry says the change fixed a fault without touching an
interface.

No items are currently queued in this section.

## Maze Analysis and Statistics

Reading a maze rather than carving or solving one: what shape it turned out
to be, how hard it is likely to play, and how two mazes compare. Everything
here is measured from a grid that already exists, so it works the same on a
generated maze and on one read out of a file. New options with the current
output unchanged, so completing an item here advances the version counter by
one and the changelog entry says the change added an option.

No items are currently queued in this section.

## Rendering Styles and Character Sets

What a maze is drawn with, as opposed to when the screen is redrawn.
`--style` picks between three styles built out of one `MazeStyle` object,
which now carries every marker a picture is made of - a mode's own four
included - and says in a JSON document which of them a run drew with.
`--wall-char` and `--open-char` draw the picture a run writes as well as
the one it reads, a pair this maze could not be read back from is refused,
and what the legacy stdio writer's code page is is measured on the Windows
runner rather than quoted in prose - the last three items of this section,
finished on 12-24-26, so it stands empty until a new one is written. Two of
the three came back as defects and were resolved on 12-26-26: the refusal
did not reach the format's own pair, which lost a row of nothing but open
cells under the save header, and the Windows reading asserted one of the
two code pages the writer names rather than the pair.
New options with the current output unchanged, so completing an item here
advances the version counter by one and the changelog entry says the change
added an option.

## The Documentation Site

The site in `docs/`, now that it exists: the pages it is still missing, the
ways it can be read better, and the checks that keep it honest. None of
these move the version. All ten of them were queued into `## Current` on
12-24-26 and worked on 12-28-26, so the section stands empty until one of
them comes back as a defect or a new one is written.

## Documentation and Chores

Files the project is expected to carry and the prose the library half needs.
None of these move the version. The one item it held was queued into
`## Current` on 12-28-26, so the section stands empty until it comes back or
a new one is written.

## Complete

<details>
<summary>Show Details</summary>

- [x] Create `CHANGELOG.md` recording the existing 1.0.0 release as the
  baseline entry, following the Keep a Changelog format
  - From: Project Infrastructure
- [x] Fix the README usage example: argparse reserves `-h` for help, so
  `python py_maze.py -w 20 -h 30` fails; document the real short flag
  (`-H`) or rename the height option
  - From: Fixes and Hardening
- [x] Validate `--width` and `--height` arguments: reject values less
  than 2 with a clear error message instead of generating a degenerate
  or crashing maze
  - From: Fixes and Hardening
- [x] Fix the Windows input loop: sleep briefly when `msvcrt.kbhit()`
  reports no key (currently a 100% CPU busy-wait) and handle the
  `b'\x00'` arrow-key prefix in addition to `b'\xe0'`
  - From: Fixes and Hardening
- [x] Add unit tests covering `MazeGenerator` (solvability, dimensions,
  entrance and exit placement) and `MazeGame` (movement, wall
  collision, win detection)
  - From: Project Infrastructure
- [x] Add a `.gitignore` for Python artifacts (`__pycache__/`,
  `*.egg-info/`, `build/`, `dist/`)
  - From: Project Infrastructure
- [x] Handle Ctrl+C cleanly during gameplay: restore the terminal state
  on POSIX and exit with a goodbye message instead of a traceback
  - From: Fixes and Hardening
- [x] Cap maze dimensions to the current terminal size (or warn when
  the maze will not fit) so large `--width`/`--height` values do not
  produce an unreadable render
  - From: Fixes and Hardening
- [x] Migrate packaging from `setup.py` to `pyproject.toml` with a
  single-sourced version so the manifest can be updated in one place
  - From: Project Infrastructure
- [x] Replace placeholder author metadata in `setup.py` with real
  project metadata and add a `--version` flag to the CLI wired to the
  package version
  - From: Fixes and Hardening
- [x] Add a `--seed` option so the same maze can be regenerated
  deterministically
  - From: Gameplay Enhancements
- [x] Add difficulty levels (easy, normal, hard) that map to preset
  maze sizes selectable from the command line
  - From: Gameplay Enhancements
- [x] Implement a maze solver (breadth-first search) that can print the
  solution path overlaid on the maze via a `--solve` flag
  - From: Maze Solver and Visualization
- [x] Add an in-game hint command that briefly highlights the next step
  along the solution path
  - From: Maze Solver and Visualization
- [x] Add an animated solver visualization mode that steps through the
  search frontier in the terminal
  - From: Maze Solver and Visualization
- [x] Add a timer and move counter displayed during play and summarized
  on the win screen
  - From: Gameplay Enhancements
- [x] Add collectibles scattered on the path that are tallied in the
  end-of-game summary
  - From: Gameplay Enhancements
- [x] Add a save/load feature: write the current maze to a file and
  replay a saved maze via a `--load <file>` option
  - From: Gameplay Enhancements
- [x] Split `py_maze.py` into a `py_maze/` package - grid helpers,
  generation, solving, rendering, save files, the game and the command line
  each in their own module - with `__init__.py` re-exporting the public names
  so `import py_maze` and the `py_maze` console script keep working
  - From: Library Packaging and Public API
- [x] Move the `msvcrt`, `tty` and `termios` imports into the module that
  reads keys, so importing the generator or the solver no longer pulls in
  terminal machinery
  - From: Library Packaging and Public API
- [x] Add `__all__` and a docstring to every public function and class, so
  `help(py_maze.solve_maze)` and any generated reference describe the
  surface. Internal helpers keep the existing comment style
  - From: Library Packaging and Public API
- [x] Add `__main__.py` so a source checkout runs with `python -m py_maze`,
  and point `py_maze.bat` and `py_maze.sh` at it
  - From: Library Packaging and Public API
- [x] Keep the grid - a list of rows of booleans, `True` for a wall - as the
  documented interchange type, and add the round-trip tests that pin it, so
  the package can be reorganized later without moving the format
  - From: Library Packaging and Public API
- [x] Clear the screen with an ANSI escape sequence rather than
  `os.system('cls')` or `os.system('clear')`, falling back to the current
  call where the escape is not honoured, so `--animate` stops spawning a
  shell for every frame
  - From: Runtime and Portability Fixes
- [x] Redraw the play screen without the flicker a player sees on every move:
  `render` blanks the whole terminal and then writes the maze, the status
  line and the key legend a line at a time, so the screen stands empty
  between the clear and the last row. Home the cursor instead of clearing,
  and write the frame in a single call
  - From: Runtime and Portability Fixes
- [x] Read a single keypress at the "would you like to play" prompt on POSIX
  as `read_response` already does on Windows: it sets no raw mode, so
  `sys.stdin.read(1)` waits for Enter and leaves the rest of the line in the
  buffer, contrary to what the function says it does
  - From: Runtime and Portability Fixes
- [x] Print the win banner without the emoji when the output encoding cannot
  carry it, so a console on a legacy code page shows the congratulations
  instead of raising `UnicodeEncodeError`
  - From: Runtime and Portability Fixes
- [x] Carve from a fresh grid when `MazeGenerator.generate()` is called a
  second time on the same instance, instead of carving on top of the maze it
  already made
  - From: Runtime and Portability Fixes
- [x] Raise `requires-python` off the end-of-life 3.6 and add the Python 3.12
  and 3.13 classifiers the suite already passes on
  - From: Runtime and Portability Fixes
- [x] Add a `LICENSE` file carrying the MIT text that `README.md` and
  `pyproject.toml` both declare and the repository does not include
  - From: version.control = null
- [x] Add a GitHub Actions workflow running `python -m unittest discover` on
  Windows, Linux and macOS across the supported Python versions, so the
  cross-platform promise is checked rather than asserted
  - From: version.control = null
- [x] Add `CONTRIBUTING.md` covering the test command, the comment and
  docstring convention, and how the version is single-sourced from
  `__version__`
  - From: version.control = null
- [x] Write `docs/save-format.md` specifying the save file - the header, the
  seed comment, the markers, the ragged-line rule and what a reader must
  refuse - so another tool can write a file py_maze will load
  - From: version.control = null
- [x] Write a "Using py_maze as a Library" section in `README.md` covering
  the importable names, the grid format and a worked example that generates,
  solves and renders a maze without playing it
  - From: version.control = null
- [x] Refresh the `Development` file tree in `README.md`, which lists neither
  `TODO.md`, the launcher scripts nor `.github/`
  - From: version.control = null
- [x] Put the generators behind one interface - a size and a seeded random
  generator in, a carved grid out - so a new algorithm is one module and one
  name in an option rather than a change to `MazeGenerator`
  - From: Generation Algorithms
- [x] Add an `--algorithm`/`-A` option choosing the generator, defaulting to
  recursive backtracking so a bare run is unchanged
  - From: Generation Algorithms
- [x] Add Prim's algorithm as a second generator, which carves shorter dead
  ends and a more open maze than backtracking does
  - From: Generation Algorithms
- [x] Add recursive division as a third generator, which carves long straight
  corridors and rooms rather than a winding single route
  - From: Generation Algorithms
- [x] Add a `--braid` option removing a share of the dead ends, so the maze
  has more than one way through and the breadth-first solver picks a shortest
  path rather than the only path
  - From: Generation Algorithms
- [x] The README feature list contradicts itself on how a maze is carved
  - **Issue**: `README.md` line 7 still reads "Uses recursive backtracking
    algorithm to create unique, solvable mazes", written when that was the
    only algorithm. Line 12 of the same list now reads "Three Carving
    Algorithms", so the first six bullets a reader sees disagree with one
    another about whether py_maze carves one way or three.
  - **Goal**: Reword line 7 so it describes what the generator does rather
    than naming one algorithm, leaving the "Three Carving Algorithms" bullet
    to name them. Backtracking is the default, not the only choice, and the
    "Always Solvable" bullet already carries the guarantee.
  - From: Code Review Override - Carving and Braiding Documentation
- [x] `--load` does not say that `--algorithm` and `--braid` are ignored
  - **Issue**: `py_maze/cli.py` lines 224 to 228 tell the user that for a
    loaded maze "the size, seed and collectible options do not apply". Two
    more options joined that list this release: `build_maze` returns the
    saved grid before either is read, so `py_maze --load maze.txt -A
    division --braid 1` prints the file untouched with no warning, and the
    help text names neither. `README.md` line 252 does say it; the help
    does not.
  - **Goal**: Extend the `--load` help so it names the carving and braiding
    options alongside the size, seed and collectible ones, and cover it with
    a test in the `--load` group of `test_py_maze.py`.
  - From: Code Review Override - Carving and Braiding Documentation
- [x] Add a `--quiet` flag suppressing the banners, the seed line and the
  play prompt, so a run that only wants the maze on standard output gets
  nothing else
  - From: Machine-Readable Output and Interop
- [x] Accept `-` as the file name for `--load` and `--save`, reading from
  standard input and writing to standard output, so py_maze can sit in the
  middle of a shell pipeline
  - From: Machine-Readable Output and Interop
- [x] Add a `--format` option choosing how the maze is written: `text`, the
  picture it prints today and the default, or `json`, carrying the grid, the
  entrance, the exit, the collectibles, the seed and the solution when one
  was asked for
  - From: Machine-Readable Output and Interop
- [x] Exit with distinct status codes for a refused save file, an unreadable
  file and a maze with no way through, so a script can tell the three apart
  without reading the message
  - From: Machine-Readable Output and Interop
- [x] Load a plain maze picture that carries no `# py_maze save` header, with
  the wall and open characters given by `--wall-char` and `--open-char`, so a
  maze drawn by another tool can be played, solved and re-saved
  - From: Machine-Readable Output and Interop
- [x] Add a `--format` option choosing how the maze is written: `text`, the
  picture it prints today and the default, or `json`, carrying the grid, the
  entrance, the exit, the collectibles, the seed and the solution when one
  was asked for
  - **Issue**: `save_json` reads `find_entrance` and `find_exit` to write the
    `entrance` and `exit` keys, so `--format json` reaches the crash the
    second `## Current` item above describes, and reaches it without
    `--solve`. On a one-column picture, both `py_maze --load tiny.txt
    --format json` and `py_maze --load tiny.txt --format json --save
    out.json` end in an `IndexError` traceback out of `py_maze/grid.py` line
    88 and exit 1, rather than being refused. `docs/save-format.md` promises
    that any rectangle of the allowed characters loads.
  - **Goal**: Widen the fix for that queued item so it covers `save_json` as
    well as the solver. The item names only `--solve`, `find_entrance` and
    `find_exit`, so a fix written to its letter leaves `--format json`
    tracing back. Refuse the maze once, where it is used, so every reader of
    the entrance and the exit is covered by the one check.
  - From: Machine-Readable Output and Interop
- [x] A document may put a collectible outside the maze
  - **Issue**: `json_cells` in `py_maze/saves.py` takes any pair of whole
    numbers, so a document carrying `"collectibles": [[99, 99]]` or
    `[[-1, -1]]` loads without complaint. The cell is off the grid, so
    `maze_lines` never draws it and the player can never step on it, but
    `MazeGame` counts it in `total_collectibles` all the same and the
    end-of-game summary reads `Collected: 0 of 1` however well the maze is
    played. The picture format cannot express this, a `$` always being
    inside the maze, so the document reader admits a maze the picture reader
    cannot.
  - **Goal**: Refuse a cell outside the grid in `parse_json_save`, with a
    message in the style of the ones beside it, and table the refusal in the
    JSON section of `docs/save-format.md`. Cover it with a test in the JSON
    group of `test_py_maze.py`.
  - From: Code Review Override - JSON Document Edges
- [x] Derive the site's design language from `logo.svg` and `icon.svg` and
  record it in `DESIGN_LANGUAGE.md`, with the contrast ratio checked for
  every text and background pair the stylesheet uses
  - From: Create and Deploy GitHub Pages Override
- [x] Split the documentation out of `README.md` into pages under `docs/`,
  moving the full text rather than summarizing it, and leave the README a
  front door whose section headings link to the pages they came from
  - From: Create and Deploy GitHub Pages Override
- [x] Write `docs/QUICKSTART.md` and `docs/CHEATSHEET.md`, the first for a
  reader who wants the game running now and the second for one who has read
  the documentation and wants the options back at a glance
  - From: Create and Deploy GitHub Pages Override
- [x] Build the site from those pages with GitHub Pages' own Markdown
  processing, under a layout and stylesheet written from
  `DESIGN_LANGUAGE.md`: a fixed side menu, collapsible groups, light and
  dark rendering, and a base URL of `/py_maze` so a project site's links
  resolve
  - From: Create and Deploy GitHub Pages Override
- [x] Add `.github/workflows/workflow.yml` deploying `docs/` to GitHub
  Pages from `main`, and switch the repository's Pages source to GitHub
  Actions
  - From: Create and Deploy GitHub Pages Override
- [x] Point the tests that read the README's documentation at the pages the
  documentation moved to, so the worked example, the carving examples, the
  scripting section, the name tables and the project tree are still run
  against the package rather than left unchecked
  - From: Create and Deploy GitHub Pages Override
- [x] Refuse a loaded maze too small to have an entrance and an exit instead
  of crashing on it. `find_entrance` reads column 1 and `find_exit` the
  second-to-last column, so a file carrying a maze fewer than 3 characters
  wide raises `IndexError` out of `py_maze/grid.py` rather than being
  refused: `py_maze --load tiny.txt --solve` on a one-column picture ends in
  a traceback. `docs/save-format.md` says a rectangle of the allowed
  characters loads, so the check belongs where the maze is used rather than
  where the file is read
  - From: Runtime and Portability Fixes
- [x] Verify the documentation site deployed
  - The site work was pushed, which only starts the deployment: GitHub
    builds it afterwards and the build can fail on its own. Confirm the
    workflow run for the commit that carried the site succeeded, then
    check this off. If it failed, fix the cause and leave this open.
  - From: Create and Deploy GitHub Pages Override
- [x] Utilize media files in `docs/assets/` for GitHub Pages, and apply asset
  according to:
  - Light mode: Use `docs/assets/icon-dark.svg` and `docs/assets/logo-dark.svg`
  - Dark mode: Use `docs/assets/icon-light.svg` and `docs/assets/logo-light.svg`
  - Reference: `.support/menu-logo_per-mode.png`
  - Apply logo: Desktop and large tablet display sizes
    - **NOTE**: Both logo SVG files have the text `py_maze` vectorized, so the
      raw string currently in the menu can be removed, but at a `title` and
      `aria` attributes accordingly
    - **IMPORTANT**: Ensure the SVG's are sized correctly. Scale them down to around
      `width=40%`
  - Apply icon: Small tablet and phone display sizes
  - Applying both assets:
    - Use an `img` element to hold the assets, keeping them both in the current
      `<a class="brand" href="/py_maze/index.html">` tag, setting the `src`
      according to the current mode
  - From: User Overrides `->` After GitHub Pages Deployment is Verified and
    Marked Complete
- [x] Use newly added `docs/assets/favicon.svg` as the deployed site's favicon
  - From: User Overrides `->` After GitHub Pages Deployment is Verified and
    Marked Complete
- [x] Refuse a loaded maze too small to have an entrance and an exit instead
  of crashing on it
  - **Issue**: The work is done and shipped, but the queue does not say so.
    `check_ends` in `py_maze/cli.py` refuses the maze, `has_ends` and
    `MIN_GRID_WIDTH` are in `py_maze/grid.py` and on the public surface,
    `TestMazeWithNoEnds` covers it, and the 2.2.1 `CHANGELOG.md` entry
    records it - while the item itself sits unchecked in `## Current` and the
    two override items the same run finished were archived into
    `## Complete`. The next run to read the queue sees implemented work as
    outstanding.
  - **Goal**: Reconcile the record rather than building anything again.
    Check the item off and archive it into `## Complete` where the work above
    is what it asked for; where some part of it is genuinely missing, do only
    that part.
  - From: Runtime and Portability Fixes
- [x] A document may still put a collectible on a wall
  - **Issue**: `json_cells` in `py_maze/saves.py` now refuses a cell outside
    the grid, but takes any cell inside it, wall or not. A document whose
    grid is three rows of `[true, false, true]` and whose collectibles are
    `[[0, 0]]` loads, and `(0, 0)` is a wall: `open_cells` never yields it,
    the player can never stand on it, and `MazeGame` counts it in
    `total_collectibles` all the same, so the summary reads
    `Collected: 0 of 1` however well the maze is played - the very defect the
    off-grid check was written to close. It also breaks the text round trip:
    `save_lines` draws `$` over that wall and `parse_save` reads `$` back as
    an open cell, so loading the document and saving it as a picture yields a
    maze whose wall has turned into a path. `docs/save-format.md` now says
    the document reader refuses such a cell "rather than admitting a maze the
    picture reader could not", and a picture cannot express this one either,
    `$` always being an open cell there.
  - **Goal**: Refuse a collectible that is not on an open cell, in the style
    of the message beside it, and table the refusal in the JSON section of
    `docs/save-format.md`. Then make
    `test_every_pickup_a_document_hands_back_is_one_that_can_be_had` verify
    what its name claims: it reads a generated maze back, where
    `place_collectibles` has already guaranteed open cells, so it passes with
    or without any check in the reader.
  - From: Code Review Override - 2.2.1 Load and Document Edges
- [x] `MIN_GRID_WIDTH` is explained by something that does not happen
  - **Issue**: The `has_ends` docstring in `py_maze/grid.py` says a maze
    narrower than `MIN_GRID_WIDTH` "has one of those columns off the grid and
    neither function has anything to read", the `check_ends` comment in
    `py_maze/cli.py` says "every one of them faults", and `README.md` says
    such a maze "has nowhere to put them". None of that holds at two
    characters wide: `find_entrance` reads column 1 and `find_exit` column 0,
    both on the grid, and neither raises. Only a one-column maze faults, and
    only in `find_entrance` - `find_exit` reads column `-1` there and quietly
    hands back an `x` of `-1`. Refusing a two-wide maze is right, the exit
    column sitting left of the entrance column with both on the border, but
    the reason given for it is not the one that applies.
  - **Goal**: Restate the reason in `py_maze/grid.py`, `py_maze/cli.py`,
    `README.md` and `docs/save-format.md`: three characters is what it takes
    for the entrance column and the exit column to be distinct and inside the
    maze. Leave the behaviour, the message and the status code as they are.
  - From: Code Review Override - 2.2.1 Load and Document Edges
- [x] A table on the site has no way to scroll on a narrow screen
  - **Issue**: `docs/assets/css/site.css` defines `.table-scroll` with
    `overflow-x: auto`, and nothing ever carries that class: kramdown writes
    a bare `<table>` for a Markdown table, and no page wraps one by hand. So
    the rule that was written to keep a wide table inside the screen is dead,
    and `.page table { width: 100% }` is what applies instead. A table cannot
    shrink below its widest unbreakable word, and the name table in
    `docs/library.md` holds `collectible_overlay(collectibles)` - 33
    characters set in the monospace face at `--type-sm`, roughly 277px, in a
    cell with 24px of padding, beside two more columns. On a 360px phone the
    shell leaves 328px, so that row pushes the page wider than the viewport
    and the whole page scrolls sideways rather than the table.
    `DESIGN_LANGUAGE.md` says "every page reads from a phone", and
    `docs/save-format.md` and `docs/CHEATSHEET.md` carry tables of the same
    shape.
  - **Goal**: Give the tables the scroll the stylesheet already intends,
    without a wrapper on every table by hand - `.page table { display: block;
    overflow-x: auto }` or an equivalent that keeps the header readable - and
    either use `.table-scroll` or drop it, so the stylesheet has one answer
    rather than two. Then record the behaviour in the "Layout and menu"
    section of `DESIGN_LANGUAGE.md`, which currently promises the phone
    rendering without saying what a wide table does. Confirm it in a browser
    at 360px: this was queued rather than fixed because it cannot be verified
    without rendering the page.
  - From: Code Review Override - 2.2.1 Load and Document Edges
- [x] A table on the site has no way to scroll on a narrow screen
  - **Issue**: the narrow-screen half works - at 360px the name table in
    `docs/library.md` scrolls on its own, the page does not
    (`document.documentElement.scrollWidth` stays at 360),
    `collectible_overlay(collectibles)` reads in full once scrolled, each
    heading stays over its column at every scroll position, and nothing is
    ellipsised or broken mid-identifier. What it cost is the desktop
    rendering: `width: 100%` became `width: fit-content`, so a table now
    shrinks to its content instead of spanning the measure. Rendered in
    Chromium at 1280px, where the measure is 655.5px, the `Key` / `Does`
    table in `docs/CHEATSHEET.md` draws 588.6px (90%) and the status code
    table in `docs/scripting.md` draws 474.6px (72%) - two tables on one
    page ending 114px apart from each other and both short of the paragraph
    edge. Most of the site's tables are narrower than `76ch`, so most of
    them show it
  - **Goal**: Resolve to [table-measure-regression.prompt.md](.claude/prompts/table-measure-regression.prompt.md)
  - From: Code Review Override - 2.2.1 Load and Document Edges
- [x] The site's rendered behaviour is pinned by nothing the suite runs
  - **Issue**: `TestDocumentationSite` in `test_py_maze.py` reads
    `docs/assets/css/site.css` and `docs/_layouts/default.html` as text,
    which is why this regression passed the suite - a stylesheet that says
    `display: block` reads as correct whatever a browser then does with it.
    Every claim behind the three site items was verified this run only
    because an agent drove a browser by hand
  - **Goal**: Add a browser test the project runs itself, asserting what
    was checked here: that a table wider than the measure scrolls while the
    page does not at 360px, that its heading stays over its column at every
    scroll position, that two tables of different widths both reach the
    paragraph edge at 1280px, that exactly one brand mark is drawn in each
    of the four width-and-theme states with the ink the theme calls for,
    that a stored dark theme paints the light-ink mark on the first frame,
    and that the brand link still exposes `py_maze` with images blocked.
    Playwright is the natural fit and is already on the machine at user
    scope, but the project has no Node test setup and its suite is
    `unittest`, so decide first whether that dependency is wanted at all -
    if not, say so and close this
  - From: UI/UX Override - Site Marks, Scrolling Tables and the Favicon
- [x] The refusal added to `docs/save-format.md` is the one row of that table
  the suite never runs
  - **Issue**: `TestSaveFormatDocument.REFUSALS` in `test_py_maze.py` holds a
    file for every refusal the page tables, and
    `test_every_documented_refusal_is_one_the_reader_makes` reads each one
    and asserts the message it raises appears in the page. `Puts a
    collectible on a wall`, added this run, has no entry, so it is the only
    row the reader is never run against. The message itself is pinned by
    `test_a_document_may_not_put_a_pickup_on_a_wall`, so reworded it would
    leave the page stale without failing anything
  - **Goal**: Add `('a document with a collectible on a wall', '{"py_maze":
    1, "grid": [[true]], "collectibles": [[0, 0]]}\n')` to `REFUSALS`, in the
    place the table lists it, which raises `collectibles holds [0, 0], which
    is a wall` and is already the text the page shows. Consider pinning the
    other direction too, every row of the table being one some file
    produces, since that is the direction this gap slipped through
  - From: UI/UX Override - Site Marks, Scrolling Tables and the Favicon
- [x] The 2.2.2 entry records the scrolling table without the measure it cost
  - **Issue**: the `Fixed` bullet in `CHANGELOG.md` describes the table fix
    as whole, and the release being cut carries the desktop regression queued
    under **Resolve Issues** above: `width: fit-content` makes a table hug its
    content, so at 1280px the two tables measured this run draw 588.6px and
    474.6px against a 655.5px measure. Whoever reads the released entry is
    told the narrow-screen half and not what it cost
  - **Goal**: Either land the measure fix before 2.2.2 is cut, which makes
    the entry true as written, or add a sentence to that bullet saying a
    table now hugs its content rather than spanning the measure, to be
    dropped again when the follow-up lands
  - From: UI/UX Override - Site Marks, Scrolling Tables and the Favicon
- [x] The width `CHANGELOG.md` records for the key table is two characters
  short of what the page drew
  - **Issue**: verifying the 2.2.3 fix meant reproducing the regression
    first, so the four pages were rendered against the 2.2.2 stylesheet
    from `HEAD` as a control. The status code table on `docs/scripting.md`
    came back at 474.6px, the recorded figure to a tenth of a pixel. The
    `Key` / `Does` table on `docs/CHEATSHEET.md` came back at 605.0px, not
    the 588.6px recorded, and the 16.4px is exactly two characters of the
    8.2px monospace cell face. A block table is as wide as its widest row,
    and that table's widest row is `The "would you like to play" prompt,
    one keypress`: deleting the two straight quotes from the cell in the
    browser returns the table to 588.6px exactly. The 09.03.2026 run wrote
    its preview tables by hand and dropped them; this run converted the
    Markdown itself, so 605.0px is what that page drew under 2.2.2. The
    regression and the fix are unaffected - the table was short of the
    measure either way, and now draws the full 655.5px - but three
    published numbers derived from the wrong one
  - **Goal**: In the 2.2.3 `### Fixed` entry, `588.6px` becomes `605.0px`
    and `114px apart` becomes `130.4px apart`. In the 2.2.2 entry, `90% of
    the measure` becomes `92%` and its `114px apart` becomes `130.4px`.
    The 474.6px, the 72% and the 655.5px measure are all confirmed and
    stay. The same figures in the completed item at the foot of this file
    are a record of what that run measured rather than a claim about the
    page, so leave them
  - From: UI/UX Override - The Table Measure Regression
- [x] The 2.2.3 entry names the wrong box as the one `width: 100%` widens
  - **Issue**: the last sentence of the 2.2.3 `### Fixed` bullet in
    `CHANGELOG.md` reads "Putting `width: 100%` back on the block table was
    measured and does not work, the box it widens being the anonymous one
    rather than the cells". That inverts it. `width: 100%` applies to the
    element's own principal box, which `display: block` has made a block
    box, and widening that box is exactly what it does; the anonymous table
    box generated inside it to hold the rows keeps an auto width and stays
    shrink-to-fit, which is why the cells do not follow. The other three
    places this run wrote the same fact all say so - `DESIGN_LANGUAGE.md`
    line 125 "a box that shrinks to their content and that no selector can
    reach", the new "What the suite cannot tell you about the site" section
    of `CONTRIBUTING.md` "wraps the rows in a box no selector reaches", and
    the comment on `test_a_table_fills_the_measure_where_there_is_one_to_fill`
    in `test_py_maze.py` line 5405 "an anonymous box that is shrink-to-fit
    and that no selector reaches". A reader who takes the changelog at its
    word has the anonymous box being reached by a declaration the other
    three say cannot reach it, and the changelog is the one that is wrong
  - **Goal**: Reword that clause so the box `width: 100%` widens is the
    table's own block box and the anonymous box holding the rows is the one
    it does not reach. Leave the measurement claim itself - putting
    `width: 100%` back on the block table genuinely does not work, and the
    reason is that the widened box is not the box the cells are laid out in.
    The sentence carries none of the figures the **Found Issues** item above
    corrects, so the two edits do not collide
  - From: Code Review Override - The 2.2.3 Table Measure Fix
- [x] `stylesheet_rule` does not read the stylesheet the way its comment says
  - **Issue**: the comment added to `stylesheet_rule` in `test_py_maze.py`
    line 5346 says it returns a rule "before any at-rule narrows it", and
    the helper does not do that. It hands the whole file to `declarations`,
    which is one `re.search` returning the first textual match, inside an
    at-rule block or not. It returns the base `.page table` today only
    because that rule is written at line 514 of
    `docs/assets/css/site.css`, above the `@media (max-width: 900px)` block
    at line 642 that this run moved the scroll into. Two
    `@media (prefers-color-scheme: dark)` blocks already sit above it at
    lines 50 and 168: a `.page table` rule added to either - a border colour
    for the dark theme is the obvious one - is returned instead, and
    `test_a_table_fills_the_measure_where_there_is_one_to_fill` then asserts
    `width: 100%` against the dark-mode declarations while its failure
    message still says "the stylesheet". `narrow_screen_rule` has the
    problem solved beside it, brace-counting its block rather than matching
    it, so only the base-rule side is unguarded
  - **Goal**: Make the helper match its comment: read the declarations from
    outside every at-rule block - the counterpart of what `narrow_screen_rule`
    already does - or assert the match it found is not inside one, so a
    selector defined in two places cannot silently return the wrong rule.
    Behaviour today is correct, so no assertion in either table test should
    need to change
  - From: Code Review Override - The 2.2.3 Table Measure Fix
- [x] Resolve the flicker still visible in the play screen and its HUD.
  2.0.1 stopped `render` wiping the terminal and moved to homing the cursor
  and writing the frame in one call, and the flicker a player sees is
  reported as noticeable all the same. Find what is still redrawing more
  than it has to - the status line and the controls line are rewritten
  every frame whether or not they changed, and the hint redraws the whole
  screen twice - and draw only what moved
  - From: UI/UX and Screen Drawing
- [x] Resolve the flicker still visible in the play screen and its HUD.
  2.0.1 stopped `render` wiping the terminal and moved to homing the cursor
  and writing the frame in one call, and the flicker a player sees is
  reported as noticeable all the same. Find what is still redrawing more
  than it has to - the status line and the controls line are rewritten
  every frame whether or not they changed, and the hint redraws the whole
  screen twice - and draw only what moved
  - **Issue**: the partial redraw addresses absolute screen rows, but
    nothing keeps frame line 1 on screen row 1. `frame_text` ends its last
    line with a newline, so a frame as tall as the terminal scrolls the
    screen by one row as it is drawn, and every partial redraw after it
    writes each line one row below the line it is replacing. The maze is
    left holding rows from older frames and never repairs, because only
    changed lines are written again. Playing the default `normal` maze in a
    terminal 28 rows tall reaches it with no options at all, and
    `fit_to_terminal` produces the same shape on every terminal with an
    even number of rows, because `RENDER_ROW_OVERHEAD` reserves exactly the
    5 lines the frame adds and no row for the cursor below it
  - **Goal**: keep the row a line is written on true for the whole game.
    Three candidate fixes and their costs were weighed in `KNOWN_BUGS.md`;
    what was measured and what was done about it is in the
    [2.2.6 changelog entry](CHANGELOG.md#226---2026-09-07).
    Pin it first: the suite's `TerminalScreen` models a screen of unbounded
    height and so never scrolls, so it cannot catch this until it is given
    a height and the scroll behaviour
  - From: UI/UX and Screen Drawing
- [x] **Timed Key Reader**: Add a timer and move counter displayed during
  play and summarized on the win screen
  - **Issue**: The timer only increments on arrow-key press
  - **Goal**: Ensure the timer and move counter are independent of each other
  - From: Gameplay Enhancements
- [x] Resolve the flicker still visible in the play screen and its HUD.
  2.0.1 stopped `render` wiping the terminal and moved to homing the cursor
  and writing the frame in one call, and the flicker a player sees is
  reported as noticeable all the same. Find what is still redrawing more
  than it has to - the status line and the controls line are rewritten
  every frame whether or not they changed, and the hint redraws the whole
  screen twice - and draw only what moved
  - **Issue**: 2.2.6 kept the row a line is written on true only against
    the game's own writes. It stopped the game writing the newline that
    scrolled the screen, but nothing re-establishes the origin when
    something else scrolls it, and the picture never repairs because only
    changed lines are ever written again. Two triggers are measured in
    [KNOWN_BUGS.md](KNOWN_BUGS.md#2026-09-07-the-partial-redraw-drifts-once-anything-else-scrolls-the-screen).
    The reachable one needs no resize and no unusual options:
    `CONTROLS_LINE` is 66 characters and is the last line of the frame,
    `fit_to_terminal` measures only the maze against the terminal's
    columns, so any terminal under 66 columns wraps the controls line - and
    on a screen the frame fills, that wrap is on the bottom row and scrolls
    it before a key is pressed. A 60 by 24 terminal caps the maze to 9 by 9
    for a 24 line frame and reaches it on the first frame; after four steps
    21 of the 24 rows hold lines from frames that have gone
  - **Goal**: keep the row a line is written on true for the whole game
    against a scroll from any cause, not only the game's own. Three
    candidates and their costs are in the same `KNOWN_BUGS.md` section, and
    only the third covers a resize: measure the terminal each frame and
    draw the frame whole whenever the size has changed, which is what 2.2.4
    did every frame and why the same scroll was merely cosmetic then. Pin
    it first: the suite's `TerminalScreen` models rows but not columns, so
    it cannot catch the wrap until it is given a width and wraps a line
    past the last column the way a terminal does
  - From: UI/UX and Screen Drawing
- [x] A console shortened below the height of the play screen stacks the
  frame's last lines onto its bottom row, taking the controls line and the
  foot of the maze off screen without saying so
  - **Issue**: the 2.3.0 redraw was verified and passes; this is the case
    next to it. On a 100x28 console the frame is 28 lines. Shrinking the
    console to 22 rows under a running game makes `render` redraw the frame
    whole, which is correct, but 28 lines cannot go on 22 rows: the console
    clamps every row address past the screen onto the bottom row, so the
    last maze rows, the `end` marker, the blank spacer and the controls line
    are each written there in turn and the once-a-second tally write is what
    stays. Read back off the console buffer after shrinking the window
    mid-game. The visible part of the picture is right - one `o`, no rows
    from a frame that has gone - but the foot of the maze and the controls
    line are simply not on screen, and a player standing on one of those
    rows would not be drawn at all
  - **Goal**: fit the frame to the terminal it is being drawn on rather than
    to the one the maze was generated for, drawing at most as many lines as
    the screen has rows and keeping the tally and the controls line on the
    bottom of them, so what a shrunken console costs is maze rather than the
    whole foot of the screen. `fit_to_terminal` in `py_maze/rendering.py`
    already answers this question at generation time and is where the
    redraw-time answer belongs
  - From: UI/UX Override - a console shorter than the frame drawn on it
- [x] A paragraph in `docs/library.md` was left with an orphaned line
  - **Issue**: adding `read_key_timed` to the paragraph listing the public
    terminal names pushed `` `build_parser`, `` onto a line of its own 15
    characters wide, in the middle of a paragraph every other line of which
    is wrapped to the margin
  - **Goal**: reflow the paragraph
  - From: Code Review Override - the POSIX timed key reader
- [x] Timed Key Reader 1: the POSIX reader waits on one thing and reads from
  another, so a key typed inside a tick is never looked at
  - **Issue**: `key_waiting` calls `select.select([sys.stdin], [], [],
    timeout)`, which polls the file descriptor behind standard input, while
    `read_key_sequence` reads with `sys.stdin.read(1)`, which is a
    `TextIOWrapper` reading a chunk at a time and keeping what it does not
    hand back. A raw-mode terminal returns every queued byte in one read, so
    two movement keys typed inside a quarter of a second on Linux or macOS -
    or one key held down while the keyboard repeats - leave the second where
    `select` will never mention it. The player takes one step and stops, and
    the next press plays the stranded key rather than itself for the rest of
    the run. Windows is unaffected, and the suite cannot see it:
    `TestPosixTimedInput` mocks both `select` and `sys.stdin`. Measured in
    [KNOWN_BUGS.md](KNOWN_BUGS.md#resolved-in-240-the-timed-key-reader-stranding-keys-typed-inside-one-tick)
  - **Goal**: make the thing waited on and the thing read from the same
    thing. Two candidates and what each costs are in that section; both
    reach out of `read_key_timed_posix` into readers the untimed path shares,
    which is why this was queued rather than fixed in review. Pin it first:
    the POSIX tests hand `read_key_sequence` a fake standard input returning
    one character per read, so nothing in the suite chunks the way a
    terminal does and a fix cannot be told from no fix
  - From: Gameplay Enhancements
- [x] `read_key_timed(None)` means two different things by platform
  - **Issue**: `MazeGame.get_key` routes `None` to `read_key` rather than to
    `read_key_timed`, so the game never reaches it, but `read_key_timed` is
    public, exported and named in `docs/library.md`. Given `None`,
    `read_key_timed_windows` raises `TypeError` comparing it against 0 while
    `read_key_timed_posix` passes it to `select.select` and waits forever
  - **Goal**: decide what no deadline means for a reader whose whole point
    is having one, and make both branches agree. Reading it as "wait however
    long it takes" is what `MazeGame.get_key` already means by `None` and
    what the POSIX branch already does, so Windows would follow; refusing it
    instead wants one check ahead of the platform split rather than a check
    in each branch. Either way it wants a test beside the ones that already
    drive both branches directly
  - From: Code Review Override - the POSIX timed key reader
- [x] Add a `maze_progress(grid, cell)` reporting how far along the solution
  a cell is, as a share of the whole, which is what the chase point is read
  off and what a later `--stats` can report as well
  - Measure the solution as the straight runs it is made of rather than as
    a count of cells: sum the length of each run, and a cell's progress is
    the distance walked to it over that sum. A solution of four runs of 4,
    2, 5 and 3 totals 14, so 55% of it is 7.7, which falls in the third run
  - It reads a solved grid and returns a number, so it belongs beside the
    solver rather than in the game and can be tested without a terminal
  - From: Gameplay Enhancements `->` New Game Modes
- [x] **Chase Mode**: Add a chase mode: an antagonist that starts following
  the player once a reasonable point in the maze has been reached, moving at
  a reasonable speed, drawn with its own marker in `py_maze/rendering.py` and
  reported in the end-of-game summary beside the timer, the moves and the
  pickups
  - **Reasonable point**: far enough in that the chaser cannot reach the
    player the moment it starts moving
  - **Reasonable speed**: slow enough that a player who keeps moving cannot
    be caught by the chaser alone
  - The chaser walks the solution the breadth-first solver already computes,
    so it never walks into a wall and never needs a second algorithm
  - Being caught ends the run the way the exit does, with a summary saying
    which of the two happened rather than a second screen
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Add a `--mode` option choosing between the plain game, chase mode and
  quest mode, defaulting to the plain game, with the names listed in its
  help text as `--algorithm` lists its own, and say plainly which options
  belong to which mode
  - Quest mode is not built yet, so the option lists the modes that exist:
    build the names as a registry, the way `ALGORITHMS`, `DIFFICULTIES` and
    `FORMATS` already are, so quest mode joins the list rather than editing
    the option
  - It is queued ahead of the two chase options because without it chase
    mode has no entry point, a bare run naming no mode playing exactly as it
    does today by design
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Add a `--chase-point` option overruling the reasonable point with a
  share of the maze the player must have walked before the chase begins
  - Takes a whole number from 20 to 90, read against `maze_progress`, and
    defaults to 55
  - A value under 20 resolves to 20 and one over 90 to 90, so the option
    cannot be set to a value that makes the mode unplayable either way
  - A decimal rounds to the nearest whole number
  - A value that is not a number at all, as in `--chase-point a34`, prints
    a notice of its own naming the option and the value, and the run
    carries on as though the option had not been given
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Add a `--chase-speed` option overruling the reasonable speed with one
  of six preset speeds, given as a whole number from 0 to 5
  - The presets are the moves the chaser makes in a second: `0` is one,
    rising by one to `5` at six, so the option names a speed rather than a
    delay a player has to reason about
  - A value under 0 resolves to 0 and one over 5 to 5, a decimal rounds to
    the nearest whole number, and a value that is not a number prints the
    same kind of notice `--chase-point` does and is otherwise ignored
  - It shares its whole validation shape with `--chase-point`, so whichever
    of the two is written first decides that shape for the other
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Chase Mode 1: the ending's extra `Outcome` line scrolls the frame's
  `start` marker off the top of the screen
  - **Issue**: a chased game's summary carries one tally the plain game's
    does not, so its ending is a row taller. On a console where the plain
    ending exactly fits, the chased one scrolls the screen by one row and
    the frame's first line goes with it. Measured on a real console at 100
    by 28 with a 9 by 7 maze, walked to the exit on the same seed twice:
    played plain, `start` is on row 0, `end` on 16 and the controls line on
    19 with nothing scrolled, and 2.4.0 is identical to 2.5.0 there; played
    as a chase, `end` is on 15, the controls line on 18 and there is no
    `start` anywhere. Being caught does the same. No row of the maze itself
    is lost, so what it costs is the marker
  - **Goal**: Resolve to [chase-ending-scrolls-the-start-marker-off.prompt.md](.claude/prompts/chase-ending-scrolls-the-start-marker-off.prompt.md)
  - From: Gameplay Enhancements `->` New Game Modes
- [x] The timed key reader counts its wait down by what it asked for, so
  the loop never waits the chaser's step
  - **Issue**: `read_key_timed_windows` does `left -= nap` with `nap` at
    `KEY_POLL_INTERVAL`, while `time.sleep(0.01)` really costs about 0.0157
    on Windows, so every timed wait overruns by around 57%. Read off the
    game's own writes rather than off a screen poll, `--chase-speed 5`
    redraws every 0.265 s where `MazeGame.tick` asks for 0.167 - 3.95
    frames a second on a small maze and 4.21 on a large one, against the
    six the preset names. The chaser still crosses six cells a second
    because `Chaser.advance` hands back what the clock passed over, so what
    a player sees is not a slow chaser but one covering two cells per
    redraw for 25 of its 42 drawn moves, the catch-up cap paying for the
    loop being late rather than for a stall. The reader predates chase
    mode; shortening the loop's wait to a sixth of a second is what made it
    matter. `TestWindowsTimedInput` cannot catch it, its `FakeTime` sleeping
    by exactly what it was asked for and
    `test_no_poll_of_the_wait_overruns_the_deadline` asserting the
    requested total rather than the elapsed one
  - **Goal**: Resolve to [timed-wait-counts-down-by-what-it-asked-for.prompt.md](.claude/prompts/timed-wait-counts-down-by-what-it-asked-for.prompt.md)
  - From: UI/UX Override - Chase Mode on a Real Console and a Real Clock
- [x] The chase settings trust a number the command line would have caught
  - **Issue**: `chase_setting(number, low, high)` is the rule that holds a
    chase option inside its range, and `py_maze.chase_setting(float('inf'),
    20, 90)` raises `OverflowError` rather than answering `90`;
    `float('nan')` raises `ValueError`. `Chaser.__init__` does the same, so
    `py_maze.Chaser((1, 0), speed=float('nan'))` raises before a chase can
    start. Nothing on the command line reaches either, because `chase_number`
    in `py_maze/cli.py` checks `math.isfinite` first and turns those values
    into the notice - which is the point: the guard sits in the caller, so
    the public function `docs/library.md` tables as "round a chase option's
    number and hold it inside its range" is the one that cannot. A front end
    built on `chase_game(grid, chase_point=..., chase_speed=...)`, which
    `docs/library.md` shows, and reading its numbers from a file gets a
    traceback where the table promises an `int`
  - **Goal**: settle what `chase_setting` answers for a number that names no
    place on a range, and make it answer that rather than raise. Moving the
    `math.isfinite` check down into `py_maze/chase.py` gives both callers one
    rule, but it wants deciding first whether the answer is `low`, the
    nearer end, or a raise the docstring names, since `chase_number` has to
    keep returning its own default for the notice either way. Whatever is
    chosen wants saying in the docstring and in the `docs/library.md` row,
    and a test beside `TestChaseSetting`
  - From: Code Review Override - The Chase Settings Reached Off the Command
    Line
- [x] `Chaser.advance` reports steps the chaser did not take
  - **Issue**: `advance` increments `taken` once per turn of its loop
    whether or not `step` moved anything, and `step` answers `False` when
    the chaser is already standing on the target or no way to it can be
    found. A chaser that has just caught the player, advanced again with the
    clock past due, answers `2` while standing still, against a docstring
    reading "How many steps were taken" and a `docs/library.md` row reading
    "take every step the clock says it is owed, and report how many".
    `MazeGame.advance_chase` hands the count straight back, so a caller
    counting how hard the chase was gets the frames rather than the moves;
    `Chaser.moves`, which only rises on a real step, is the number they
    wanted
  - **Goal**: count only the steps `step` reports it took. The catch-up cap
    is written against the same counter, so decide with it whether
    `MAX_CHASE_CATCH_UP` bounds advances made or moves taken, and say which
    in the constant's comment. A chaser with nowhere to go must still leave
    the loop, so `next_move` keeps rising whichever is counted. Wants a test
    beside `test_a_stalled_game_does_not_hand_it_the_whole_maze`
  - From: Code Review Override - The Chase Settings Reached Off the Command
    Line
- [x] Put `wipe_rows` back in order in `py_maze/rendering.py`'s `__all__`
  - **Issue**: the module's `__all__` runs alphabetically, the constants
    first and the functions after, and 2.6.0 inserted `'wipe_rows'` between
    `'summary_lines'` and `'terminal_size'`. `py_maze/__init__.py` placed
    the same name correctly, after `'terminal_size'`, so the two files now
    disagree about the order of one pair. Nothing caught it: the suite
    checks `__all__` for uniqueness and for agreeing with the package, and
    reads no order at all
  - **Goal**: move `'wipe_rows'` below `'terminal_size'` in
    `py_maze/rendering.py`
  - From: Code Review Override - The Chase Point and the Interrupt's Ending
- [x] Say what `MazeGame.advance_chase` now answers with
  - **Issue**: 2.6.0 taught `Chaser.advance` to count only the steps that
    moved the chaser, and updated both its docstring and its
    `docs/library.md` row. `MazeGame.advance_chase`, which the 2.6.0
    changelog names as the surface a caller counts the chase by, still
    lists the cases that answer nought as "a game with no chaser, one whose
    chase has not begun and one whose next move is not yet due" - the
    fourth, a chaser with nowhere to step, is the one that release added
    and the only one the docstring does not name
  - **Goal**: add that case to the `Returns:` of `MazeGame.advance_chase`
    in `py_maze/game.py`, in the wording `Chaser.advance` already uses
  - From: Code Review Override - The Chase Point and the Interrupt's Ending
- [x] Settle a chaser's point the way 2.6.0 settled its speed
  - **Issue**: `Chaser.__init__` now reads `speed` through `chase_setting`
    but still stores `point` exactly as it was handed over, so the range
    `MIN_CHASE_POINT` and `MAX_CHASE_POINT` name holds for one setting and
    not for the other. `py_maze.chase_game(grid, chase_point=0)` builds a
    game whose `caught()` is True before the first keypress: the chaser
    waits on the entrance the player is standing on, and `begins(0.0)`
    answers True there, which is the one thing `chase_game`'s own docstring
    promises cannot happen. `chase_point=float('nan')` is the quiet half of
    the same gap - `progress * 100 >= nan` is never True, so the chase
    never starts and nothing says why. Neither value reaches this off the
    command line, `chase_number` turning both into a notice, which is the
    fault the 2.6.0 entry already named for `speed`: the guard sits in the
    caller rather than in the rule
  - **Goal**: read `point` with
    `chase_setting(point, MIN_CHASE_POINT, MAX_CHASE_POINT)` in
    `Chaser.__init__` as `speed` is read, say so in that argument's
    docstring and in `chase_game`'s, and cover a point of 0, one past
    `MAX_CHASE_POINT` and a `nan` in the suite. It changes what a released
    public constructor does with a value it currently accepts, so it
    belongs to a version rather than to a review
  - From: Code Review Override - The Chase Point and the Interrupt's Ending
- [x] **Goodbye Rows**: Print an interrupted game's goodbye into rows
  kept for it
  - **Issue**: `MazeGame.play` ends three ways and 2.6.0 gave two of them
    `print_ending` - the exit and the catch through `finish`, and `q`
    inline. The `except KeyboardInterrupt` branch still writes
    `print("\n" + GOODBYE_MESSAGE)` straight under the frame, so on the
    console that release was measured against - 100 by 28 with a 9 by 7
    maze, which the frame and a plain ending exactly fill - Ctrl+C takes
    the screen up two rows and the `start` marker goes off the top, which
    is the defect 2.6.0 fixed on the other two ways out. Nothing is drawn
    after it: `play` returns, `cli` returns `EXIT_OK`, and the scrolled
    frame is what the player is left looking at
  - **Goal**: route that branch through `print_ending` with the two lines
    it prints, so an interrupt reserves its rows as the other two exits do,
    and add an interrupted game to `TestTheEndingIsGivenRowsOfItsOwn`
    asserting the screen did not scroll
  - From: Code Review Override - The Chase Point and the Interrupt's Ending
- [x] The win and caught banners draw as replacement characters on the
  console, where the plain banner was promised
  - **Issue**: `win_banner` and `caught_banner` fall back to the plain
    wording only when `can_encode` reports that the output encoding cannot
    carry the glyph. On a Windows console `sys.stdout.encoding` is `utf-8`,
    which carries both glyphs, so the fallback never fires - but a console
    screen buffer cell holds one UCS-2 code unit and both glyphs are
    outside the BMP: `\N{PARTY POPPER}` is U+1F389 and `\N{SKULL}` is
    U+1F480. The cell ends up holding U+FFFD, so the player reads a
    replacement character where `docs/playing.md` promises either the
    glyph or the plain banner. Measured 09.14.2026 by printing
    `win_banner()` into an allocated console twice, with
    `PYTHONIOENCODING=utf-8` set and removed: two U+FFFD cells both times
    and `utf-8` reported both times, so it is the console rather than the
    test harness. Unchanged in 2.5.0, 2.6.0 and 2.6.1, and in every
    console capture kept since the 09.10 run. Windows Terminal draws them
    correctly, so it is per console host rather than per platform
  - **Goal**: Resolve to [console-banner-glyphs.prompt.md](.claude/prompts/console-banner-glyphs.prompt.md)
  - From: UI/UX Override - The Interrupt's Rows on a Real Console
- [x] Goodbye Rows 1: the goodbye that dismisses an ending still takes the
  frame's head with it
  - **Issue**: 2.6.1 routed the `except KeyboardInterrupt` branch of
    `MazeGame.play` through `print_ending` only when `self.stopped is None`,
    and printed `"\n" + GOODBYE_MESSAGE` raw when it is not. The guard is
    right as far as it goes - cutting the frame a second time would draw the
    maze back over the summary the player has just been read - but it leaves
    the other half of the same defect standing. `finish` reserves
    `len(ending) + 1` rows and the ending fills all but the last of them, so
    the two lines the goodbye prints have one row to land in and take the
    screen up two. Measured on the suite's hand-built maze at 100 columns:
    walk `TestMazeGame.ROUTE` to the exit and press Ctrl+C at "Press any key
    to exit...", and the screen scrolls 2 rows at 16, 17 and 18 rows, 1 at
    19 and none by 20, taking `start` and the first maze row off the top.
    Dismissing the same ending with an ordinary key scrolls nothing at any
    of those heights, so Ctrl+C is still the one way out of the maze that
    costs the frame - the whole subject of
    `TestTheEndingIsGivenRowsOfItsOwn`. The new
    `test_an_interrupt_dismissing_an_ending_leaves_it_on_screen` asserts the
    summary survived but not `screen.scrolls`, which is what its two
    siblings in that class and `assert_the_frame_survived` both assert, so
    nothing caught it. `docs/playing.md` reads "An interrupt pressed on a
    summary already waiting for a key prints under it instead, the rows for
    that summary having been kept back already", which a reader takes as a
    promise that nothing scrolls there
  - **Goal**: give the dismissing goodbye rows of its own without redrawing
    the maze over the summary. The ending is already on screen, so the frame
    can be cut again for the ending *plus* the goodbye and both printed
    back - `finish` keeping the lines it printed, and the branch calling
    `print_ending` with those lines and the two more. That costs 3 maze rows
    on a console the ending fills, which is what a shrunken console already
    costs everywhere else in `render`, but it adds state to `MazeGame` and
    couples `play` to what `finish` drew, so it is a shape for the run to
    choose rather than a line to change - reserving the two rows up front in
    `finish` is the other, and costs them to every player who presses an
    ordinary key. Whichever is taken, assert `screen.scrolls == 0` in
    `test_an_interrupt_dismissing_an_ending_leaves_it_on_screen` the way its
    siblings do, cover the chased ending as well as the plain one, and say
    what happens in `docs/playing.md` rather than implying it
  - From: Code Review Override - The Chase Point and the Interrupt's Ending
- [x] `PlaySession.key` raises a scripted exception class but returns a
  scripted exception instance
  - **Issue**: the helper 2.6.1 added to `test_py_maze.py` guards with
    `isinstance(key, type) and issubclass(key, BaseException)`, so it raises
    `KeyboardInterrupt` but hands `KeyboardInterrupt()` back as though it
    were a keypress. Its own comment says it writes an interrupt "the way
    `TestInterruptedGame` writes one", and mock's iterable `side_effect`
    raises an instance exactly as it raises a class, so the two forms are
    interchangeable everywhere else in the suite and are not here. No
    scripted key is an instance today, so nothing fails now: a test written
    later with `[..., KeyboardInterrupt()]` would have the game read the
    instance as an unrecognised key, walk on, and fail with "the game asked
    for more keys than scripted" - or pass while testing nothing
  - **Goal**: accept both in `PlaySession.key`, raising when `key` is a
    `BaseException` instance as well as when it is a subclass of one
  - From: Code Review Override - The Goodbye That Dismisses an Ending
- [x] The Windows Terminal escape hatch has never been read back on a
  Windows Terminal
  - **Issue**: `can_display` returns True for anything once `WT_SESSION` is
    set, on the ground that Windows Terminal draws a character above the
    basic multilingual plane where a classic console host stores U+FFFD.
    That ground is the whole reason the hatch exists, and
    `py_maze/rendering.py` states it as fact while `docs/playing.md` now
    repeats it to the reader as "Windows Terminal draws the glyphs, and
    gets them". The 09.16.2026 console run confirmed the half of it that
    can be asserted from code: with `WT_SESSION` set, `can_display`
    answered True for both banners and the glyph wording was chosen, so
    2.7.0 has not made every Windows terminal plain. The other half was
    never reached, because Windows Terminal would not start from an
    unattended run - the `wt.exe` alias, `start "" wt.exe`, and
    `WindowsTerminal.exe` from the package folder each returned at once and
    left no window and no process, while mintty launched from the same
    shell without trouble. So the one host the hatch is written for is the
    one host the banners have never been read back on, and if the ground is
    wrong a player there reads two replacement characters, which is the
    defect 2.7.0 fixed in the other host
  - **Goal**: run `.tmp/ui-ux/emulator_2_7_0.py` from inside a real Windows
    Terminal session, which writes the chosen banner's codepoints and the
    cells behind them to a file and needs nobody to watch it, and record
    what it read. If no run can start one, say in `py_maze/rendering.py`
    and `docs/playing.md` that the hatch rests on Windows Terminal's
    documented behaviour rather than on anything measured here
  - From: UI/UX Override - The Banners and the Dismissing Goodbye
- [x] The suite pins the dismissing goodbye at one console height, where
  the defect spanned five
  - **Issue**: `TestTheEndingIsGivenRowsOfItsOwn.play` already takes a
    `rows=` argument for measuring an ending against a console of another
    height, but all three tests 2.7.0 added -
    `test_an_interrupt_dismissing_an_ending_leaves_it_on_screen`, its
    chased sibling, and `test_the_maze_is_what_dismissing_an_ending_costs` -
    use the default, the console the plain ending exactly fills. The
    archived item measured the defect at 16, 17, 18 and 19 rows as well,
    and those are the heights where the maze window has fewest rows left to
    give: the 09.16 console sweep found the window cut to a single maze row
    at the tightest of them, and the ending still readable there. Nothing
    in the suite would catch a fix that held only at the one height it was
    written against
  - **Goal**: sweep the heights the archived item named in those three
    tests, asserting at each one what `assert_the_goodbye_landed_under`
    already asserts at one - `screen.scrolls` is 0, `lines[0]` is `start`,
    and the ending reads back unchanged
  - From: UI/UX Override - The Banners and the Dismissing Goodbye
- [x] `docs/playing.md` says the tallies stay where they are, and they move
  up two rows
  - **Issue**: the page reads "the summary and the goodbye are written back
    together, so the tallies stay where they are being read and nothing
    scrolls off the top". The second half is true and was measured. The
    first half is not quite: cutting the frame for both endings moves its
    foot up, and everything under it moves up with it, so the summary is
    rewritten two rows higher than the player was reading it. Measured at
    every height of the 09.16 sweep - 16 through 22 rows plain, 17 through
    22 chased, 20 and 21 caught - and it was two rows in all fifteen runs,
    never none. Nothing is lost and nothing scrolls, so this is wording
    rather than behaviour, but a reader takes "stay where they are" as the
    same rows and the archived item asked for this page to say what happens
    rather than imply it
  - **Goal**: say that the summary moves up by the rows the frame gives up
    and stays whole and on screen, which is the promise the fix actually
    keeps
  - From: UI/UX Override - The Banners and the Dismissing Goodbye
- [x] Nothing pins what a redirected run prints when an interrupt dismisses
  an ending
  - **Issue**: `MazeGame.print_ending` reads `printed` only inside its
    `if ansi_enabled():` branch, so a run with no terminal to draw on
    prints the goodbye alone and leaves the summary where it already is -
    which its own docstring now promises: "Where there is no frame to cut
    they are on the screen already and are left where they are". Nothing
    asserts it. `TestInterruptedGame.play` redirects stdout to a
    `StringIO`, which makes `ansi_enabled` False, and
    `test_interrupt_on_the_win_screen_is_handled` asserts only that
    `Congratulations` and `GOODBYE_MESSAGE` are both somewhere in the
    output. Move the `lines = self.printed_ending` assignment in
    `py_maze/game.py` out of the `ansi_enabled()` branch and the suite
    still passes 799 of 799, with the summary printed twice on every
    piped run - the regression that would reach a player reading a
    `py_maze > run.log`
  - **Goal**: add a test to `TestInterruptedGame` asserting that walking
    `TestMazeGame.ROUTE` to the exit and interrupting at the prompt counts
    the banner and each summary line exactly once in the redirected
    output, and the goodbye once after them
  - From: Code Review Override - The Rows a Grown Console Gives Back
- [x] `can_display` reads every Windows terminal that is not Windows
  Terminal as the classic console host
  - **Issue**: the console test in `py_maze/rendering.py` is three reads
    and no measurement - `sys.platform == 'win32'`, `WT_SESSION` unset,
    and `is_a_terminal` - so a Windows terminal emulator that is neither
    the classic host nor Windows Terminal is answered as the classic host.
    ConEmu and a conpty-backed VS Code integrated terminal both set no
    `WT_SESSION` and both leave stdout a terminal, so both are handed
    `PLAIN_WIN_BANNER` and `PLAIN_CAUGHT_BANNER` where they could have
    drawn the glyphs. Nothing is lost and nothing raises - this is the
    safe direction of the two, and mintty is already unaffected because
    Git Bash leaves stdout a pipe rather than a console - but the hatch is
    written as though Windows had two destinations when it has more, and
    neither `docs/playing.md` nor the function says so. Asking the buffer
    instead is worse than the guess: `GetConsoleMode` reports nothing
    about what a cell can hold, and writing a character and reading the
    cell back would put a glyph on screen before the banner the player is
    waiting for
  - **Goal**: name the limit where the hatch is stated rather than
    widening the test - say in `can_display` and in `docs/playing.md` that
    the plain wording is what a Windows console gets unless Windows
    Terminal announced itself, so an emulator that could have drawn the
    glyphs reads plainly rather than wrongly. Pairs with the hatch item
    above, which asks the same two files to say what the hatch rests on
  - From: Code Review Override - The Rows a Grown Console Gives Back
- [x] The dismissing sweep derives its tightest console but writes its span
  down
  - **Issue**: `dismissing_heights` in `test_py_maze.py` reads its floor off
    the game - `len(game.frame()) - len(game.maze) + 1`, plus the ending and
    3 - and then spans it with a written-down `SWEEP_ROWS = 5`. Its comment's
    headline claim, "the last of them with rows enough that the frame is not
    cut at all", holds only because that span happens to equal
    `len(TestMazeGame.MAZE)`: reaching the uncut console needs
    `SWEEP_ROWS - 1 >= len(frame) - window`, which is `len(maze) - 1`. Give
    the hand-built maze one more row and the tallest swept console is still
    being cut, the comment is false, and nothing fails - all three swept
    tests pass at any span, because each asserts only what the height it was
    handed implies
  - **Goal**: derive the span the way the floor is derived. The first console
    that leaves the frame uncut is `len(game.frame()) + len(ending) + 3` - 20
    rows plain and 21 chased on the present fixture, which is where the sweep
    already ends - so count up to it rather than adding a constant to the
    floor, and keep a named constant only for any headroom wanted past it
  - From: Code Review Override - The Override Turn With Nowhere to Put a GUI Test
- [x] The swept frame-length assertion cannot fail
  - **Issue**: in `test_the_maze_is_what_dismissing_an_ending_costs`,
    `drawn = screen.lines()[:-len(ending) - 3]` slices a screen that reads
    back at exactly `rows` lines however little was written on it, so
    `len(drawn)` is `rows - len(ending) - 3` by construction. The assertion
    `assertEqual(len(drawn), min(len(frame), rows - len(ending) - 3))` then
    compares that against a `min` whose other arm is the larger at every
    swept height - `len(frame)` is 10 against 6, 7, 8, 9 and 10 - so the
    expected value reduces to the slice length again and the line holds
    whatever the game drew. It replaced a `len(frame) - 2` that named a
    figure. The test still bites through `drawn[0] == 'start'` and its
    `FRAME_FOOT_ROWS` comparison, which is what caught the floored cut the
    release mutation-tested
  - **Goal**: measure the frame rather than the slice - find the foot in
    `screen.lines()` and assert the frame occupies the rows above it - or
    drop the line, so the test does not read as pinning a height that nothing
    checks
  - From: Code Review Override - The Override Turn With Nowhere to Put a GUI Test
- [x] **GUI Test Clause**: The override branch of
  `.claude/constants.md` names no file for a GUI test an override turn
  wants
  - **Issue**: under `## Code Review Conditions` `->` `### Initial Prompt`,
    the branch a run takes when `TODO.md` carries code review overrides reads
    in full:

    ```markdown
    - If any code review overrides exist in `TODO.md`, then:
      - **Run**: Resolve code review overrides as normal
      - **On complete**: Create a new flag file `.claude/code-review.skipped`
    ```

    Its **On complete** creates one file, and that file is not a GUI-test
    request - so a run reading `.claude/constants.md` alone has nowhere to
    record a GUI test wanted on an override turn. Everything else the route
    needs is already written: the `- Else:` branch below it moves
    `.claude/ui-ux-test-next-run.request` to `.claude/ui-ux-test.request` on
    the following turn, and `#### If ui-ux-tester.agent` stands the tester
    down on `.claude/code-review.skipped` first and
    `.claude/ui-ux-test-next-run.request` second. That ordering is what makes
    the gap bite rather than merely read oddly: a request written as
    `.claude/ui-ux-test.request` on an override turn is piped to an agent
    that exits on the `code-review.skipped` the same turn just created, and
    nothing in the tester's stand-down deletes it, while one written as
    `.claude/ui-ux-test-next-run.request` survives to be moved back and run.
    Only the clause that creates the second file is missing. No test has
    actually been lost to this here, because **Decide the Next Step** in
    `automate-todo.instructions.md` names the next-run file and the
    09.15.2026 override run wrote it - but the constants outrank that
    document, and the file that wins is the one with the gap
  - **Goal**: the correction is the operator's to carry across.
    `.claude/constants.md` is the user's file and no run edits it, so this
    item cannot close the gap itself. The clause it is missing is a sibling
    of the `code-review.skipped` line under the override branch's
    **On complete**, worded as the `- Else:` branch already words the same
    case: *"If determined that a UI/UX test is needed, create
    `.claude/ui-ux-test-next-run.request` rather than
    `.claude/ui-ux-test.request`, then write data to it that will help the
    UI/UX test agent `ui-ux-tester.agent` perform a test next scheduled run
    of the task, as if the UI/UX test agent is not going to be skipped"*.
    Working this item is one read of `.claude/constants.md`: check it off
    either way, and say in the run's output whether the override branch now
    names `.claude/ui-ux-test-next-run.request`, so the operator hears about
    this once per raising rather than once per run
  - From: Code Review Override - The Override Turn With Nowhere to Put a GUI Test
- [x] Nothing pins either end of the dismissing sweep 2.7.2 derived
  - **Issue**: `dismissing_heights` in `test_py_maze.py` now reads both ends
    off the game, but nothing asserts what either end is for. Replace its
    `return range(window + under, len(game.frame()) + under + 1)` with
    `return range(window + under, window + under + 1)` - a sweep of one
    console - and all 14 tests of `TestTheEndingIsGivenRowsOfItsOwn` still
    pass; so do `range(window + under, len(game.frame()) + under)`, which
    stops a row short of the uncut console, and
    `range(window + under + 1, ...)`, which drops the tightest one. That is
    the state the completed item diagnosed in the written-down span - "all
    three swept tests pass at any span, because each asserts only what the
    height it was handed implies" - and deriving the ends fixed the value
    without making it checkable, so the next edit to either end narrows the
    sweep in silence exactly as `SWEEP_ROWS` did
  - **Goal**: pin the two ends the comment claims, the way
    `test_a_chased_ending_is_a_row_taller_than_a_plain_one` already pins the
    premise of the same sweep. One test is enough: on the sweep's first
    console the drawn frame is down to a single maze row, so `frame_foot_at`
    returns `py_maze.FRAME_HEAD_ROWS + 1`, and on its last the frame is
    drawn whole, so it returns `len(frame) - py_maze.FRAME_FOOT_ROWS`. Both
    read off the `frame_foot_at` the same release added, so no new machinery
    is needed
  - From: Code Review Override - The GUI Test Clause at Its Third Raising
- [x] Two neighbours still measure the drawn frame from the slice that cut it
  - **Issue**: `test_the_maze_is_what_the_extra_row_costs` (line 5627) and
    `test_the_maze_is_what_an_interrupt_costs_too` (line 5685) carry the
    length assertion `test_the_maze_is_what_dismissing_an_ending_costs` was
    just rewritten to stop carrying. Both slice `screen.lines()` by
    arithmetic and then assert the slice's length against
    `len(session.game.frame())` minus a figure, and a screen reads back at
    its full height however little was written on it, so each is an identity
    on the console `play` sizes for it. Giving `fit_frame` one row less
    (`size.lines - reserve - 1`) fails both tests on the `FRAME_FOOT_ROWS`
    comparison below the line and never on the line itself. Neither test
    loses coverage to this - that comparison is what bites - but the class
    now measures the same quantity two ways, one of which the release just
    established says nothing
  - **Goal**: measure both with `frame_foot_at` the way
    `test_the_maze_is_what_dismissing_an_ending_costs` now does, or drop the
    length line from each, so the class has one idiom for how tall the frame
    was drawn
  - From: Code Review Override - The GUI Test Clause at Its Third Raising
- [x] GUI Test Clause 1 - the constants file still names no GUI-test file on
  an override turn, and the check that kept asking has run out of attempts
  - **Issue**: `.claude/agent-note.md` carried a check that read
    `.claude/constants.md` and asked one question of it - if an override turn
    wanted a GUI test, which file would it write, and would the tester read
    it. The check failed on 09.19.2026, on 09.20.2026 and again on
    09.21.2026, which is three attempts of three, so the note has been
    retired and this item is what is left of it. The branch under
    `## Code Review Conditions` `->` `### Initial Prompt` still reads in full:

    ```markdown
    - If any code review overrides exist in `TODO.md`, then:
      - **Run**: Resolve code review overrides as normal
      - **On complete**: Create a new flag file `.claude/code-review.skipped`
    ```

    Its **On complete** creates one file and that file is not a GUI-test
    request, which is the first of the check's two failure conditions: the
    override branch names no GUI-test file at all. The rest of the route is
    unchanged and still in place - `#### If ui-ux-tester.agent` stands the
    tester down on `.claude/code-review.skipped` first and
    `.claude/ui-ux-test-next-run.request` second, and the `- Else:` branch of
    `### Initial Prompt` moves the latter back to `.claude/ui-ux-test.request`
    on a following turn. Only the clause that writes the next-run file is
    missing, so a run reading `.claude/constants.md` alone has nowhere to
    record a GUI test wanted on an override turn
  - **Goal**: no run can close this, because `.claude/constants.md` is the
    user's file and the automation never edits it. The correction is the
    operator's to carry across from `mcp-todo`'s own `TODO.md`, where
    `## Code Review Conditions` `->` `### Initial Prompt` is the canonical
    copy this repository's file is cut from. The missing clause is a sibling
    of the `code-review.skipped` line under the override branch's
    **On complete**, worded as the `- Else:` branch already words the same
    case: *"If determined that a UI/UX test is needed, create
    `.claude/ui-ux-test-next-run.request` rather than
    `.claude/ui-ux-test.request`, then write data to it that will help the
    UI/UX test agent `ui-ux-tester.agent` perform a test next scheduled run
    of the task, as if the UI/UX test agent is not going to be skipped"*.
    Working this item is one read of `.claude/constants.md`: check it off
    either way, and say in the run's output whether the override branch now
    names `.claude/ui-ux-test-next-run.request`. This is the last raising the
    automation makes - the agent note that had been retrying is gone, so once
    this item is archived nothing here asks again, and the gap stays open
    until a person closes it
  - From: Code Review Override - The Override Turn With Nowhere to Put a GUI Test
- [x] The sweep's two pinned ends are read off a screen nothing holds still
  - **Issue**: `test_the_sweep_runs_from_a_cut_frame_to_a_whole_one`
    (`test_py_maze.py` line 5587) asserts an absolute row index on each
    end of the sweep - `frame_foot_at(...) == py_maze.FRAME_HEAD_ROWS + 1`
    on `sweep[0]` and `== len(frame) - py_maze.FRAME_FOOT_ROWS` on
    `sweep[-1]` - and is the only test in
    `TestTheEndingIsGivenRowsOfItsOwn` that reads an index off the screen
    without first pinning the screen's top. A scroll shifts every row up
    with it, so a frame drawn with `k` maze rows more than the end claims,
    on a console that then scrolls `k` rows to pay for them, leaves the
    foot on the same index and the assertion holds for an end that is not
    the one the comment names. That state is reachable: it is what
    `fit_frame` reserving a row too few does at `sweep[0]`, which is the
    exact defect this class exists to catch, and only the neighbouring
    swept tests catch it today. Every other index-reading test in the
    class takes the guard first, in one of the two idioms the class has -
    `self.assertEqual(screen.scrolls, 0)` in `assert_the_frame_survived`
    and `assert_the_goodbye_landed_under`, or `drawn[0] == 'start'` in
    `test_the_maze_is_what_dismissing_an_ending_costs` and the two
    neighbours rewritten beside it
  - **Goal**: guard both plays in the new test the way the rest of the
    class guards the same read, so the pinned end means the frame was cut
    to what the end claims rather than cut to that much once a scroll is
    added back. `self.assertEqual(screen.lines()[0], 'start')` after each
    `play` is enough and matches the idiom the sibling frame-height tests
    already use; `screen.scrolls` says the same thing if the helper idiom
    is preferred
  - From: Code Review Override - The Pinned Ends With Nothing Holding the Screen Still
- [x] Both tests that lost a tautology gained a sibling's assertion verbatim
  - **Issue**: the two rewrites replaced the trailing
    `drawn[-FRAME_FOOT_ROWS:] == frame[-FRAME_FOOT_ROWS:]` - correctly, it
    is an identity once `frame_foot_at` has located the foot by matching
    those same rows - but each replacement is a line a sibling test
    already asserts on an identical play, so neither test gained anything
    for what it gave up. In `test_the_maze_is_what_an_interrupt_costs_too`
    (line 5705) the new `lines[len(drawn):] == ['', GOODBYE_MESSAGE, '']`
    is `lines[-3:]` once the `len(drawn) == len(frame) - 3` above it
    holds, which is character for character the third assertion of
    `test_an_interrupt_is_given_rows_of_its_own_as_well` (line 5689),
    playing the same keys on the same console. In
    `test_the_maze_is_what_the_extra_row_costs` (line 5634) the new
    `lines[len(drawn):len(drawn) + len(ending)] == ending` resolves to
    `lines[len(lines) - len(ending) - 1:-1]`, which is the ending
    assertion `assert_the_frame_survived` already makes for the same play
    in `test_a_chase_played_to_a_catch_keeps_the_start_marker` (line
    5617). Nothing is lost and nothing is wrong, but the class factors
    its shared assertions into helpers rather than restating them, and
    each of these two tests now carries its own subject on a single line
  - **Goal**: give each rewrite a trailing assertion its siblings do not
    already make, or drop the line and let the helper the sibling calls
    carry it - either way the class keeps one statement of each fact. The
    open question worth answering first is whether the foot's contents
    are asserted anywhere for these two plays now that the tautology is
    gone: `frame_foot_at` fails loudly when the foot is nowhere on the
    screen, and the length line pins where it landed, so the coverage is
    there, but it is worth writing down rather than rediscovering
  - From: Code Review Override - The Pinned Ends With Nothing Holding the Screen Still
- [x] Add `dead_ends(grid)` yielding every cell with one open neighbour and
  no way on, which `braid_maze` already finds for itself in
  `py_maze/generation.py` and which nothing else can reach
  - From: Maze Analysis and Statistics
- [x] Add `junctions(grid)` yielding every cell with three or more open
  neighbours, so the branching of a maze can be counted rather than
  eyeballed
  - From: Maze Analysis and Statistics
- [x] Add a `maze_stats(grid)` to a new `py_maze/analysis.py` returning the
  measurements the rest of this section reports: the cell count, the open
  cell count, the dead end count, the junction count, the longest corridor
  and the solution length. One call, one dictionary, no terminal
  - From: Maze Analysis and Statistics
- [x] Add the analysis names to `py_maze/__init__.py`, the module to
  `PACKAGE_MODULES` and `TERMINAL_FREE_MODULES` in the suite, and a table to
  `docs/library.md`, since nothing here touches a terminal
  - From: Maze Analysis and Statistics
- [x] Add a `--stats` flag printing those measurements under the maze, in
  the style of the status line rather than as a table, and leaving the maze
  itself unchanged
  - From: Maze Analysis and Statistics
- [x] Carry the measurement feature onto the site's front page
  - **Issue**: `docs/index.md` is the published front door and its
    `## Features` list mirrored `README.md` bullet for bullet, 16 apiece. The
    2.8.0 run added the 17th, **Measurements**, to `README.md` alone, so the
    page a reader of the site lands on never mentions `--stats` while the
    repository's own front page does. Every other bullet still matches word
    for word, which is what makes the one gap a drift rather than a choice
  - **Goal**: Add the **Measurements** bullet to the `## Features` list in
    `docs/index.md`, worded as the README words it and without the emoji the
    site's list does not carry, and place it where the README places it,
    after **Built-In Solver**. A test holding the two lists against each
    other is worth more than the bullet: nothing in the suite compares them,
    which is why one could move without the other
  - From: Code Review Override - The Measurements Nothing Published Mentions
- [x] Say what `cells` counts where the flag is documented
  - **Issue**: `cells` counts every position of the rendered grid, so
    `py_maze -d easy --stats` prints `cells 169` for a maze the same page
    calls 6 by 6. `maze_stats`' docstring and `docs/library.md` both say
    "every position of the grid"; the two places a reader of the flag looks
    do not. `--stats --help` says "how many cells it has" and the
    `docs/options.md` table says "cells, open cells", and 169 is neither 6,
    nor 36, nor the 13 of the rendered width
  - **Goal**: Say in the `--stats` prose of `docs/options.md` that `cells`
    and `open` are counted over the rendered positions rather than over the
    `W` by `H` of `--difficulty`, which the same page already explains two
    paragraphs down, and reword the flag's own help line to match. The
    numbers are right and the reading of them is what is missing
  - From: Code Review Override - The Measurements Nothing Published Mentions
- [x] Hold the route of nought steps apart from the route there is none of
  - **Issue**: `stats_lines` is built on the distinction between
    `solution 0`, a maze entered where it is left, and `solution none`, a
    maze with no way through, and only the second is exercised.
    `test_a_maze_with_no_way_through_says_so_in_a_word` asserts
    `assertNotIn("solution 0", ...)`, which is the claim read backwards.
    Nothing prints `solution 0`. It is reachable: a save file three
    characters wide, the narrowest `has_ends` admits, has one column that is
    not a border, so `find_entrance` and `find_exit` both answer with the one
    open cell in it. A save of the header over the three rows `***`, `* *`,
    `***` measures `solution` 0, and `stats_lines` prints `solution 0`
  - **Goal**: Add a `TestStatsLines` case built on that three-wide grid,
    asserting the printed tally is `solution 0` and not `solution none`, so
    the pair of readings is pinned from both sides rather than from one
  - From: Code Review Override - The Measurements Nothing Published Mentions
- [x] **Sentinel Semver**: Stop the second search on the run that
  reports no route
  - **Issue**: `py_maze/cli.py` says "A solved run hands over the route it
    already has rather than paying for a second search", and `maze_stats`
    says "a caller holding one already says so rather than paying for a
    second search". Neither holds when the route is that there is none:
    `solution` is `None` for a maze `--solve` could not cross and for a run
    that never asked, and `maze_stats` cannot tell the two apart, so it
    searches again. Measured on `--load <unsolvable> -q -S --stats`: two
    breadth-first searches, one in `cli` and one in `analysis`. The tally
    printed is right and only the work and the comments are wrong
  - **Goal**: Let a caller say it holds no route as distinct from holding
    nothing - a sentinel default, or a `solved` flag beside `path` - or else
    narrow both comments to the solved case they are true of. The wasted
    search only ever falls on a run about to exit
    `EXIT_NO_WAY_THROUGH`, so the comments are the heavier half
  - From: Code Review Override - The Measurements Nothing Published Mentions
- [x] Name the `cells` tally in the help line that explains it
  - **Issue**: the `--stats` help line now explains the count without ever
    using the word the run prints beside it. `python -m py_maze --help` reads
    "how many positions the drawn maze has and how many of them are open,
    counted over the picture rather than over the cells of --difficulty", and
    the run prints `cells 169   open 73`. The only occurrence of "cells" in
    that help line is the thing the tally is not, so a reader who sees
    `cells 169` and goes to `--help` for what it counts is pointed at
    `--difficulty` instead. `docs/options.md` names both keys outright -
    "counts `cells` and `open` over that drawn picture" - so the two places
    the completed item set out to fix no longer say it the same way
  - **Goal**: Reword the `--stats` help line so it names `cells` and `open`
    as the keys it is describing, the way `docs/options.md` does, keeping
    what the run added about the count being taken over the drawn picture
    rather than over the cells of `--difficulty`
  - From: Code Review Override - The New Reading of None
- [x] Sentinel Semver 1
  - **Issue**: 2.9.0 ships a backwards-incompatible change to a public
    function as a minor version. `CHANGELOG.md` says the project "adheres to
    Semantic Versioning" and 2.9.0's own `### Changed` entry says "This is
    the one incompatibility in this release": `maze_stats(grid, None)`
    returned the measured route in 2.8.0 and returns `solution: None` in
    2.9.0. `maze_stats` is in `py_maze.__all__` and tabled on
    `docs/library.md`, so it is public API, and forwarding a route that may
    be `None` is the pattern `py_maze/cli.py` itself used until this run. A
    consumer pinned to the compatible range `py_maze>=2.8,<3` takes 2.9.0
    automatically and reads `solution` as `None` for a maze with a 34-step
    route, with nothing raised. Under Semantic Versioning clause 8 that is a
    major release
  - **Goal**: Decide between the two, and make every place that records a
    version say the same thing: release the break as 3.0.0, updating
    `py_maze/version.py` and the `## [2.9.0]` heading in `CHANGELOG.md`; or
    take the break back out by leaving `None` as the value that asks for the
    search and having the run that searched say so in a second argument,
    which is the `solved` flag the original finding offered beside the
    sentinel. A reviewer may not bump a version, so this is queued rather
    than fixed
  - From: Code Review Override - The Measurements Nothing Published Mentions
- [x] Give `maze_progress` the reading of `path` that `maze_stats` took
  - **Issue**: `None` now means two opposite things in the one package.
    `maze_stats(grid, path)` reads it as "searched, no way through" and takes
    it at its word; `maze_progress(grid, cell, path)` at
    `py_maze/solving.py:172` still reads it as "not searched" and solves the
    maze again. `docs/library.md` teaches both within fifteen lines - the
    `maze_progress` paragraph above the table says "Pass `path` ... and it is
    not solved again for each", and the `maze_stats` paragraph below it says
    a search that came back with no way through "is taken at its word rather
    than searched over again". The cost is live rather than theoretical:
    `py_maze/game.py:200` sets `self.solution` to `solve_maze(self.maze)`,
    which is `None` for a maze with no way through, and `advance_chase`
    forwards it to `maze_progress` on every tick. Measured on a chase-mode
    game built over a three-row unsolvable grid, ten ticks ran ten
    breadth-first searches, each one answering `None` again
  - **Goal**: Give `maze_progress` the `UNSEARCHED` default `maze_stats` has,
    so a caller holding no route says so once and is believed, and settle it
    against **Sentinel Semver 1** above - the same break in the same release,
    so both belong to whichever version number that item lands on. Say it
    once on `docs/library.md` rather than twice differently, and add a test
    counting the searches a chase over an unsolvable maze pays for, beside
    `test_a_search_that_found_no_route_is_not_run_again`
  - From: Code Review Override - The New Reading of None
- [x] **Collapsed Continuation**: Re-wrap the test line that lost its
  continuation
  - **Issue**: `test_py_maze.py:5714` is one 144-character line:
    `with mock.patch.object(py_maze.game, 'solve_maze') as built,` then
    seventeen spaces then
    `mock.patch.object(py_maze.solving, 'solve_maze') as ticked:`. The
    backslash and the newline that belonged between the two contexts
    arrived as whitespace instead. Every other line in the file is 85
    characters or under, and the same two-context `with` at
    `test_py_maze.py:676` is written with a trailing backslash and the
    second context on its own line. The test passes either way, so nothing
    reports this: the line simply does not look like the file it is in
  - **Goal**: Split the line at the comma the way `test_py_maze.py:676`
    splits its own, a trailing backslash on the first context and the
    second `mock.patch.object` under it, leaving the test's behaviour and
    its comment untouched
  - From: Code Review Override - The Third Reader and What Pins It
- [x] Close the blank line that opened under the 2.9.0 blockquote
  - **Issue**: `CHANGELOG.md:106-107` carries two blank lines between the
    blockquote 3.0.0 added over `## [2.9.0]` and the paragraph under it. It
    is the only pair of consecutive blank lines in `CHANGELOG.md`,
    `README.md`, `TODO.md`, `CONTRIBUTING.md` or any page under `docs/`,
    and it is what markdownlint MD012 names
  - **Goal**: Drop one of the two, leaving the single blank line every
    other block in the file is separated by
  - From: Code Review Override - The Third Reader and What Pins It
- [x] Pin the `--stats` help line to the keys it undertakes to name
  - **Issue**: this is the second time that help line drifted from
    `docs/options.md` and the second time a reader caught it rather than a
    test. 2.9.0 reworded it and stopped naming the tallies, the review
    after it found that by reading, and 3.0.0 put `cells` and `open` back.
    Nothing asserts either place names them: a run prints
    `cells 169   open 73`, and a third rewording that drops `cells` from
    `python -m py_maze --help` leaves all 857 tests passing.
    `test_the_help_text_says_which_options_belong_to_which_mode` at
    `test_py_maze.py:3124` already reads `--help` and asserts what is in
    it, so the pattern to follow is in the file
  - **Goal**: Assert that the `--stats` help line names `cells` and `open`,
    the two keys it sets out to explain, and that the `--stats` row on
    `docs/options.md` names them as well, so the two places a reader of the
    flag looks stay in step without a third reader comparing them by hand
  - From: Code Review Override - The Third Reader and What Pins It
- [x] **Sentinel Paths**: Pin the re-export the major version promises
  - **Issue**: the `## [3.0.0]` entry promises that `py_maze.UNSEARCHED`,
    `py_maze.solving.UNSEARCHED` and `from py_maze.analysis import
    UNSEARCHED` are all the one object, which is the whole of what keeps
    code written against 2.9.0's import path working. No test says so. The
    `__all__` comparison at `test_py_maze.py:7749` passes on sets of names,
    so it would go on passing if `py_maze/analysis.py` built its own
    `_Unsearched()` again: the two sentinels would then compare unequal
    under `is`, and `maze_stats(grid, py_maze.analysis.UNSEARCHED)` would
    take the other module's object for a real route and raise
    `TypeError: object of type '_Unsearched' has no len()` out of
    `solution_runs`. The only tests that name the sentinel,
    `test_py_maze.py:4136` and `test_py_maze.py:4479`, reach it as
    `py_maze.UNSEARCHED` and never touch the other two paths
  - **Goal**: Assert the three import paths are one object, beside the test
    that compares the modules' `__all__` against the package's
  - From: Code Review Override - The Third Reader and What Pins It
- [x] Guard the two shapes 3.0.1 repaired by hand
  - **Issue**: both `### Fixed` entries in `## [3.0.1]` repaired one
    instance and left nothing watching for the next. The collapsed
    continuation was a 144-character line in a file whose next longest is
    85, and the entry records how it got there: the backslash and the
    newline "had arrived as seventeen spaces", which is a tooling artefact
    rather than a typo and will arrive that way again. The doubled blank
    line is cited against markdownlint MD012, and no markdownlint runs
    here: `.github/workflows/tests.yml:44` is `python -m unittest
    discover -v` and is the only check in either workflow. The entry says
    of the first "The test passed either way, so nothing reported it",
    which is still true of the file as it stands. The other two items in
    the same override each got a test; these two got none
  - **Goal**: Assert the two shapes the way the suite already asserts the
    documentation it reads - a check that no line of `test_py_maze.py`
    runs past the 85 characters the file keeps to, and a check that none
    of `CHANGELOG.md`, `README.md`, `TODO.md`, `CONTRIBUTING.md` or the
    pages under `docs/` carries two blank lines in a row, which is the
    pair MD012 names and which this review confirmed is absent from all
    of them today. `TestDevelopmentFileTree` at `test_py_maze.py:8818` is
    the pattern for a test that reads the repository's own files
  - From: Code Review Override - What 3.0.1 Said About Its Own Two Lines
- [x] Drop the duplicate sentinel assertion and the import under it
  - **Issue**: `test_py_maze.py:7824-7827` checks the same identity twice.
    `from py_maze.analysis import UNSEARCHED` is a `getattr` on the
    module, so `assertIs(UNSEARCHED, py_maze.UNSEARCHED)` at 7826 and
    `assertIs(py_maze.analysis.UNSEARCHED, py_maze.UNSEARCHED)` at 7827
    cannot disagree: no state exists in which one passes and the other
    fails. The import that feeds the first is also the only
    function-level import in the 9,300 lines of the suite, every other
    test reaching the package through the module-level `import py_maze`
  - **Goal**: Keep the three asserts if the `from ... import` form is
    meant to be exercised as a form, and say so in the comment, since
    nothing else in the file does it; otherwise drop the local import and
    the assert it feeds and leave the two module-attribute asserts, which
    are the two distinct paths
  - **Outcome**: the three asserts are kept and the comment now says why.
    The `from py_maze.analysis import UNSEARCHED` form is the line a
    caller written against 2.9.0 carries, and the form `## [3.0.1]` names
    as one of the three things the test holds, so it is exercised as a
    form; the comment records that it is a form rather than a third path,
    and that the name it binds cannot disagree with the assert two lines
    below it
  - From: Code Review Override - What 3.0.1 Said About Its Own Two Lines
- [x] Sentinel Paths 1 - the entry names the one call the mismatch leaves
  working
  - **Issue**: `CHANGELOG.md:40-43` says that an `analysis` module which
    built its own `_Unsearched()` again would make
    `maze_stats(grid, py_maze.analysis.UNSEARCHED)` "take the other
    module's object for a real route and raise `TypeError: object of type
    '_Unsearched' has no len()` out of `solution_runs`". That call is the
    one that would still work. `maze_stats` is defined in
    `py_maze/analysis.py:128` and tests `path is UNSEARCHED` at
    `analysis.py:157` against the sentinel `analysis` itself holds, so
    handing it `py_maze.analysis.UNSEARCHED` matches and takes the
    solved-here branch. Reproduced by making that mutation: the named
    call returned `solution: 130` for an 11x11 maze, and it was
    `maze_stats(grid, py_maze.UNSEARCHED)` - the package path, which is
    `solving`'s object - that raised the quoted `TypeError`. The direction
    is the point of the entry: it is the receiving module that misreads a
    sentinel it did not make, so the caller named has to be the one
    holding the other module's object
  - **Goal**: Name the call that fails. The exception text and
    `solution_runs` are right and the test at `test_py_maze.py:7816` is
    right; only the argument in the entry is the wrong one of the two.
    `## [3.0.1]` is tagged and published, so correct it the way `## [3.0.0]`
    corrected `## [2.9.0]` - a dated blockquote over the entry saying what
    the prose got backwards - rather than by rewriting the released text in
    place
  - From: Code Review Override - The Third Reader and What Pins It
- [x] Collapsed Continuation 1 - the precedent the entry cites is neither
  where nor what it says
  - **Issue**: `CHANGELOG.md:55-56` justifies the re-wrap by "the same
    two-context `with` in `read_key`", and both halves of that are wrong.
    There is a public `read_key` at `py_maze/keys.py:60`, which is where
    the name sends a reader, and it contains no `with` statement and no
    line continuation; no module under `py_maze/` carries a continuation
    at all. The precedent is `TestPosixInput.read_key` at
    `test_py_maze.py:669`, a test helper, and it wraps three contexts -
    `termios`, `tty` and `standard_input` - not two. The archived item
    this entry came from named `test_py_maze.py:676`, a file and a line,
    and the entry kept the bare name
  - **Goal**: Cite the helper by file, or cite the convention instead of
    one instance, since thirty-two `with` statements in the file open with
    a trailing backslash at the same `+8` continuation indent the fix
    used. Correct it under a dated blockquote as above rather than in the
    released text
  - From: Code Review Override - The Third Reader and What Pins It
- [x] Read the shape of the two root documents the checks leave out
  - **Issue**: `TestRepositoryTextShape.DOCUMENTS` at `test_py_maze.py:9576`
    names `CHANGELOG.md`, `README.md`, `TODO.md` and `CONTRIBUTING.md`, and
    `documents()` at 9578 adds every page under `docs/`. The repository root
    carries six Markdown documents; the two left out are `DESIGN_LANGUAGE.md`
    and `KNOWN_BUGS.md`, both tracked. Neither is a file nothing else reads:
    `DESIGN_LANGUAGE_PATH` is a path constant at `test_py_maze.py:66` and
    `TestDesignLanguage` recomputes the palette out of it, and
    `CONTRIBUTING.md:214` names editing `DESIGN_LANGUAGE.md` as one half of
    changing how the site looks, so the runs that edit the pages edit it as
    well. `KNOWN_BUGS.md` is the file a code review appends to, which makes
    it the one document written by the call that would otherwise be reading
    it for this shape. Both are clean today, so nothing fails now; what
    makes it worth queueing is that `CONTRIBUTING.md:225-226` and
    `docs/development.md:152-153` now write the four-document list down as
    what the suite reads, so the omission reads as settled rather than as
    unfinished
  - **Goal**: Add both names to `DOCUMENTS` and correct the two prose lists
    that enumerate it. While there, `documents()` re-implements
    `TestDocumentationSite.published_pages()` at `test_py_maze.py:8923`
    exactly - `os.listdir(DOCS_DIR)` filtered on `.endswith('.md')` - so the
    page enumeration now has two definitions; lift it to a module-level
    helper beside `read_project_file` if the second reader stays
  - From: Code Review Override - What the Two Shape Checks Do Not Read
- [x] Read the width of the package, or say why only the suite is read
  - **Issue**: `test_no_line_of_the_suite_runs_past_the_width_it_keeps_to`
    at `test_py_maze.py:9601` reads `SUITE_PATH` and nothing else. The
    defect it guards is not a property of that one file: a line continuation
    that arrives as whitespace leaves a long line of valid Python wherever
    it is written, and the eighteen modules under `py_maze/` are edited by
    the same runs - `## [3.0.0]` touched six of them - with nothing reading
    their width. No module under `py_maze/` carries a continuation today, so
    there is nothing there to collapse yet, which is why this is coverage
    rather than a defect. It is worth settling now because the two numbers
    already disagree: `CONTRIBUTING.md:129-130` asks for "lines under 80
    characters" and `py_maze/game.py:132` is exactly 80, so a package-side
    check has something to report the moment it is written
  - **Goal**: Either read the package's width beside the suite's, under a
    constant of its own since 80 and 85 are different numbers, and reconcile
    `py_maze/game.py:132` with whichever number is chosen; or state in
    `CONTRIBUTING.md` that the 85-character check is the suite's alone and
    that the package's width is left to a reader, so the asymmetry is a
    decision rather than a gap
  - From: Code Review Override - What the Two Shape Checks Do Not Read
- [x] The blank-line check reads inside fenced code blocks
  - **Issue**: `test_no_document_carries_two_blank_lines_in_a_row` at
    `test_py_maze.py:9612` reads every line of every document, fenced code
    included, with no fence state at all. Two blank lines between top-level
    definitions is what PEP 8 asks for and what every module under
    `py_maze/` does, so a `python` example showing two functions cannot be
    written in the repository's own style without failing the suite - and
    that example is the one `CONTRIBUTING.md:155-156` tells a contributor to
    write, a module with "the carving function in it, its own `__all__` and
    a module docstring". `docs/library.md` carries 13 fenced blocks and
    `docs/scripting.md` 8, and no page shows a top-level `def` yet, which is
    the only reason this passes today
  - **Goal**: Skip the lines inside a fenced block, tracking the fence the
    way a Markdown reader does: a line opening with three or more backticks
    or tildes toggles, and a closing fence matches the opening character and
    is at least as long. Keep the message naming the file and the line.
    Exercise both halves - a fenced `python` block with two blank lines
    between two definitions passes, and a doubled blank in the prose around
    it still fails. The comment at `test_py_maze.py:9613` names markdownlint
    MD012 as the shape being read, so settle what MD012 does inside a fence
    and make the comment say it, since that comment is where a later reader
    takes the rule from
  - From: Code Review Override - What the Two Shape Checks Do Not Read
- [x] Read the repository root back, so the six-document list cannot drift
  - **Issue**: `TestRepositoryTextShape.DOCUMENTS` at `test_py_maze.py:9665`
    names six documents, and three places now state that this is every
    Markdown document the repository root carries: the comment above it at
    `test_py_maze.py:9657-9664`, `CONTRIBUTING.md:233` and
    `docs/development.md:155-156`. Nothing reads the root to hold it there.
    Both other halves of this same change got that guard - `docs/` has
    `test_no_page_is_published_without_being_listed_here` at
    `test_py_maze.py:9015`, holding `published_pages()` against `PAGES`, and
    the package walk got a found-nothing guard at `test_py_maze.py:9727` -
    so the root is the one enumeration left hand-written with a claim of
    completeness written over it. The file that makes it concrete is named
    in this repository's own code review instructions: a review writes
    `KNOWN_RISKS.md` beside `KNOWN_BUGS.md`, and the turn that first does
    leaves a root document the shape check never reads while three places
    say it reads all of them. `TestDevelopmentFileTree.EXPECTED` at
    `test_py_maze.py:8934` is not the backstop either: it omits
    `DESIGN_LANGUAGE.md` and `KNOWN_BUGS.md`, and it only checks that what
    the tree draws exists, never that what exists is drawn
  - **Goal**: Read `*.md` out of `PROJECT_ROOT` and hold what is found
    against `DOCUMENTS`, in the shape `published_pages()` at
    `test_py_maze.py:154` already sets beside it. Decide while there whether
    `TestDevelopmentFileTree.EXPECTED` should come from the same helper
    rather than from a second hand-written tuple
  - From: Code Review Override - What 3.0.3 Left Unpinned
- [x] Restore the blank line the suite lost where it says two belong
  - **Issue**: `test_py_maze.py:9888` leaves one blank line between the end
    of `TestDoubledBlankLineReading` and `if __name__ == '__main__':` at
    9889. The file carried two there before this change, and every other
    top-level construct in it is separated by two, or by two above the
    comment attached to it. PEP 8 asks for two after a class or function
    definition, which is `pycodestyle` E305, and the comment this same
    change wrote at `test_py_maze.py:195-196` states that rule as the
    reason the fence exemption exists at all. Nothing in the repository
    lints Python, so the suite passes at 876 tests and no reader of the
    rendered output is affected; what is wrong is that the one file arguing
    the rule is the one file breaking it
  - **Goal**: Add the second blank line back
  - From: Code Review Override - What 3.0.3 Left Unpinned
- [x] A fence inside a blockquote opens nothing
  - **Issue**: the fence pattern at `test_py_maze.py:216` allows leading
    whitespace and nothing else, so a fence written inside a blockquote
    opens no block and the lines under it are read as prose. The exemption
    `doubled_blank_lines()` exists to provide therefore stops at the quote
    marker, which is the one construct this repository writes most of:
    `CHANGELOG.md` records every correction as a dated blockquote, and
    `TODO.md` and `.claude/user-note.md` carry long runs of them. Confirmed
    against the repository as it stands - no document carries a blockquoted
    fence today and all 20 the check reads have balanced fences, so nothing
    fails now and this is coverage rather than a defect
  - **Goal**: Either strip a leading run of quote markers before matching a
    fence and keep the fence state per quote depth, or say in the helper's
    comment that a blockquoted fence is deliberately not read and why, so a
    later reader does not take the silence for coverage. The twelve cases
    in `TestDoubledBlankLineReading` at `test_py_maze.py:9758` have no
    blockquote among them either way
  - From: Code Review Override - What 3.0.3 Left Unpinned
- [x] An unclosed fence turns the check off for the rest of its document
  - **Issue**: `doubled_blank_lines()` at `test_py_maze.py:188` keeps a
    fence open to the end of its input when no close arrives, and
    `test_an_unclosed_fence_reads_to_the_end_of_the_document` at
    `test_py_maze.py:9881` fixes that as the intended reading. What is not
    tested is the consequence: one stray opening fence in `CHANGELOG.md`,
    the document most likely to gain one now that its own newest entry is
    prose about fences, and every doubled blank line below it goes
    unreported with the suite still green. A check that stops reading is
    worse than one that reports the wrong line, because the second kind is
    noticed. Confirmed balanced in all 20 documents today, so this is a
    silent failure waiting on a typo rather than a live one
  - **Goal**: Hold each document to closing every fence it opens, either by
    having `doubled_blank_lines()` report an unclosed fence or by a test of
    its own over `documents()`. Keep the end-of-document reading exactly as
    it is - what is missing is somebody noticing that it happened
  - From: Code Review Override - What 3.0.3 Left Unpinned
- [x] **Version Counter Drift**: Move the version to a PEP 440 pre-release
  counter
  - **The version claims three major releases of a package that has never been
    published.** `py_maze/version.py` reads `__version__ = '3.0.4'` with no
    pre-release marker at all, so the number says released and stable while
    there is no registry record and nothing depending on it.
  - **Write `1.0.0a1`**: a first pre-release of the release being worked
    towards. The string lives in `py_maze/version.py`, which `pyproject.toml`
    reads through `version = { attr = "py_maze.__version__" }`, so that module
    is the one to edit and the manifest needs no change at all. Then this
    run's `CHANGELOG.md` heading, and nowhere else.
  - **The old numbers do not travel, because PEP 440 has nowhere to put
    them.** A pre-release segment holds exactly one number:
    `1.0.0-alpha.3.0.4` is not a version Python accepts, and it is rejected
    rather than normalized. Record `3.0.4` in the entry as the version the
    project is coming from, and let the counter be a counter.
  - **Write the normalized form, `1.0.0a1`.** `1.0.0-alpha.1` is the same
    version to the tooling and a different string to a reader, so the module
    attribute and the changelog heading must both read `1.0.0a1` exactly or
    they will look like they disagree.
  - **Never reach for `.dev`, `.post` or a `+local` segment** to carry what
    the counter cannot hold. Each already means something specific, and a
    version carrying a local segment cannot be published at all.
  - **This is not a release.** It re-expresses where the project is, so it
    earns no step of its own. Items completed alongside it advance the counter
    once, to `1.0.0a2`, whatever size they earned - the counter has nowhere to
    record a size, and the size is already written in the entry.
  - **Every other mention of `3.0.4` is history** - a past entry, a note, a
    review file naming what shipped - and history is not corrected. Do not
    rewrite a heading or a `- From:` line that names an old version: the two
    have to match word for word, and editing one of the pair breaks the item
    mid-run.
  - **Say in the entry why the version looks smaller than yesterday's**, and
    **leave the three existing tags alone.** The new version sorts below every
    tag the repository carries, and a reader who meets that with no
    explanation goes looking for a mistake. Name the old form and the new one.
    Do not delete, move or re-tag anything.
  - From: Version Scheme Override - re-express the version under PEP 440
- [x] Version Counter Drift 1: the roadmap sections still promise patch,
  minor and major version updates
  - **Issue**: Thirteen section intros in this file weigh a section's items
    as a version step the counter no longer has. `## Fixes and Hardening`
    and `## Project Infrastructure` call theirs "a patch version update",
    `## Library Packaging and Public API` calls its own "a major version
    update", and ten more sections say patch or minor the same way.
    `py_maze/version.py` and `CONTRIBUTING.md` now say the opposite in
    terms: a pre-release segment holds exactly one number, the counter
    advances by one for any change that earns a version whatever its size,
    and the size is recorded in that run's changelog entry. This is the file
    a run reads first, so the next run finishing a `## Gameplay
    Enhancements` item is told by that section's own intro to move a minor
    `1.0.0aN` has nowhere to put. The completed item named `CHANGELOG.md`,
    `CONTRIBUTING.md` and `docs/development.md` and left this file out, and
    this prose is not history - it is standing instruction for work that has
    not been done yet
  - **Goal**: Rewrite each of the thirteen intros to say what finishing a
    section's items does to the counter - advances it by one - and that the
    size of the change is written in the changelog entry instead. Leave the
    section headings and every `- From:` line exactly as they are: the items
    that name them have to match word for word, and editing one of the pair
    breaks the item mid-run. `## The Documentation Site` and
    `## Documentation and Chores` say "None of these move the version",
    which is still true and needs no edit
  - From: Version Scheme Override - re-express the version under PEP 440
- [x] The counter counts up to a version `CHANGELOG.md` already carries
  - **Issue**: `py_maze/version.py`, `CONTRIBUTING.md`,
    `docs/development.md` and the top of `CHANGELOG.md` all describe
    `1.0.0aN` as counting up to a first release that has not happened yet,
    and `CHANGELOG.md` carries `## [1.0.0] - 2025-12-25` around 2300 lines
    below the sentence that says so. The destination string is already
    taken. When a run eventually writes `__version__ = '1.0.0'`,
    `test_the_changelog_documents_the_version` is satisfied by that 2025
    heading, so the one guard tying the version to an entry stops requiring
    the release's own entry, and the file then carries two `## [1.0.0]`
    headings that neither a reader nor the heading regex can tell apart.
    `packaging` confirms the ordering: `Version('1.0.0a1')` sorts below both
    `Version('1.0.0')` and `Version('3.0.4')`
  - **Goal**: Decide what the destination is and write it into the same
    documents: either the core the counter climbs to is not `1.0.0` because
    that number is spent, or the 2025-12-25 entry is marked as the old
    scheme's `1.0.0` so that a reader and a regex can both tell the two
    apart. Then tighten `test_the_changelog_documents_the_version` so it
    holds the version against the entry a run just wrote rather than against
    any heading in the file. Note while doing it that `CONTRIBUTING.md` now
    sends documentation and chores to an `Unreleased` heading, so "the first
    heading in the file" is not the test to write
  - From: Code Review Override - what the new counter left behind
- [x] The scheme test passes on the string `PEP 440` alone
  - **Issue**: `test_the_documents_name_the_scheme_the_version_is_in` asserts
    only that `PEP 440` appears in each of three documents. Its own comment
    names the drift it guards - "a later edit reaching for 'patch' or
    'minor' out of habit" - and that drift passes it: write "bump the minor
    for a new option" into `CONTRIBUTING.md` and the PEP 440 link is still
    there, so the test stays green. It fails only if a whole scheme section
    is deleted. `TODO.md` carries exactly that drift in thirteen places
    today, and is not among the documents the test reads
  - **Goal**: Hold the scheme documents to the absence of the version-weight
    vocabulary as well as to the presence of the link, naming a "patch
    version", "minor version" or "major version" in prose about how this
    project numbers itself as the failure. Then decide whether `TODO.md`
    joins `SCHEME_DOCUMENTS`: its intros are the prose a run acts on, which
    makes it the document where the drift costs most, and reading it would
    have caught the item above
  - From: Code Review Override - what the new counter left behind
- [x] `SUITE_PATH` is defined and read nowhere
  - **Issue**: `SUITE_PATH` in `test_py_maze.py` sits in the block of
    root-file path constants, and no line of the suite reads it.
    `test_no_line_of_the_suite_runs_past_the_width_it_keeps_to` orphaned it
    by moving onto `past_the_width('test_py_maze.py', ...)`, which names the
    file relatively and lets `document()` build the path. It is the block
    this turn added `CHANGELOG_PATH` to, so a later run reaching for the
    suite's own path finds a constant that looks current and is read by
    nothing
  - **Goal**: Delete `SUITE_PATH`, or say in a comment beside it that the
    width checks name their files relatively through `document()` and the
    constant is kept for readers rather than read. Deleting it is the smaller
    answer, since `documents()` already writes the suite's name as a string
  - From: Code Review Override - what the new counter left behind
- [x] **Unreleased Heading Shape**: Nothing exercises the `Unreleased` heading
  `CONTRIBUTING.md` now asks for
  - **Issue**: `CONTRIBUTING.md` tells a contributor that documentation and
    repository chores "advance nothing at all and go under `Unreleased`".
    `CHANGELOG.md` has never carried an `Unreleased` heading, no test
    recognizes one, and Keep a Changelog spells it `## [Unreleased]` with no
    date where every other heading in the file reads
    `## [x.y.z] - YYYY-MM-DD`. The first run to follow the advice writes a
    heading shape nothing in the repository has seen
  - **Goal**: Exercise the advice or drop it. Either show the shape in
    `CONTRIBUTING.md` and have the suite accept a dateless `## [Unreleased]`
    heading above the version entries while still requiring `__version__`
    among the dated ones, or say instead that chore work is recorded in the
    next version's entry, which is what every run has actually done
  - From: Code Review Override - what the new counter left behind
- [x] Re-wrap the docstring line `py_maze/version.py:18` left short
  - **Issue**: Splitting the version docstring's second paragraph left
    `A pre-release segment holds exactly one number, which` on a line of 53
    characters where every other line of that paragraph fills to 70. The
    sentence reads as though it were deliberately broken for emphasis, which
    it was not - it is where the new paragraph above it was cut in
  - **Goal**: Re-wrap the paragraph to the width the rest of the docstring
    keeps to. No wording changes
  - From: Code Review Override - what the new checks do not hold
- [x] Version Counter Drift 2: nothing holds the road map prose to existing
  - **Issue**: `road_map_prose()` is read by exactly one assertion,
    `test_the_road_map_weighs_no_section_as_a_version_step`, which compares
    its weights against `[]`. An empty result passes it. The same blind spot
    on the scheme documents was closed on purpose - `scheme_prose()` coming
    back empty fails `test_the_documents_name_the_scheme_the_version_is_in`,
    because the PEP 440 presence test reads the same span - and `TODO.md` has
    no second reader to do that. Rewrite the thirteen section intros as
    blockquotes, indent them under their headings, or rename `## Current` to
    `## Current Items`, and `road_map_prose()` returns nothing while the
    check reports zero weights and stays green. The prose this file is held
    to is the prose a run reads before it writes a version, so a guard that
    passes once that prose stops being read is the one way this check fails
    quietly
  - **Goal**: Give the road map the second reader the scheme documents have.
    Assert that `road_map_prose()` is non-empty, or better, that every themed
    section between `## Current` and `## Complete` contributes prose of its
    own, so a section whose intro was deleted or reshaped fails by name
    rather than by silence
  - From: Version Scheme Override - re-express the version under PEP 440
- [x] Unreleased Heading Shape 1: the shape check accepts any bracketed label
  - **Issue**: `test_the_changelog_heads_every_entry_one_of_the_two_shapes`
    reports only headings where `CHANGELOG_HEADING` did not match at all, and
    its message names two shapes - `## [x.y.z] - YYYY-MM-DD` and the dateless
    `## [Unreleased]`. The pattern's version group is `([^\]]+)`, so any text
    in brackets is a third shape that passes: `## [TBD]`, `## [next]`, or a
    real entry whose date was forgotten. A forgotten date is caught only
    while that entry is the newest, because
    `test_the_changelog_documents_the_version` reads the dated entries alone
    and an older entry losing its date is reported by nothing. This is the
    check written to catch a shape the repository had not seen, and it is the
    one shape it does not catch
  - **Goal**: Hold a heading to the vocabulary the message already names: the
    `UNRELEASED_ENTRY` label with no date, or a version with a date. The
    deliberate `## [1.0.0 under semver]` heading has to keep passing, so the
    allowance for it is explicit and named rather than a side effect of the
    pattern being loose - which also means it is the only one, and a fourth
    label coined later fails until somebody writes it down
  - From: Code Review Override - what the new counter left behind
- [x] The changelog's newest-first order is assumed and never checked
  - **Issue**: `test_the_changelog_documents_the_version` reads
    `dated[0].version`, which is the first dated entry in file order and the
    newest only because Keep a Changelog writes a file newest-first. Nothing
    in the suite holds `CHANGELOG.md` to that order. A run that appends its
    entry at the bottom instead of the top fails the check with "the newest
    dated entry is the version the package is on", which sends a reader after
    a missing entry that is present and misplaced; and two entries swapped
    anywhere below the first are reported by nothing at all
  - **Goal**: Assert that the dated entries descend by date, so the order the
    version check depends on is the order something holds the file to, and so
    the version check's own failure means what it says
  - From: Code Review Override - what the new checks do not hold
- [x] Two readers of `CHANGELOG.md` disagree on what starts an entry
  - **Issue**: `changelog_entries()` takes any line starting `## ` as an
    entry heading, so it reports a bracketless `## Unreleased` as a heading
    it could not read. `scheme_prose()` ends the preamble on the first line
    starting `## [` instead, so the same heading does not end it: the
    preamble swallows that section's body, and
    `test_no_scheme_document_weighs_a_change_as_a_version_step` fails on
    whatever the body says about a patch or a minor change, with a message
    about where the size of a change is recorded. Two tests then fail for one
    mistake and the louder one describes the wrong thing. `## Unreleased` is
    the likely spelling to meet, because it is `## [Unreleased]` written from
    memory
  - **Goal**: Read a level 2 heading one way for both. Have `scheme_prose()`
    end the CHANGELOG preamble on the same condition `changelog_entries()`
    recognizes, so an unreadable heading is reported by the check that is
    about heading shape and by that check alone
  - From: Code Review Override - what the new checks do not hold
- [x] Carry the same measurements in the JSON document under a `stats` key
  when `--stats` is given, so a script reads them rather than parsing the
  printed lines
  - From: Maze Analysis and Statistics
- [x] Report the share of the maze the solution walks through, which is what
  separates a maze that is mostly one long corridor from one that is mostly
  wrong turns
  - From: Maze Analysis and Statistics
- [x] Measure a braided maze before and after braiding in the same run, so
  `--braid 0.25 --stats` says how many dead ends were opened rather than how
  many are left
  - From: Maze Analysis and Statistics
- [x] Add a difficulty score built from the measurements above, documented
  as what it is made of rather than as a number to trust, so `--stats` says
  something a player understands
  - From: Maze Analysis and Statistics
- [x] Write `docs/analysis.md` covering the measurements and what each one
  means for a maze, and add it to `docs/_data/nav.yml` and the README's
  documentation table
  - From: Maze Analysis and Statistics
- [x] Compare the three carving algorithms in the documentation with the
  measurements rather than with prose, so "Prim's dead ends are short" is a
  number a reader can check
  - From: Maze Analysis and Statistics
- [x] Add a quest mode: an inventory the player fills from the maze, where
  what is carried is what opens the way on, so a maze is played for what is
  in it rather than only for the way out
  - **Door**: closed until the matching item is carried, and opening one
    reaches the next stage or the next part of the maze
  - **Box**: holds an item, so one pickup leads to another
  - Each is drawn with its own marker, refused by the save format the way
    an unknown character already is, and carried through the JSON document
    so a document round trips a quest maze as it does a plain one
  - From: Gameplay Enhancements `->` New Game Modes
- [x] **Wrapped Foot**: Add a non-playable character to quest mode that
  hands out a hint on the task in front of the player, shown on its own key
  the way the hint along the solution already is
  - It says what the next step of the quest is rather than where the exit
    is, so it is a second kind of hint rather than a second way to ask for
    the first
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Write `docs/modes.md` covering each mode, its options and its markers,
  add it to `docs/_data/nav.yml` and the README's documentation table, and
  add the new names to `py_maze/__init__.py` and the tables in
  `docs/library.md`
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Wrapped Foot 1
  - **Issue**: On a real Windows console whose rows the frame exactly
    fills, quest mode loses the `start` marker off the top of the screen.
    At 80 by 18 it is gone from the first frame, before the guide is ever
    asked: `QUEST_CONTROLS_LINE` is 88 characters, so an 80 column console
    carries it onto a nineteenth row that an eighteen row console does not
    have, and the write scrolls the buffer. At 100 by 18 the first frame is
    clean and the first guide answer breaks it, the answer being 104
    characters where the controls line is 88 - and there the damage
    persists: the screen is left holding two tallies, one stale and frozen,
    with the guide's answer stranded on the blank spacer's row above the
    controls line, because the spacer never changes and so is never
    rewritten. Asking again does not repair it. `fit_frame` cuts the frame
    by comparing `len(lines)` against `size.lines`, which counts a wrapped
    line as one row. The plain game does the same thing at 60 columns, so
    the fault predates quest mode; the 88 character controls line is what
    brought it to the standard 80 column console. Measured with
    `.tmp/ui-ux/drive_1_0_0a5.py` reading the screen buffer back, 4 of 35
    checks failing, all four on those two consoles
  - **Goal**: Resolve to [wrapped-foot.prompt.md](.claude/prompts/wrapped-foot.prompt.md)
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Pin the frame's rendered height in the suite
  - **Issue**: Nothing in the suite measures how many console rows a frame
    occupies, as opposed to how many lines it holds, so the whole class of
    fault above is invisible to it. `TerminalScreen` models a screen that
    never wraps
  - **Goal**: Add the helper the fix introduces - the rows a frame occupies
    given a terminal width - as a pure function, and test it against a
    table of widths: the quest controls line at 88 characters over 60, 80,
    88, 100 and 120 columns, and the guide's answer at 104 over the same,
    asserting `fit_frame` gives up a maze row whenever the foot wraps
  - From: UI/UX Override - the quest foot wraps a console it was fitted to
- [x] A shut door is drawn lighter than the wall it stands in
  - **Issue**: Rendered in Consolas at the console's default 8 by 16 cell
    and inspected as pixels, `+` reads as a corridor junction rather than
    as a shut door. It sits centred in its cell with four thin arms where
    the `*` wall sits high with six, so the door is the *lighter* mark of
    the two and a cell holding one scans as more passable than a wall,
    which is the opposite of what it means. `&` and `@` are the closest
    pair in the set, both being full-cell rounded masses, but they are
    never adjacent in a maze and are told apart in place. Nothing is
    mis-rendered: all four markers are ASCII and came back off the buffer
    as themselves
  - **Goal**: Either draw a shut door with a glyph that reads as heavy as a
    wall, or name the convention where the player sees it - the controls
    line already names the keys, and `docs/modes.md` has a markers table
    that could say "a `+` is a door you cannot pass yet"
  - From: UI/UX Override - the quest foot wraps a console it was fitted to
- [x] Settle the repository on one line ending
  - **Issue**: The `1.0.0a5` commit rewrote 23 tracked text files from LF to
    CRLF while the files it did not open stay LF: `py_maze/chase.py`,
    `grid.py`, `generation.py`, `solving.py`, `analysis.py`, `keys.py`,
    `__main__.py` and `py_maze/algorithms/`. `docs/modes.md`, created by
    that same commit, is LF, so the two endings now meet inside one
    release. There is no `.gitattributes` to decide it, so the split is
    whichever files a run happened to edit. The cost is already
    paid: `git show v1.0.0a5` reports 25,113 insertions against a real
    2,741, so the release cannot be read without `--ignore-cr-at-eol`, and
    every later run that edits one of the remaining LF files moves the line
    again
  - **Goal**: Add a `.gitattributes` naming one ending for the repository -
    `* text=auto eol=lf` is the usual choice for a package published to
    PyPI - renormalize the tree in a single commit of its own so the
    renormalization never sits inside a release diff, and say in
    `docs/development.md` which ending the repository keeps
  - From: UI/UX Override - the quest foot wraps a console it was fitted to
- [x] Exercise the branch that shortens a quest that will not fit
  - **Issue**: `place_quest` has a branch for the stage it cannot hide a box
    for: it drops that door and every later one, leaving the stages that did
    fit rather than a chain with a break in it. Nothing reaches it. Over
    6,021 quests laid across seeds 1 to 299, sizes 3x3 to 16x20 and 1, 3, 5
    and 9 stages, `box_spot` never once answered None, so neither that
    branch nor the `fresh or region - ...` fallback above it (0 of 3,588
    stages) has ever run - and `TestPlaceQuest` does not construct the
    condition directly either. The branch that decides whether a small maze
    gets a playable quest or an unfinishable one is the only part of the
    placement no test and no run has executed
  - **Goal**: Drive `place_quest` against a maze with no room to hide a
    later box - a hand-written grid, or `box_spot` patched to answer None at
    a chosen stage - and assert what the docstring promises: the doors left
    are numbered 1 to n with no gap, every one of them has its box, and
    `finish_quest` still walks it
  - From: UI/UX Override - the quest foot wraps a console it was fitted to
- [x] **Loaded Chain Seed**: Give a quest laid into a loaded maze a
  seed to come from
  - **Issue**: `build_maze` threads `generator.random` into `mode_content`
    for a generated maze, so the chain a seed lays is the chain that seed
    has always laid. The `--load` branch passes no `rng` at all, so
    `place_quest` falls back to the global `random` module:
    `python -m py_maze --load maze.txt --mode quest --seed 5` laid six
    different chains in six runs of that one command. A loaded picture is
    the only maze in the project whose contents cannot be reproduced
  - **Goal**: Decide which seed governs content laid into a loaded maze -
    `--seed` where the run gave one, the seed the file records where it did
    not, fresh randomness where there is neither - say so beside the "it is
    neither resized nor re-seeded here" comment that currently answers only
    for the grid, and pin it with a test that loads one picture twice under
    the same seed and gets the same chain
  - From: UI/UX Override - the quest foot wraps a console it was fitted to
- [x] A cut window is drawn as though it were the whole maze
  - **Issue**: `fit_frame` gives up a maze row to a wrapped foot and keeps
    the head and foot whole, so `start` is printed directly above the first
    row drawn and `end` directly below the last whether or not those are
    the maze's own edges. Read off real consoles at 60x18 plain, seed 2024:
    with the player at the top the screen held maze rows 0 to 11 and `end`
    sat under `*         * *`, an interior corridor row, with the bottom
    wall and the exit gap in it off screen; after 19 moves to the foot the
    screen held rows 1 to 12, the exit came back and `start` sat over
    `* *     *   *` with the entrance off screen instead. Both markers sit
    flush against a maze row either way, so nothing says the maze was cut.
    The same shows at 100x18 in quest mode while the guide answers: the
    answer's second row costs the bottom wall, and the exit leaves the
    screen for as long as the answer is up
  - **Goal**: Resolve to [cut-window-markers.prompt.md](.claude/prompts/cut-window-markers.prompt.md)
  - From: UI/UX Override - the cut window, the stale quit row and the door glyph
- [x] The ending leaves the tail of a wrapped controls line below it
  - **Issue**: `MazeGame.render` calls
    `wipe_rows(len(lines), len(self.drawn_lines), size)` with two line
    counts, and `wipe_rows` addresses screen rows with them. A frame
    carrying a wrapped line stands one row taller than it has lines, so the
    wipe stops a row short of the old frame's last row and what was there
    survives. On a 60x18 console, quitting left row 17 of the screen
    holding ` quit.` below `Moves: 4`. It reproduces without a console in
    the suite's own `TerminalScreen`; the reason 1108 tests miss it is that
    `TestPlayScreenOnANarrowTerminal` replays `session.played()`, which
    leaves the ending out
  - **Goal**: Resolve to [wipe-rows-counts-lines.prompt.md](.claude/prompts/wipe-rows-counts-lines.prompt.md)
  - From: UI/UX Override - the cut window, the stale quit row and the door glyph
- [x] A shut door has nothing on screen to say it is shut
  - **Issue**: the documentation this turn added to `docs/modes.md`,
    `docs/playing.md` and `docs/CHEATSHEET.md` is not on the console. Read
    back at 80x18, the pre-play screen carries the maze, `seed: 2024` and
    the play prompt, and every play frame carries the maze, the tally and
    the controls line. None of the five name a marker, so a player meeting
    `+` for the first time has only the glyph, and the glyph is lighter
    than the `*` beside it - four thin arms centred in the cell against a
    heavier six - so the cell scans as more passable than a wall
  - **Goal**: draw a shut door as `#` rather than `+`. It is ASCII, it is
    not taken (`*`, ` `, `o`, `.`, `~`, `?`, `$`, `X`, `+`, `&`, `@` are),
    it is the one common ASCII glyph that reads heavier than the asterisk
    wall, and it needs no room on the controls line, which this turn just
    shortened to fit 80 columns. Change `DOOR_MARKER` in
    `py_maze/rendering.py` and the three doc tables with it
  - From: UI/UX Override - the cut window, the stale quit row and the door glyph
- [x] Drop "Press" from the plain controls line too
  - **Issue**: `QUEST_CONTROLS_LINE` lost the word this turn and
    `CONTROLS_LINE` kept it, so the two modes now word the same instruction
    two ways. The quest line reads fine alone - `'h' for a hint, 'n' for
    the guide, 'q' to quit.` is an ordinary verbless list after a complete
    sentence - so the asymmetry is the whole of the cost, and it is smaller
    than the maze row it bought
  - **Goal**: cutting `Press ` from `CONTROLS_LINE` leaves
    `Use arrow keys or WASD to move. 'h' for a hint, 'q' to quit.` at 60
    characters exactly, which fits a 60 column console on one row. That
    makes the two lines parallel and stops the plain game giving up a maze
    row at 60 columns, which is the cost the first item here is about
  - From: UI/UX Override - the cut window, the stale quit row and the door glyph
- [x] The guide's answer breaks inside a word when it wraps
  - **Issue**: at 100 columns the longest answer is 104 characters and the
    console carries the overflow onto the row below at the column rather
    than at a space, so the screen read back as
    `...the part of the maze you can already r` then `each`. The sentence
    is still followable, but the break falls in the worst place it could
  - **Goal**: wrap the guide's answer on a space before it is printed,
    reusing whatever the win banner already does for a narrow terminal if
    that fits; the frame is measured with `frame_height` either way, so the
    rows it costs do not change
  - From: UI/UX Override - the cut window, the stale quit row and the door glyph
- [x] Two more line counts are still read as screen rows
  - **Issue**: the same confusion the item above it describes, at the two
    call sites it does not name, both in `py_maze/game.py`.
    `print_ending` reserves `len(self.printed_ending) + 1` rows for an
    ending whose lines can wrap - the 41 character win banner wraps below
    42 columns - and `MazeGame.render` parks the cursor at
    `ANSI_ROW % (len(lines) + 1)`, which lands on a wrapping frame's last
    row rather than below it. `MazeGame.ending`'s docstring states the
    premise outright: "The rows an ending needs are the lines it has",
    which is the sentence `frame_height` was added to disprove. Nothing
    misbehaves today: the park sits one row high by exactly the rows the
    frame wrapped, which hands the ending back the rows its own wrap
    costs, and no console from 20 to 88 columns over five heights scrolls.
    They cancel, and neither is written as though it were relying on the
    other
  - **Goal**: measure both in rows while the wipe above is being
    converted, so the three sites agree:
    `reserve=frame_height(self.printed_ending, terminal_size()) + 1` and
    a park row taken from `frame_height(lines, size)`. Reword the `ending`
    docstring, and assert the pair on a console narrow enough to wrap the
    banner but not the controls line, which is the case the cancellation
    does not cover
  - From: UI/UX Override - the cut window, the stale quit row and the door glyph
- [x] Wrapped Foot 2
  - **Issue**: the frame still outgrows the console it was fitted to, and
    now the maze pays for it on every frame rather than once. `fit_frame`
    measures in rows; `fit_to_terminal`, which is the call that decides how
    tall a maze to carve, still reserves `RENDER_ROW_OVERHEAD` - the
    constant is 4, and its own comment calls it "lines a play screen
    carries below the maze". At 60 columns the 66 character
    `CONTROLS_LINE` occupies 2 rows, so the foot is 5 rows and the reserve
    is one short. On a 60x18 console a default run asks for 21x11, is
    handed 21x6, and builds an 18 line frame that stands 19 rows tall:
    `fit_frame` then returns 17 lines, hiding a maze row from the first
    frame with no resize anywhere in it. The same holds at 60x24 (21x9
    carved, 25 rows for 24). Quest mode is no better, its 79 character
    line wrapping at 60 as well. The scroll `Wrapped Foot 1` set out to
    stop is stopped, but by cutting the window rather than by carving a
    maze that fits, so a player who never resized anything still never
    sees the whole maze
  - **Goal**: give `fit_to_terminal` the rows the foot will actually
    occupy instead of the line count, so the maze carved for a console is
    one the console can show whole. The reserve depends on the controls
    line, which depends on the mode, and `fit_to_terminal(width, height,
    size, stream)` takes no mode - so this needs an interface decision
    (pass the foot's lines, or the mode, or ask the mode for its line) and
    is why the review turn queued it rather than fixing it.
    `RENDER_ROW_OVERHEAD` and its comment move with it, and the cut-window
    item above is the fallback for the widths where no reserve can make a
    maze fit
  - From: Gameplay Enhancements `->` New Game Modes
- [x] Loaded Chain Seed 1
  - **Issue**: the chain is reproducible now and the seed the run reports
    still is not the one it came from. `build_maze` lays the content from
    `content_seed(args.seed, loaded.seed)` and returns `loaded.seed` as the
    seed to report, so the two disagree whenever a file records one seed
    and the run names another. Write a picture carrying `# seed: 11`, then
    `python -m py_maze --load picture.txt --mode quest --seed 5`: the run
    prints `seed: 11`, and loading that same picture again with
    `--seed 11` - which is what the printed line invites - lays a
    different quest from the one just played. `docs/saving.md` carries both
    halves without connecting them: the new table says `--seed N` beats the
    file, and the paragraph under it says a loaded maze "reports the seed
    its file records, so a maze that turned out to be worth keeping can
    still be traced back"
  - **Goal**: make the reported seed name what the run can be reproduced
    from. Either report the content seed where it differs from the file's,
    or report both and say which is which - the file's seed does identify
    the grid, so dropping it is not the answer. Whatever is chosen,
    `docs/saving.md` says it beside the table, and a test loads a picture
    with a recorded seed under a different `--seed` and asserts the
    reported line reproduces the chain that was played
  - From: UI/UX Override - the quest foot wraps a console it was fitted to
- [x] A frame line exactly as wide as the console loses its last character
  - **Issue**: On a console exactly as many columns wide as a frame line is
    long, the line is drawn one character short, and the missing character
    is always the last one. At 60 columns the plain controls line reads
    `...'q' to quit` with no full stop; at 79 columns the quest line reads
    the same way. Both are the width the line in question was shortened to
    fit - 60 for `CONTROLS_LINE` in this turn, 79 for
    `QUEST_CONTROLS_LINE` before it - so each line lands on the one width
    that breaks it, while 59, 61, 78 and 80 columns are all correct. The
    cause is `ANSI_CLEAR_LINE`: `frame_text` and `frame_diff` put it after
    every line, and a console that has just had its last column written
    leaves the cursor in the pending-wrap state on that column rather than
    past it, so `\x1b[K` erases the character just written. Isolated from
    the game with a plain `WriteConsoleW` into an allocated 60 column
    console, 60 characters read back as 60, and 60 characters followed by
    `\x1b[K` read back as 59 with a space in the last cell; a 60 character
    ruler behaves the same, so it is the width and not the text. Read off
    a real console at seed 2024, Windows 11 conhost, Consolas 8 by 16
  - **Goal**: Resolve to [exact-width-line-loses-its-last-character.prompt.md](.claude/prompts/exact-width-line-loses-its-last-character.prompt.md)
  - From: UI/UX Override - A Line Exactly As Wide As The Console
- [x] Teach the terminal model that a full row keeps its cursor on the edge
  - **Issue**: The suite cannot see the fault above, so a fix for it cannot
    be pinned. `TerminalScreen` models the cursor as moving past the last
    column when a write fills the row - its `put` comment says "a line
    filling it exactly wraps nothing" - and its `K` branch then truncates
    the row to `self.column - 1`, which for a full row is the whole row. So
    the model keeps the character a real console drops. The model is right
    that a full row does not wrap and wrong that the cursor has left the
    last column, and `\x1b[K` reads the cursor rather than the wrap
  - **Goal**: Correct `TerminalScreen` so a write ending on the last column
    leaves the cursor on it and a following `K` erases it, then assert a
    frame whose last line is exactly `columns` long keeps its last
    character at that width, at one column narrower where it wraps and one
    wider where it does not; that a shorter line redrawn over a longer one
    still has the tail cleared from beside it, which is what the escape is
    there for; and `CONTROLS_LINE` at 60 columns and `QUEST_CONTROLS_LINE`
    at 79 by name and by length, so shortening either line again moves the
    test with it
  - From: UI/UX Override - A Line Exactly As Wide As The Console
- [x] `docs/library.md` names the five-value shape `build_maze` no longer
  hands back
  - **Issue**: the page's terminal section still reads "`build_maze` hands
    back `(grid, collectibles, seed, dead_ends_before, content)`, the fourth
    being what `maze_stats` needs ... and the last being whatever the mode
    laid into the maze". 1.0.0a7 added `chain_seed` as a sixth value, so a
    library caller following the page writes
    `grid, collectibles, seed, before, content = py_maze.build_maze(args)`
    and gets `ValueError: too many values to unpack (expected 5)`. The
    rendering and mode tables on the same page were updated for the release
    and this paragraph was not. The new paragraph under the mode tables has
    a second wrong figure in it: the controls line "is the longest line of
    the play screen" holds only below 62 columns, since `fit_dimension`
    caps a maze row to `size.columns` and an 80 column console draws maze
    rows 79 characters wide against the line's 60
  - **Goal**: name the six-value shape and say what `chain_seed` is, in the
    words `build_maze`'s own docstring uses, and narrow the longest-line
    claim to what it means - the longest line of the frame's foot, and the
    only line of the frame that is measured against nothing, which is why
    it is the one that wraps
  - From: UI/UX Override - A Line Exactly As Wide As The Console
- [x] A door can sit on the first column, which is where a `#` is a comment
  - **Issue**: the `DOOR_MARKER` comment in `py_maze/rendering.py` rests the
    choice of `#` on "a door never sits on the first column of a maze row,
    so the only `#` a reader meets inside a grid is still refused as the
    unexpected character it always was". A loaded hand-drawn picture whose
    route runs along its left edge puts one there: the 5 by 7 picture whose
    rows are `* ***`, `    *`, ` ****`, `     `, ` ****`, `    *`, `*** *`
    solves through `(0, 1)` to `(0, 5)`, and `place_quest(grid, stages=1,
    rng=random.Random(0))` lays its door on `(0, 4)`, which draws as `#` in
    column 0 of that row. `parse_save` reads `line.startswith('#')` as a
    comment whenever `#` is not one of the picture's own characters, so that
    row would be dropped rather than refused. What makes `#` safe is that no
    marker reaches a file at all - `save_lines` draws the grid through
    `SAVE_CHARS` - and not where a door sits. The same sentence in the
    1.0.0a7 changelog entry was corrected in place by this review; the
    source comment is what is left
  - **Goal**: rest the comment on the reason that holds, or - if the column
    claim is the one wanted - make `door_cells` refuse a cell in column 0
    and assert it against that picture
  - From: UI/UX Override - A Line Exactly As Wide As The Console
- [x] Wrapped Foot 3
  - **Issue**: the maze is still carved a row too tall, on the line the
    reserve does not count. `fit_to_terminal` adds
    `frame_height([controls], size) - 1` and rules the rest of the foot out
    in its own comment - "the status line runs to 31 characters with an
    inventory on it". 31 is the quest tally alone; `status_line` adds a
    collectible tally beside it, so `--mode quest --collectibles 9` reads
    `time 0:03   moves 4   collected 2/9   items 1/3` at 47 characters, and
    59 once the clock passes an hour. `python -m py_maze --mode quest
    --collectibles 9 --seed 2024` on a 39 by 24 console carves 9 by 8 and
    builds a frame that stands 25 rows tall: `fit_frame` cuts it on the very
    first frame, the `end` marker reads `end 1 row below`, and the exit is
    off screen with no resize anywhere in it - which is the state
    `Wrapped Foot 2` set out to stop. Swept over 20 to 120 columns: plain
    and chase are a row over from 20 to 29 columns, quest from 20 to 39, and
    two rows over with a long clock on the same consoles
  - **Goal**: reserve the rows the whole foot occupies rather than the
    controls line's alone, which is what `Wrapped Foot 2`'s goal asked for.
    `--collectibles` and `--quest-stages` are both settled before a maze is
    carved, so the tally is a line that can be built there -
    `status_line(0, 0, 0, args.collectibles, 0, stages)` - and
    `fit_to_terminal(width, height, size, stream, controls)` has to be
    handed it, or handed the foot's lines instead of one of them, which is
    the second interface decision this is queued for rather than fixed in a
    review turn. The comment ruling the status line out goes with it, and
    `test_a_maze_carved_for_a_console_is_one_it_can_show_whole` asserts the
    same end-to-end property with a status line carrying both tallies and
    with the widths carried down to 20
  - From: Gameplay Enhancements `->` New Game Modes
- [x] **Separator Break**: Wrapped Foot 4 - only the last line of the frame
  is padded, and the premise that says so is now false
  - **Issue**: `MazeGame.render` pads one line, `lines[-1]`
    (`py_maze/game.py:642`), and the comment above it at
    `py_maze/game.py:631` gives the reason: "the last line of the frame is
    the only one long enough to be carried onto the row below". `Wrapped
    Foot 3` disproved that premise in the same turn - `mode_status` with
    `--mode quest --collectibles 9` is 47 characters and wraps every console
    under 48 columns, which is why `fit_to_terminal` now reserves a row for
    it. So the status line wraps, is not padded, and a real conhost breaks
    it inside a word: at 39 columns `collected 0/9   i` carries `tems 0/3`
    over, and at 29 columns `collect` carries `ed 0/9   items 0/3` over -
    the table read off a console this turn in
    [status-line-wrap-row.prompt.md](.claude/prompts/status-line-wrap-row.prompt.md).
    `docs/playing.md:369` then tells a reader the opposite with nothing
    qualifying it, "A line carried onto the row below is broken on a space
    rather than in the middle of a word", in a paragraph the same turn
    rewrote from naming the controls line alone to naming both lines of the
    foot. The erasure queued below is what hides the break today, so
    addressing `frame_diff` by screen row is what puts it in front of a
    player
  - **Goal**: either pad the status line as the controls line is padded -
    `wrap_on_spaces` already hands a line back unchanged where padding it
    would cost a row, so the reserve `fit_to_terminal` counts is the same
    either way and the foot stays four lines - or narrow
    `docs/playing.md:369` to the line it is true of. Whichever is chosen,
    rest the comment at `py_maze/game.py:631` on a reason that holds rather
    than on the premise the same turn disproved, and leave its second
    paragraph, the ANSI and no-terminal cases, as it stands
  - From: Gameplay Enhancements `->` New Game Modes
- [x] The status line loses the row it wraps onto, in every mode, on every
  console narrow enough to wrap it
  - **Issue**: `frame_diff` addresses each line of a frame by its index in
    the list, so a line carried onto the row below leaves the indexes and
    the screen rows one apart and the next line is written on the wrap's
    row. `MazeGame.frame` ends `["end", self.status(), "", controls]`, so
    the blank spacer lands on the wrapped status line's second row and its
    clear-line escape erases it. Read off a real conhost at seed 2024:
    `--mode quest --collectibles 9` on 39 by 24 draws the 47 character
    status line and row 18 comes back as 39 spaces, losing `tems 0/3`; the
    same at 29, 24 and 20 columns loses `ed 0/9   items 0/3`,
    `llected 0/9   items 0/3` and `  collected 0/9   items 0/3`, and
    `--mode plain` and `--mode chase` with `--collectibles 9` lose `ed 0/9`
    at 29 columns and `   collected 0/9` at 20. At 29 columns the tally
    reads `collect` with no number on it. Isolated with no game in it, the
    console does carry the tail onto the row below and does hold it there
    until the blank line's escape is written over it. `frame_height`
    already measures a frame in rows rather than lines and gets this
    right; `frame_diff` never asks it. The suite's own `TerminalScreen`
    reproduces the erasure exactly, so the 1183 tests pass only because
    nothing asks it this question
  - **Goal**: Resolve to [status-line-wrap-row.prompt.md](.claude/prompts/status-line-wrap-row.prompt.md)
  - From: UI/UX Override - the row a wrapped line is carried onto
- [x] Separator Break 1 - the row a padded break carries over to can open
  with a stray space
  - **Issue**: `wrap_on_spaces` carries the rest of a line over with
    `rest = rest[cut + 1:]` (`py_maze/rendering.py:761`), which drops the
    one space the break fell on. The controls line separates its words with
    a single space, so the row below always started on a word and nothing
    showed this. The tally separates its fields with three
    (`status_line`, `py_maze/rendering.py:858`), and padding it
    (`py_maze/game.py:648`) is what first sent a multi-space run through
    that helper: on a 20 column console
    `--mode quest --collectibles 9` cuts at the second of the three spaces
    after `moves 0`, so the row below reads ` collected 0/9   items 0/3`
    with a space in column 1 and the tally no longer lines up under
    itself. `test_the_tally_wraps_on_this_console_and_is_broken_on_a_space`
    (`test_py_maze.py:3718`) asserts the row below does not open with a
    space, but only at 29 columns, where the cut falls on the last of the
    three and nothing leads
  - **Goal**: carry the rest of the line over with the leading spaces of
    the run taken off it as well - `rest = rest[cut + 1:].lstrip(' ')` is
    the whole of it - which can only shorten the padded string and so can
    never cost the line a row or change the reserve `fit_to_terminal`
    counts. Then widen that test to the widths where a break falls inside a
    separator run rather than on its last space, 20 among them, so the
    assertion covers the case that produced this
  - From: Gameplay Enhancements `->` New Game Modes
- [x] The guide's answer in quest mode is gone before it can be read
  - **Issue**: `n` calls `show_quest_hint` (`py_maze/game.py:751`), which
    writes `GUIDE_LINE` over the controls line and holds it there for
    `HINT_SECONDS` - 0.6 seconds, the time the `h` hint is given to light
    one cell. The guide's answer is a sentence rather than a cell: the
    example in `docs/modes.md` runs to 104 characters and wraps a standard
    console, and the controls line is back before it has been read.
    Raising the shared constant would slow the `h` hint with it, and
    lengthening the `time.sleep` that holds the answer would stop the game
    under it: `play` draws nothing while it sleeps, so the clock on the
    status line stands still for the whole answer and every key pressed
    under it waits to be played until it ends
  - **Goal**: keep the guide's answer on the controls line's row for 6
    seconds, under a constant of its own beside `HINT_SECONDS` and exported
    as that one is, with `h` keeping its 0.6. The cell the guide lights
    keeps the moment it has now; the line outlasts it on the loop's own
    tick rather than on a sleep, so the player walks and the clock counts
    while it is read. The line never outlasts what it says either: opening
    the box or the door it names inside the 6 seconds rewords it or takes
    it down. Then:
    - replace `test_the_answer_is_only_up_for_a_moment`
      (`test_py_maze.py:13624`), which pins the answer to `HINT_SECONDS`
    - reword `docs/modes.md`, which says the guide answers "for the same
      moment a solution hint stays up for"
    - point the two queued items under `Chase Mode` and `Quest Mode` that
      take the controls line's row "for `HINT_SECONDS`, as `GUIDE_LINE`
      does" at the new constant, each of their lines being a sentence too
  - From: Gameplay Enhancements `->` Existing Game Modes Improvements `->`
    Quest Mode
- [x] Separator Break 2 - the padded break can fall inside a field, leaving
  its name on one row and its value on the next
  - **Issue**: `wrap_on_spaces` cuts on the last space that still fills the
    row (`py_maze/rendering.py:755`) and cannot tell the three spaces
    between two fields from the one inside a field, so the cut lands on
    whichever comes last. Read off a real Windows console at seed 2024 with
    `--mode quest --collectibles 9`: at 44 columns the row below the break
    holds `0/3` and nothing else, with `items` on the row above; at 31
    columns it is `0/9   items 0/3` under a row ending `collected`; at 17
    and 18 columns it is `0   collected 0/9` under a row ending `moves`.
    The plain and chase tallies part a field from its value at 17, 18 and
    31 to 34 columns too: `moves` from its count at the first two, where
    `collected 0/1` stands whole on the row below, and `collected` from
    its own at 31 to 34. This is not a regression and does not reopen
    `Separator Break 1`: every row still opens on a character rather than
    on a space, the revision before 1.0.0a10 draws these same rows, and
    the widths 1.0.0a10 changed are 17, 18, 19, 20, 35 and 36 alone
  - **Goal**: Resolve to [tally-field-break.prompt.md](.claude/prompts/tally-field-break.prompt.md)
  - From: Gameplay Enhancements `->` New Game Modes
- [x] The padded tally sweep asks two of the four tallies the game builds
  - **Issue**: `test_no_width_leaves_a_space_leading_a_row_of_a_padded_tally`
    (`test_py_maze.py:3745`) loops over `status_line(0, 0, 0, 1)` and
    `status_line(0, 0, 0, 9, 0, 3)`, and the comment over it calls those
    "the two the game builds". `mode_status` builds four shapes - 19
    characters with no pickup, 31 for a quest with no collectibles, 35 with
    a pickup, 47 with both - and the 31 character one is a shape 1.0.0a10
    changed that nothing asks: at 19 columns `1.0.0a9` drew
    `time 0:00   moves 0` over `  items 0/3` where `1.0.0a10` draws
    `items 0/3`, and 20 columns is the same with one leading space rather
    than two. The same comment calls that tally's fields three when it
    carries four, and calls it "the widest the game has" when
    `--collectibles` takes any count, so `--collectibles 10` draws 48
  - **Goal**: add `status_line(0, 0, 0, 0)` and
    `status_line(0, 0, 0, 0, 0, 3)` to the tuple the test loops over, so
    every shape `mode_status` builds is swept, and correct the three
    figures in the comment
  - From: UI/UX Override - the space the padded break is taken on
- [x] Separator Break 2 names the wrong field for two of its widths
  - **Issue**: the item above says the plain and chase tallies "part
    `collected` from its count the same way at 17, 18 and 31 to 34
    columns", and `.claude/prompts/tally-field-break.prompt.md` says it a
    second time. At 17 and 18 columns those tallies read
    `time 0:00   moves` over `0   collected 0/1`, so the field parted from
    its value there is `moves`, and `collected 0/1` stands whole on the row
    below. 31 to 34 are the widths where `collected` is parted from `0/1`.
    A run sent looking for a parted `collected` at 17 columns finds none
  - **Goal**: name `moves` at 17 and 18 columns and `collected` at 31 to
    34, in the item and in the prompt file both. Nothing else in either
    moves - the rule proposed there and the cost measured for it are read
    off the widths rather than off the field names
  - From: UI/UX Override - the space the padded break is taken on
- [x] The guide's answer takes a row off the maze, and now holds it for six
  seconds
  - **Issue**: `GUIDE_LINE` (`py_maze/game.py:96`) says the answer "takes
    the controls line's row rather than a row of its own, so asking a
    question never changes the height of the frame". It takes the row; it
    does not take the row count. The quest controls line is 79 characters
    and the answer about a box is 104, so on a console that wraps the
    answer further than the controls line the frame is a row taller while
    the answer is up and `fit_frame` pays for it out of the maze.
    `fit_to_terminal` reserves rows for the lines it is handed
    (`py_maze/rendering.py:1175`) and is never handed the answer, so the
    maze is carved a row too tall for the screen it is drawn on the moment
    the guide speaks. Read off a real Windows console at seed 2024,
    `--mode quest`, pressing `n` and sending nothing after it: at 80
    columns the maze goes from 19 rows to 18, the `end` marker from `end`
    to `end 1 row below`, and the foot from row 23 to row 22, returning
    6.1 seconds later; at 44 columns with `--collectibles 9`, 17 rows to
    16. Comparing `frame_height` of the two padded lines over 15 to 200
    columns, it is 57 widths - the bands 39 to 51 and 79 to 103 among them,
    which hold 44, 80 and 100 - and clean from 104 columns up. 60 columns
    is clean, which is why the request's check passes there and fails at
    the other width it names. This is not a regression and does not reopen
    `Guide Answer 1`: driving `04e9610^` on the same console shows the same
    cut at 80 columns, lasting 0.56 seconds, for the span of the old
    `time.sleep`. What `1.0.0a11` changed is that the six seconds the
    answer is now given are long enough to read, and long enough to watch
    a row of maze go. The reword moves it too: the door wording is 68
    characters against the box's 104, so finding the box shifts the answer
    from row 22 to row 23 at 80 columns and gives the maze row back
    mid-answer, where `docs/modes.md` says the reword happens "in place"
  - **Goal**: Resolve to [guide-answer-costs-a-maze-row.prompt.md](.claude/prompts/guide-answer-costs-a-maze-row.prompt.md)
  - From: UI/UX Override - the row the guide's answer takes off the maze
- [x] The guide's answer outlives the game and is drawn on the ending
  - **Issue**: `show_quest_hint` no longer clears `quest_message` and no
    ending clears it either, so the answer is still set when
    `print_ending` redraws the frame. On the suite's own maze with a
    `FakeClock`, pressing `n` and then `q` inside `GUIDE_SECONDS` draws the
    summary with `The guide says: item 1 is still in its box, and the box
    is in the part of the maze you can already reach` on the controls
    line's row - a sentence about an errand the player has just abandoned,
    where the keys belong. It costs the ending a row as well: that foot is
    2 rows at 80 columns and 3 at 44, against the controls line's 1 and 2,
    so the ending gives up a maze row at the widths the item above
    measures for play. A second case is the answer being false rather than
    merely stale. `play` (`py_maze/game.py:1038`) ages the answer before
    the key is dispatched, so with item 1 carried and the player beside the
    door, `n` followed by the move that opens it leaves `stage()` at None
    while `The guide says: you are carrying item 1, and it opens the door
    ahead` is still the frame's last line. The next tick takes it down
    0.25s later, so under `--mode quest` that is a flicker; it is only
    permanent where an ending lands on that same turn, which needs a
    chaser beside the quest and so is reachable through `MazeGame` rather
    than through `--mode`. `docs/modes.md` says an answer "never outlasts
    the errand it was about"
  - **Goal**: Decide whether an ending clears the answer or keeps it, and
    make the code and `docs/modes.md` agree. Clearing `quest_message` in
    `finish` and on the `q` branch is the small version. Aging after the
    key is dispatched rather than before would close the false-sentence
    case too, but that ordering is also what keeps a stale answer off the
    ending when the player quits on a later turn, so the two interact and
    the choice is worth stating rather than swapping. Pin whichever is
    chosen with an ending driven after `n`, and with a step that opens the
    door the answer names
  - From: UI/UX Override - the row the guide's answer takes off the maze
- [x] Date the quest controls line's shortening to the version that did it
  - **Issue**: the class comment on `TestTheGuideAnswerLeavesTheFrameAlone`
    in `test_py_maze.py` says the controls line's own wrap "was fixed with
    in 1.0.0a7: QUEST_CONTROLS_LINE lost the word Press to reach 79
    characters". `CHANGELOG.md` records that change one version earlier,
    under 1.0.0a6, as "`QUEST_CONTROLS_LINE` is 79 characters rather than
    88", and the 1.0.0a7 entry contradicts the comment in as many words:
    "`QUEST_CONTROLS_LINE` lost the word in 1.0.0a6 and this one kept it",
    1.0.0a7 being where `CONTROLS_LINE` went from 66 characters to 60. The
    pairing of 79 characters with 1.0.0a7 is in no entry of the project's
    history, so a reader sent to 1.0.0a7 for the precedent this fix follows
    finds the plain line's change instead of the quest line's. The same
    sentence in `KNOWN_BUGS.md` and in the 1.0.0a12 `CHANGELOG.md` entry
    both name `CONTROLS_LINE` and its 60 characters, and are right, which
    leaves the test comment the one place the repository disagrees with
    itself about it
  - **Goal**: name 1.0.0a6 in that comment, since the quest line's own
    shortening is the closer precedent for a quest line fix; or keep
    1.0.0a7 and name `CONTROLS_LINE` and its 60 characters instead.
    Nothing else in the class changes - the figure 79, the 57 widths and
    the 80 column reading are all correct
  - From: Code Review Override - the version credited for the quest line's wording
- [x] **Credited Claims**: Pin the version claims the suite's own comments
  make about a constant's length
  - **Issue**: the comment corrected this turn paired
    `QUEST_CONTROLS_LINE`'s 79 characters with 1.0.0a7, where
    `CHANGELOG.md` records that shortening under 1.0.0a6. It was written
    in the `1.0.0a12` release commit and shipped inside that tag, and
    nothing in the suite reads a claim of that shape, so only a
    human-style read of the prose found it. The claim is mechanically
    checkable - the constant's length is in the module and `CHANGELOG.md`
    holds one entry per version - and the reader written for it during
    the fix was dropped because, scoped to a block of prose, it failed on
    the changelog entry that had to restate the wrong pairing in order to
    correct it
  - **Goal**: add a test that reads `test_py_maze.py`'s `#` comments,
    takes each sentence naming a `py_maze` string constant, an
    `N characters` count and a version number together, and asserts the
    `## [version]` entry of `CHANGELOG.md` states that count for that
    constant. Scope the sentence rather than the comment block, and read
    only `test_py_maze.py` - never `CHANGELOG.md`'s own prose, which is
    where a corrected claim is necessarily restated. A prototype of that
    shape, left at `.tmp/review/pair_shape.py`, matches exactly one claim
    on the tree as it stands and passes, flags the pre-fix wording when
    `HEAD~1`'s comment is put back, and skips both near misses the fix
    run named: the `ANSI_CLEAR_LINE` comment at `test_py_maze.py:3366`
    pairs no count with the constant, and the `CONTROLS_LINE` comment at
    `test_py_maze.py:4148` puts its count and the version 2.2.6 in
    different sentences
  - From: Code Review Override - nothing reads the version a comment credits
- [x] Credited Claims 1
  - **Issue**: `changelog_statements()` does not know where a fenced block
    is, unlike the `changelog_entries()` it keys off, which excludes a
    fenced `## ` heading on purpose. Write the sample entry CONTRIBUTING.md
    already shows a contributor into a `CHANGELOG.md` entry - a fence
    holding `## [1.0.0a6] - 2026-10-20` and a bullet under it - and the
    fenced heading is skipped as a heading while the fenced bullet is
    appended to the enclosing version's statements. Probed against a
    temporary changelog of that shape: a bullet reading
    `` `QUEST_CONTROLS_LINE` is 42 characters `` inside a fence under
    `## [1.0.0a14]` made `entries_stating` report `1.0.0a14` as stating a
    count that entry never states, so a comment crediting `1.0.0a14` with
    42 characters would pass
  - **Goal**: read `inside, _ = fenced_lines(lines)` in
    `changelog_statements()` the way `changelog_entries()` already does and
    skip a line inside a block, so an example in an entry is an example on
    both sides of the reader. `changelog_statements()` takes no path, so
    pinning this needs either a path parameter - which
    `TestChangelogStatementReading` could then write synthetic entries for,
    the way `TestCreditedClaimReading` writes synthetic files - or an
    example fence added to `CONTRIBUTING.md`'s own worked entry and read
    from there
  - From: Code Review Override - nothing reads the version a comment credits
- [x] Credited Claims 2
  - **Issue**: an entry that only restates a pairing answers for it.
    `entries_stating` reports `1.0.0a6`, `1.0.0a12` and `1.0.0a13` as
    stating `QUEST_CONTROLS_LINE` at 79 characters: `1.0.0a6` records the
    shortening, while `1.0.0a12` describes fitting the guide's answer
    inside the line and `1.0.0a13` quotes the pairing in order to correct
    the version credited for it. Re-date the claim at
    `test_py_maze.py:14535` from 1.0.0a6 to 1.0.0a13 and
    `test_every_version_a_comment_credits_states_the_count` passes, though
    `1.0.0a13` records no change to that constant - which is the failure
    the whole reader was written to catch, arriving through the entry
    written to fix it
  - **Goal**: decide what makes an entry the one that settles a claim
    rather than one that mentions it, and hold the check to that. The
    earliest entry stating the pair is one candidate and the entry's own
    `### Added` or `### Fixed` section is another; whichever is chosen,
    say in the class comment why the other was not, since the limitation
    is currently invisible in a green run
  - From: Code Review Override - nothing reads the version a comment credits
- [x] Credited Claims 3
  - **Issue**: three of the rules the pairing check rests on are exercised
    by nothing. `states_the_count` at `test_py_maze.py:888` documents that
    the constant and the count "stand in either order", and its
    count-first alternative never matches on this tree - every statement
    that pairs them names the constant first - so that half of the pattern
    could be removed without a test noticing. `CLAIM_SPREAD` at
    `test_py_maze.py:753` is unexercised at its boundary, and the comment
    on it says the figure came from the prototype rather than from
    anything derived, so a span of 121 characters reading as unpaired and
    one of 120 reading as paired is asserted nowhere. `entries_stating` at
    `test_py_maze.py:913` is only reached when a claim already failed, so
    a green run never executes it
  - **Goal**: `states_the_count` and `entries_stating` both take their
    statements as an argument, so pass them synthetic ones: a statement
    writing the count before the constant, a pair exactly `CLAIM_SPREAD`
    apart and a pair one character further, and a set of entries
    `entries_stating` has to sort. Note while doing it that
    `entries_stating` sorts versions as text, so its message currently
    reads `1.0.0a12 and 1.0.0a13 and 1.0.0a6`
  - From: Code Review Override - nothing reads the version a comment credits
- [x] Credited Claims 4
  - **Issue**: two comments describe the rule they justify backwards. The
    comment on `comment_paragraphs` at `test_py_maze.py:781` says the four
    labels written from the ends of the tree-drawing constant lines "would
    otherwise be read as the opening lines of whatever comment block
    follows them", and the one on
    `test_a_comment_with_code_in_front_of_it_joins_nothing` at
    `test_py_maze.py:13528` says "the paragraph below one of those would
    otherwise open with its label". Nothing follows them: the four sit at
    `test_py_maze.py:157` to `160` and two blank lines and a `def` stand
    below. Running the reader with the `alone` test removed joins all four
    onto the block at `test_py_maze.py:155`, above them, as its closing
    lines - and that block introduces the constants rather than labelling
    any one of them. The same sentence in the `1.0.0a13` changelog entry
    was corrected during this review, the entry being a release note
  - **Goal**: say in both comments that the four would join the block
    above them, keeping the point the comments are making, which is that a
    comment written about its own line belongs to neither block. The test
    body is correct as it stands and needs no change: the synthetic file it
    writes does put a comment under the trailing one
  - From: Code Review Override - nothing reads the version a comment credits
- [x] Give the one-statement span a test that can fail
  - **Issue**: `test_a_pair_split_across_two_statements_is_neither` at
    `test_py_maze.py:13979` names the rule that a pair split across two
    statements is no claim, and cannot fail for it. Neither of the two
    statements it passes contains `QUEST_CONTROLS_LINE` at all, so
    `states_the_count` answers False because the constant is absent
    rather than because the span is one statement. Widening the span -
    `return bool(pair.search(' '.join(statements)))` in place of the
    `any()` at `test_py_maze.py:938` - leaves all 1256 tests green, so
    the span `TestChangelogStatementReading`'s class comment opens by
    describing is exercised by nothing, and this is the test that was
    meant to exercise it
  - **Goal**: write the constant into one of the two statements and the
    count into the other, so the pair really is split, and re-run the
    widening above to confirm the assertion now fails under it
  - From: Code Review Override - the pairing rules the new tests still do
    not reach
- [x] Pin the order `changelog_statements()` keys its entries in
  - **Issue**: `settling_entry()` at `test_py_maze.py:965` reads the
    earliest entry off the end of `entries_stating()`, which is the
    statements dict's own order, and its comment says that order is the
    changelog's. Nothing holds `changelog_statements()` to it.
    `test_the_file_order_is_what_decides_which_entry_settles_it` pins
    `settling_entry()` against a dict written by hand, and
    `test_the_changelog_writes_its_dated_entries_newest_first` pins the
    file through `changelog_entries()`, so the reader between the two is
    held by nothing. Returning
    `dict(sorted(statements.items(), key=lambda pair: str(pair[0])))`
    from `test_py_maze.py:555` - the text sort `settling_entry()`'s own
    comment says was rejected - leaves all 1256 tests green, because the
    three versions this changelog carries reach `1.0.0a6` under a text
    sort by luck. Reversing the order is caught, so what is missing is
    the general pin rather than any pin at all
  - **Goal**: assert that the versions `changelog_statements()` keys,
    with the `None` key dropped, are the versions `changelog_entries()`
    names and in that same order, so the invariant is held where it is
    produced and not only where it is read
  - From: Code Review Override - the pairing rules the new tests still do
    not reach
- [x] Correct what the spread comment credits with a lowered figure
  - **Issue**: the comment on
    `test_the_spread_is_the_figure_the_reader_was_fitted_with` at
    `test_py_maze.py:13948` says lowering the figure is caught from the
    other side already, by
    `test_the_entry_the_anchored_claim_credits_states_it`. The statement
    that test reads writes its pair 5 characters apart, so that test
    only fails for a spread narrower than 5, and every value from 5 up
    to 119 is caught by nothing but the `assertEqual` the comment is
    attached to. A reader who believes the comment can read that
    assertion as guarding one direction when it guards both
  - **Goal**: say that the assertion holds the figure in both
    directions, and that the other test covers only a spread too narrow
    for the pair the changelog really writes. Name no version in that
    sentence beside the constant and a count, or `credited_claims()`
    reads the correction as a fourth claim
  - From: Code Review Override - the pairing rules the new tests still do
    not reach
- [x] Close the three-blank-line gap before `TestCountPairingReading`
  - **Issue**: `test_py_maze.py:13847` to `13849` are three blank lines
    before `class TestCountPairingReading`, where every other top-level
    definition in the file is preceded by two. It is the only run of
    three in the file
  - **Goal**: drop one of the three
  - From: Code Review Override - the pairing rules the new tests still do
    not reach
- [x] **Heading Below Statement**: Read a changelog whose heading follows a
  statement directly
  - **Issue**: `changelog_statements()` flushes the statement it is
    holding before it moves `version` to the heading just reached, and
    nothing holds it to that order. Swapping those two adjacent blocks at
    `test_py_maze.py:536` - the `if opens:` block lifted above the
    `if current and (...)` block - leaves all 1257 tests green. It is a
    no-op on every changelog the suite reads, because the real file and
    every synthetic one `written()` builds put a blank line before each
    heading, and the statement has already flushed there. On the shape
    none of them writes - `## [1.0.0a2] - ...`, `- a bullet`,
    `## [1.0.0a1] - ...`, `- a bullet`, with no blank line anywhere - the
    swap reads `{'1.0.0a1': ['- a bullet', '- a bullet']}`: the newer
    entry's statement is keyed under the older entry and the newer entry
    is not keyed at all. Clean code reads that shape correctly, so what
    is held by nothing is the block order that makes it correct
  - **Goal**: add a `written()` test for a heading that follows a
    statement with no blank line between them, asserting each statement
    comes back under the heading it was written below. Re-run the swap
    above to confirm the new test fails under it
  - From: Code Review Override - what the new pins still do not hold
- [x] Report an entry read as no prose where a reader will recognize it
  - **Issue**: `test_the_entries_are_keyed_in_the_order_the_file_writes_them`
    compares two lists, so it also fails where an entry heading has
    nothing under it - `changelog_statements()` keys a version only once
    it produces a statement. Adding a `## [Unreleased]` heading with no
    body above the newest entry fails that test alone, reporting
    `First differing element 0: '1.0.0a15' != 'Unreleased'` under the
    message "it has to be the order the file writes its entries in". The
    order is not wrong; an entry is missing. The check that covers this,
    `test_every_dated_entry_is_read_as_statements`, filters on
    `entry.date`, so a dateless heading is the one shape it does not see -
    and the dateless heading is exactly the one this project adds by hand
    between releases
  - **Goal**: widen `test_every_dated_entry_is_read_as_statements` to every
    entry with a version rather than every dated one, so an empty entry is
    reported as no prose by the check named for it and the keying pin is
    left to fail only for the order
  - From: Code Review Override - what the new pins still do not hold
- [x] Read the Python files for doubled blank lines too
  - **Issue**: the `1.0.0a15` entry records three blank lines before
    `class TestCountPairingReading` becoming two, and nothing holds that.
    `doubled_blank_lines()` is applied at `test_py_maze.py:13109` to
    `self.documents()`, which is the markdown documents and the published
    pages, so the run of three could come back to either Python file and
    no check would report it. The suite and the package are already read
    for line width through `past_the_width()`, so the files are in reach
    of this class
  - **Goal**: report a run of more than two blank lines in `test_py_maze.py`
    and in `package_modules()`, where PEP 8 allows two between top-level
    definitions and no more. Restore the third blank line to confirm the
    new check reports it
  - From: Code Review Override - what the new pins still do not hold
- [x] Hold the split-statement fixture inside the span it relies on
  - **Issue**: `test_a_pair_split_across_two_statements_is_neither` fails
    under the widening it was rewritten for only because its two
    statements, once joined by that widening, leave `QUEST_CONTROLS_LINE`
    and `79 characters` 71 characters apart - inside `CLAIM_SPREAD`, which
    is 120. Nothing records that. The margin is 49 characters: a first
    statement 49 characters longer still pairs once joined, and 50 longer
    does not, so a rewording of that size sends the test back to passing
    under the widening while it still reads as though it held the
    one-statement span - the state the `1.0.0a15` fix was queued to get
    it out of
  - **Goal**: assert in the same test that the two statements joined do
    pair, so the fixture's own gap is held inside `CLAIM_SPREAD` and a
    rewording that carries it past the spread fails here rather than
    quietly stopping the test from failing
  - From: Code Review Override - what the new pins still do not hold
- [x] Heading Below Statement 1 - the comment says the two shapes fail the
  swap differently, and they fail it identically
  - **Issue**: the comment on
    `test_a_heading_below_a_statement_keys_it_under_the_entry_above`
    (`test_py_maze.py:13928`) states "the loop fails them differently" and
    closes "One shape passing says nothing about the other". Neither shape
    passes. Under the swap the item named - the `if opens:` block lifted
    above the `if current and (...)` block in `changelog_statements()` -
    both subtests fail: `shape='a bullet'` reports
    `{'1.0.0a1': [newer, older]} != {'1.0.0a2': [newer], '1.0.0a1': [older]}`,
    which is the same keying failure `shape='a paragraph'` reports, and
    `test_a_wrapped_statement_is_read_as_one` stays green. The reason is
    that a bullet's own opener flushes the statement *above* it rather
    than itself, so an entry carrying one statement never flushes early
    and the heading is what reaches both shapes. The premise is what a
    later reader would act on: a model told the shapes diverge will trust
    one subtest to cover a case the other does not
  - **Goal**: reword the second paragraph of that comment to say what both
    subtests do - that each keys under the older entry once the blocks are
    swapped, and why the bullet is not flushed early where an entry holds
    one statement. Keep both shapes; the pin is sound and the rationale is
    what is wrong. Re-run the swap and the
    `statements.setdefault(heads.get(number, version), [])` keying mutation
    to confirm the reworded comment matches what each reports
  - From: Code Review Override - what the new pins still do not hold
- [x] Gather the markers into one style object in `py_maze/rendering.py` -
  the wall, the open cell, the player, the solution, the frontier, the
  visited cell, the hint and the collectible - so a second style is a second
  object rather than a change to `maze_lines`
  - From: Rendering Styles and Character Sets
- [x] Keep the current markers as the default style under a name, so a run
  with no options draws exactly what it draws today and the suite's fixed
  mazes still match
  - From: Rendering Styles and Character Sets
- [x] Add a box-drawing style using the light box characters, drawn only
  where the output encoding can carry them, falling back to the ASCII style
  the way the win banner already falls back
  - From: Rendering Styles and Character Sets
- [x] Add a `--style` option choosing between the styles, defaulting to the
  current one, with the names listed in its help text as `--algorithm` lists
  its own
  - From: Rendering Styles and Character Sets
- [x] Add a heavy-block style for a terminal whose font makes the asterisk
  maze hard to read, using a full block for a wall and a space for a cell
  - From: Rendering Styles and Character Sets
- [x] **Fallback Trigger**: `--style` is documented as falling back on a
  console's code page, and on a real console it measurably does not
  - **Issue**: the Drawing Styles section of `docs/options.md` says "A
    Windows console on a legacy code page is the usual case: `cp437` and
    `cp850` carry both of these walls and `cp1252` carries neither", and
    the `drawable_style` docstring says "a console on a legacy code page
    cannot carry the light cross". Read back off a real console, neither
    holds: at `chcp 1252` both `--style box` and `--style block` draw
    their own wall, every cell of the maze holding U+253C or U+2588 and
    none holding U+FFFD. CPython writes to a Windows console through
    `_WindowsConsoleIO`, which is `WriteConsoleW` and UTF-16, so
    `sys.stdout.encoding` is `utf-8` on every code page and `can_encode`
    is never asked the question the documentation describes. The
    fallback itself is sound and was measured firing twice - output
    redirected to a file under a `cp1252` locale, and a console run with
    `PYTHONLEGACYWINDOWSSTDIO=1` - silently and exit 0 both times. What
    is wrong is the trigger the documentation names, not the code
  - **Goal**: name the thing that actually fires it - a stream whose
    encoding is a legacy code page, which on Windows means redirected
    output or the legacy stdio writer rather than the console's own code
    page - in the Drawing Styles section of `docs/options.md` and in the
    `drawable_style` docstring. The paragraph in `docs/playing.md`
    beginning "That covers two different terminals" tells the same story
    about the win banner and is worth reading in the same pass, though
    the banner falls back on its non-BMP half either way and what it
    prints is unaffected
  - From: UI/UX Override - the two new walls on a real console
- [x] Pin the redraw against a style in the suite's own screen, so a wall
  that is neither a space nor an asterisk cannot change the picture
  - **Issue**: the console readings bore out what `frame_diff` comparing
    whole lines implies - a dozen moves in `--style block`, a turn and a
    backtrack among them, left the screen identical to the same walk in
    `ascii` with the wall substituted, at 100, 40 and 15 columns. No test
    walks a game through a move in a style at all: the style tests check
    `maze_lines`, the overlays, the solver's legend and which style a
    game was handed, and every redraw test runs in `ascii`, so the one
    thing a style could break about the redraw is checked only by a
    harness that needs a Windows console
  - **Goal**: drive a `MazeGame` through a fixed dozen moves twice, once
    per style, feeding `frame_diff` to the suite's `TerminalScreen` the
    way the existing redraw tests do, and assert the block screen with
    U+2588 put back to `*` equals the ascii screen row for row, at a
    width the frame fills and one it does not. It is stdlib-only and
    runs wherever the suite runs, unlike the console harness the
    `Pin the partial redraw against a real Windows console` item under
    `## UI/UX and Screen Drawing` already carries
  - From: UI/UX Override - the two new walls on a real console
- [x] **Eight Distinct Fields**: Draw a maze with a style whose eight fields
  differ, so the seven that are unexercised stop being unexercised
  - **Issue**: all three shipped styles are `ASCII_STYLE._replace(wall=...)`,
    so `open_cell`, `player`, `solution`, `frontier`, `visited`, `hint` and
    `collectible` hold the same character in every one of them, and every
    test that reads a field compares it against `BLOCK_STYLE.<field>` -
    which is that same ASCII character. Measured by mutation against the
    whole suite: reverting `style.open_cell` in `maze_lines`,
    `style.solution` in `solution_overlay`, `style.collectible` in
    `collectible_overlay`, `style.frontier` and `style.visited` in
    `animate_search`'s overlays and in its legend, and `self.style.player`,
    `self.style.hint` and `self.style.collectible` in `MazeGame.frame`, each
    to the module constant it replaced, leaves 1305 of 1305 tests green. Only
    `style.wall` is caught, by 8 failures, and handing `self.style` to
    `maze_lines` at all, by 3. `TestDrawingInAStyle` carries two tests that
    read as covering this and do not -
    `test_the_overlays_draw_what_the_style_they_are_given_draws` and
    `test_the_solver_names_the_markers_its_frames_were_drawn_with` both pass
    against code that ignores the style it was handed. A library caller
    building a `MazeStyle` of its own is the case that breaks: seven of its
    eight fields can stop being drawn with nothing in the suite noticing
  - **Goal**: build one `MazeStyle` in the suite whose eight fields are eight
    distinct characters, none of them a module constant's, draw the fixed
    `seed=2024` maze with it through `maze_lines`, both overlays,
    `animate_search` and `MazeGame.frame`, and assert each field's character
    lands in the cells that field draws. Then re-run the mutations listed
    above against the new test: a field whose mutation still passes is still
    unexercised, whatever the test count says
  - From: UI/UX Override - the two new walls on a real console
- [x] Correct the `--style` help text in the same pass as the two prose
  locations queued above it
  - **Issue**: `build_parser` tells every reader of `--help` that "A style
    the terminal cannot draw falls back to ascii"
    (`py_maze/cli.py` lines 482-483). That is the claim the first item of
    this override measured as not holding - the fallback reads the stream's
    encoding, which on a Windows console is `utf-8` whatever `chcp` says -
    and `--help` is the most-read of the places that make it, but that
    item's **Goal** names only the Drawing Styles section of
    `docs/options.md` and the `drawable_style` docstring. A run working it
    as written would correct both and leave `--help` promising a console a
    fallback it never gets
  - **Goal**: reword the help text in `py_maze/cli.py` alongside the other
    two, keeping it short enough to read in the option list. The feature
    lines in `README.md`, `docs/index.md` and `docs/CHEATSHEET.md` use the
    same "terminal cannot draw" wording as a one-line summary; read them in
    the same pass and decide whether a summary of this length needs the
    distinction, rather than changing them by default
  - From: UI/UX Override - the two new walls on a real console
- [x] Fallback Trigger 1 - of the two destinations the corrected sentence
  names, the legacy stdio writer is not one the console's code page decides
  either
  - **Issue**: the Drawing Styles section of `docs/options.md` now closes
    "The fallback fires where a stream really names a legacy code page -
    output redirected to a file or a pipe under such a locale, or a run with
    `PYTHONLEGACYWINDOWSSTDIO=1`, which puts the legacy writer back in front
    of the console - and there `cp437` and `cp850` carry both of these walls
    while `cp1252` carries neither". That trailing clause is true of the
    first destination and misleading about the second. Read off a real
    console, the legacy writer names the process's *ANSI* code page, not the
    console's output code page: at `chcp 437` with
    `PYTHONLEGACYWINDOWSSTDIO=1`, `sys.stdout.encoding` is `cp1252` and both
    `--style box` and `--style block` fall back to `*`, though `cp437`
    carries both walls. The same run on a `chcp 1252` console reports
    `cp1252` as well, so the console's code page is not being read at all,
    and the child reported `isatty` true in both, so the handle really was a
    console rather than a reopened file descriptor. The fallback is the
    right answer either way - the writer is what cannot encode the wall -
    but a reader on a `cp437` console is told the code page decides there
    and it does not, which is the expectation the paragraph above has just
    finished taking away from the console. The `drawable_style` docstring
    says "a stream naming a code page of its own" and is already correct
  - **Goal**: Say that the legacy stdio writer names the process's ANSI code
    page, so `chcp` decides no more there than it does on a console, and
    keep the `cp437` and `cp850` clause for the destination it is true of -
    a stream redirected under such a locale. The sentence is the only place
    that needs it; `py_maze/rendering.py`, `CHANGELOG.md`, `README.md`,
    `docs/index.md` and `docs/CHEATSHEET.md` all stop short of the clause
  - From: UI/UX Override - the two new walls on a real console
- [x] Eight Distinct Fields 1 - the mode screen test subtracts the very
  markers it exists to detect, so its subset assertion reads nothing
  - **Issue**: `test_every_mode_draws_its_whole_play_screen_from_the_style`
    in `TestEveryFieldOfAStyleDraws` closes with
    `assertLessEqual(set(''.join(rows)) - self.MARKERS, set(self.STYLE))`.
    `MARKERS` holds all twelve module markers, and eight of those twelve
    are the characters a style field falls back to, so every fallback the
    test exists to catch is subtracted out before the comparison runs.
    Measured: with `py_maze/rendering.py:308` changed to
    `line += WALL_MARKER if wall else OPEN_MARKER`, this test passes - the
    walls come back `*` and the open cells ` `, both in `MARKERS`, both
    removed. Four other tests in the class do fail, so the mutation does
    not survive the suite; what is wrong is that this test contributes
    nothing to catching it. A sweep of all twelve style field reads shows
    the test catching only `self.style.player`, which is its one positive
    assertion: it misses `self.style.hint` and `self.style.collectible`,
    caught solely by
    `test_the_play_screen_draws_the_player_the_hint_and_the_pickup`, and
    misses `style.wall`, which the pre-existing
    `TestStyleOption.test_every_mode_plays_in_the_style_it_was_handed`
    catches for all three modes. The comment above it says "the reading
    here is that nothing a style does reach falls back to a module
    constant", which is the one reading the assertion cannot perform. The
    screen it reads is thin as well: no `hint_cells` are set and no
    `collectibles` passed, so only the wall, the open cell and the player
    ever reach it, three of the eight fields
  - **Goal**: Subtract only the markers a mode legitimately draws -
    `CHASER_MARKER`, `DOOR_MARKER`, `BOX_MARKER` and `GUIDE_MARKER` -
    rather than the whole of `MARKERS`, so a field falling back to its
    module constant stays in the set and fails the subset. Then give the
    test something to read: set `hint_cells` and pass `collectibles` the
    way `test_the_play_screen_draws_the_player_the_hint_and_the_pickup`
    does, so a mode's screen carries more than three of the eight fields.
    Re-run the eleven mutations the `1.0.0a18` entry lists against it; the
    test should then fail on the `maze_lines` and `MazeGame.frame` ones
    rather than on the player alone
  - From: UI/UX Override - the two new walls on a real console
- [x] Nothing settles a style against a console, where the cell half of
  `can_display` is the only half that can refuse
  - **Issue**: every stream in `TestDrawableStyle` comes from
    `stream_with`, a mock whose `fileno()` is not a descriptor, so
    `is_a_terminal` answers False and the whole class settles on the
    encoding half. Measured on a real console at `chcp 437`, `1252` and
    `65001`, that is the half that never fires: `sys.stdout.encoding` is
    `utf-8` on all three and `can_encode` passed everything asked of it. The
    only refusal in 18 console runs came from the cell half - `can_display`
    answered False for the win banner's party popper on every one of the
    three code pages while `can_encode` answered True. So the path a style
    would really fall back on at a console is the one path `drawable_style`
    is never driven through. `TestCanDisplay` covers that branch for
    `can_display` itself, with a stand-in that patches `is_a_terminal`;
    nothing pairs it with a style
  - **Goal**: Add a test to `TestDrawableStyle` that registers a style
    holding a character above the basic multilingual plane - the
    `collectible='\N{PARTY POPPER}'` style
    `test_the_whole_style_falls_back_rather_than_the_marker` already builds
    - and settles it against a console stand-in reporting `utf-8`, built the
    way `TestCanDisplay.on_windows` builds one, asserting `ASCII_STYLE`
    comes back. It is stdlib-only and runs wherever the suite runs, unlike
    the console harness that measured it
  - From: UI/UX Override - the corrected fallback claim on a real console
- [x] `TestRedrawInAStyle.LINES` says "either width" where three widths are
  taken
  - **Issue**: the comment on `LINES = 24` reads "rows enough that
    `fit_frame` never cuts the frame, at either width", and `WIDTHS` holds
    three of them - `WIDE = 100`, `NARROW = 40` and `TIGHT = 15`. The
    substance of the comment is right: `frame_height` of the `seed=2024`
    play frame is 18, 19 and 22 rows at those three widths against
    `LINES = 24`, so `fit_frame` hands all 18 lines back untouched at every
    one of them, and the pin compares two screens rather than two windows.
    Only the count is wrong, and a reader checking whether the tightest
    width was allowed for is told it was never considered
  - **Goal**: Say "at every width" or "at all three widths". The sibling
    comment on `WIDE`, `NARROW` and `TIGHT` directly above already
    describes three, so this is the only line in the class that counts two
  - From: UI/UX Override - the corrected fallback claim on a real console
- [x] The agent note's check on the override branch's flag promotion outlived
  its retention limit without ever reaching a state this repository's turn
  cycle produces
  - **Issue**: `.claude/agent-note.md` carried a section written 10-09-26,
    `The deferred code review was promoted, not rewritten again`, verifying a
    hand fix to `.claude/constants.md` - the **On complete** step of the
    override branch under `## Code Review Conditions` `->` `### Initial
    Prompt`, changed so that a deferred `.claude/code-review.skipped` is
    **moved** into `.claude/code-review.requested` rather than written over
    with a fresh one. `node notes.mjs --stale .` named it on 11-24-26 as
    written 46 days ago against a limit of 30
    (`folders.agent-note.max-days` in the tool's `configs/retention.json`),
    and it was closed on that ask rather than carried another turn. What was
    tried: 42 **Observed** lines from 10-08-26 to 11-23-26, each recording
    whether a deferred review flag was on disk and whether `## Current`
    carried a level 3 override header. The check could answer only from the
    pair `flag: yes, override: yes`, that being the one branch the fix
    governs, and the pair was recorded twice - 10-08-26, the turn that opened
    the deferral, and 10-09-26, the failure the fix was written for - and
    never once in the 40 lines after the fix shipped. The cause is the cycle
    rather than the check: a turn that finds a deferred flag takes the `Else`
    branch and promotes it, the reviewer answers that request and deletes it,
    and the override turn that follows therefore arrives with no review name
    on disk and writes a fresh `.claude/code-review.skipped` on its way out.
    The pair needs two override turns back to back, or a promoted request a
    reviewer never answers, and neither happened in 46 days. The fix has been
    exercised throughout - roughly half those lines are promotions - but only
    on the branch that promoted correctly before it as well. **Attempts**
    stood at 1, so the three-strike close was never reached either
  - **Goal**: Settle what to do with a check whose answering state this
    repository does not produce, and record the decision where the next
    reader of `.claude/constants.md` will meet it, since the override
    branch's promotion step is the one part of that block no run here has
    been observed taking. Three answers are open and this item picks none of
    them: accept the fix as exercised on the `Else` branch and read on the
    override branch, on the ground that the note's second section, `No
    deferred review name outlives the turn that promoted it`, is already
    watching the same pair under a bounded ten-line stop so nothing is left
    unwatched; or re-aim the check at a state the cycle does produce, such as
    an override turn following a turn whose promoted request went unanswered;
    or drive the branch once deliberately, by leaving an override header
    standing through a turn that also carries a deferred flag, and read what
    the turn does with it
  - From: Code Review Override - the deferred-promotion check that outlived its limit
- [x] `CHANGELOG.md` sends a reader to two files no clone of this repository
  carries
  - **Issue**: the archive step in `6a3fa34` moved 26 entries out of
    `CHANGELOG.md` into `CHANGELOG-2026.md` and `CHANGELOG-2025.md` and
    wrote two pointers above the entries - `> 25 earlier entries in
    CHANGELOG-2026.md, newest first.` and `> 1 earlier entry in
    CHANGELOG-2025.md, newest first.` - and committed both year files as
    tracked in that same commit, so the pointers were true when they were
    written. `1fdd8e2`, later the same day, ran both files out of the index
    and added `CHANGELOG-*.md` to `.gitignore`. They are still on disk here
    and `git ls-files` names neither, so a `git clone` of this repository
    gets a `CHANGELOG.md` whose first two lines of navigation point at files
    that are not there, and the 26 entries each year file's own preamble
    says are "here so a dated entry can still be found by its date" exist on
    one machine only. Nothing in the suite reads those pointer lines, and
    `root_documents()` now matches `CHANGELOG-<year>.md` away, so neither
    the shape checks nor `TestDevelopmentFileTree` look at the year files
    either - the suite is green on a checkout the pointers are broken in.
    The same turn's rewrites of `docs/development.md` (line 218) and
    `CONTRIBUTING.md` (line 237) describe them as documents the repository
    root carries, which a reader of a clone cannot verify, and the comment
    on `ROLLED_CHANGELOG` at `test_py_maze.py:105` says neither file being
    on disk "was the ordinary state until 2026-11-23", which is still the
    ordinary state in every checkout but this one
  - **Goal**: Settle whether the year files belong in the repository, then
    make one of the two sides say so. Either drop `CHANGELOG-*.md` from
    `.gitignore` and track them, which keeps both pointers and both
    documentation paragraphs true exactly as written and is what the roll's
    own wording assumes; or keep them untracked and have the pointer lines,
    the two documentation paragraphs and the `ROLLED_CHANGELOG` comment say
    the roll writes them beside a working copy rather than into the
    repository. The `.gitignore` line is the user's and the pointer text is
    the archive roll's own output - a pointer edited here is rewritten by the
    next roll - so neither half of this is for a review to choose
  - From: Code Review Override - the deferred-promotion check that outlived its limit
- [x] The two new comments on `MODE_MARKERS` count seven characters as eight
  - **Issue**: `TestEveryFieldOfAStyleDraws.MARKERS` is
    `frozenset('* o.?~$X#&@')`, eleven characters, and `MODE_MARKERS` holds
    four of them - `X`, `#`, `&` and `@`. The remainder is seven, not eight,
    because `FRONTIER_MARKER` and `HINT_MARKER` are both `?`: the eight
    style fields fall back to seven distinct characters.
    `len(MARKERS - MODE_MARKERS)` is 7. Both comments added in `6a3fa34`
    say eight - `test_py_maze.py:16691`, "the other eight of MARKERS are
    exactly what a style field falls back to", and `test_py_maze.py:16834`,
    subtracting the whole of `MARKERS` "takes the eight characters a style
    field falls back to out of the set as well". The `1.0.0a19` entry states
    it correctly one commit over - "Eight of the twelve markers in
    `MARKERS` - seven distinct characters among them, `FRONTIER_MARKER` and
    `HINT_MARKER` both being `?`" - so the distinction was known when the
    comments were written and only the comments dropped it. Nothing fails;
    a reader counting the frozenset against either comment finds the two
    disagree, and the count is the whole of what those comments are for
  - **Goal**: Say seven characters in both, or say eight fields and seven
    characters the way the changelog entry does, so the figure a reader can
    check matches the figure the comment claims
  - From: Code Review Override - the deferred-promotion check that outlived its limit
- [x] **Gitignore Reading**: Hold the year files' untracked state against
  the four places that now assert it
  - **Issue**: `1.0.0a20` rewrote four places to say `CHANGELOG-<year>.md`
    and `TODO-archive.md` are untracked and written beside a working copy
    rather than carried by the repository: the `CHANGELOG.md` preamble
    (line 25), the shape paragraph in `CONTRIBUTING.md` (line 239), the
    same paragraph in `docs/development.md` (line 220), and the comment
    above `GENERATED_DOCUMENT` and `ROLLED_CHANGELOG` in `test_py_maze.py`
    (line 105). Nothing exercises any of them. Nothing in the suite reads
    the index or what is inside `.gitignore` - `root_documents()` matches
    the year files away by pattern, and `TestDevelopmentFileTree.EXPECTED`
    names `.gitignore` as a file the root carries rather than reading it -
    so the suite is green whether the files are tracked or not. That is
    the drift this item's predecessor was: `6a3fa34` committed both year
    files as tracked on 11-23-26 and rewrote `CONTRIBUTING.md`,
    `docs/development.md` and the `ROLLED_CHANGELOG` comment to describe
    them as documents the root carries, `1fdd8e2` ran them out of the
    index the same day, and those three stated the old state for two days
    with the suite passing. `git add -f CHANGELOG-2026.md`, or dropping
    the `CHANGELOG-*.md` line from `.gitignore` - which the archived item
    named as one of its two legitimate resolutions - makes all four false
    again and fails nothing
  - **Goal**: One check that reads what those four paragraphs claim, so
    the next turn to move that `.gitignore` line fails a test rather than
    leaving four documents wrong. Reading `.gitignore` for the
    `CHANGELOG-*.md` and `TODO-archive.md` patterns needs no subprocess
    and sits beside the root-document checks in `TestRepositoryTextShape`;
    `git ls-files` through the `subprocess` the suite already imports
    reads the stronger fact, that neither is in the index, at the cost of
    a test that cannot run outside a checkout. Pick one, and say in its
    comment which of the four paragraphs it pins
  - From: Code Review Override - the untracked year files nothing holds to
- [x] **Named Fallbacks**: Give `TestEveryFieldOfAStyleDraws` one name for
  the eight fallback marker constants rather than two spelled-out lists
  - **Issue**: `test_the_style_shares_no_character_with_a_module_marker`
    (`test_py_maze.py:16738`) spells out all twelve marker names, and
    `test_the_mode_markers_leave_seven_characters_behind` (`:16753`),
    added by `1.0.0a20`, spells the eight fallback names out again. The
    class hoists every other value two of its tests share to a class
    constant - `STYLE`, `MARKERS`, `MODE_MARKERS`, `PICKUPS`, `HINTS` - so
    these two hand-written lists are the one shared thing in it that is
    not named, and each has to stay in step with `MazeStyle._fields` and
    with `MODE_MARKERS` by hand. A ninth style field means editing both
    lists on top of `STYLE`, `MARKERS` and the three counts the new test
    pins, and a list left behind then fails as `len(fallbacks) != 7`
    rather than naming the marker that went unlisted
  - **Goal**: One class constant naming the eight fallback markers, with
    the twelve-name list in the first test written as it plus the four
    names `MODE_MARKERS` is built from, so a field added to `MazeStyle` is
    one edit and the failure names the marker rather than a count
  - From: Code Review Override - the untracked year files nothing holds to
- [x] Named Fallbacks 1
  - **Issue**: the new
    `test_the_twelve_named_markers_are_every_marker_the_module_defines`
    (`test_py_maze.py:16853`) reads `dir(py_maze)`, which holds what the
    package re-exports and not what a module defines, while its own comment
    opens on the case that reading does not cover - "A marker added to a
    module and left off both ... is read by nothing". Measured by defining
    `DOORWAY_MARKER = '%'` in `py_maze/rendering.py` and leaving it out of
    `rendering.__all__`: the full suite is green at 1321 tests and the new
    check never sees it. Adding the same name to `rendering.__all__` and to
    the `py_maze/__init__.py` re-export does fail it by name, so only the
    exported half of the hole the item was queued for is closed, and the
    glyph a style field or a mode the roadmap still owes is as likely to
    arrive unexported as not. The comment on `FALLBACK_MARKER_NAMES`
    (`test_py_maze.py:16775`) then says a ninth style field is "one line
    here on top of `STYLE`", where the same class still pins `MARKERS` as a
    hand-written `frozenset('* o.?~$X#&@')` and
    `test_the_mode_markers_leave_seven_characters_behind` still holds
    `len(MazeStyle._fields)` at `8`, `len(MARKERS)` at `11` and
    `len(fallbacks)` at `7` as literals - six edits for a ninth field, not
    the two the comment names
  - **Goal**: Read the modules rather than the package, so a marker a
    module defines and does not export is named rather than missed:
    `package_modules()` and `PACKAGE_MODULES` are both already in the file,
    and the union of each module's `*_MARKER` attributes is what the
    comment claims is held. Then either say the ninth-field cost as it is,
    naming `MARKERS` and the three literal counts beside `STYLE` and the
    list, or read those counts off the lists so the claim becomes true
  - From: Code Review Override - the untracked year files nothing holds to
- [x] Gitignore Reading 1
  - **Issue**: the comment above `GENERATED_DOCUMENT` (`test_py_maze.py:107`)
    says "Neither is tracked - `.gitignore` names both", then that "That
    last claim is this comment's and three documents', and
    `TestRepositoryTextShape.`
    `test_the_generated_documents_are_the_ones_gitignore_leaves_out` is what
    holds all four to it". The check reads `.gitignore` and not the index,
    so the untracked claim is the one thing it does not hold. Measured with
    `git add -f CHANGELOG-2026.md` and `.gitignore` left alone: the year file
    is in the index, the comment's claim is false, and the suite is green at
    1321 tests. The same turn wrote that limit into the other three places -
    `CONTRIBUTING.md` and `docs/development.md` each say the file "is read
    back for both patterns, so a run that drops or negates either one fails
    a test", and the `1.0.0a21` entry says outright that "a `git add -f` that
    leaves `.gitignore` alone still passes" - and left the comment that
    names the check making the strongest of the four claims
  - **Goal**: Say in that comment what the check reads, the way the two
    documents now do: `.gitignore` naming both patterns is what is held to,
    and a run that drops or negates either line fails. Reading the index
    instead - `git ls-files` through the `subprocess` the suite already
    imports - would make the comment true as written, at the cost of a check
    that cannot run outside a checkout; the archived item weighed those two
    and chose `.gitignore`, so the comment is the half to move
  - From: Code Review Override - the untracked year files nothing holds to
- [x] Named Fallbacks 2
  - **Issue**: the comment on `FALLBACK_MARKER_NAMES`
    (`test_py_maze.py:16786`) now says "A ninth field costs six edits ...
    and all six are in this class", and defends the three counts
    `test_the_mode_markers_leave_seven_characters_behind` pins as literals
    on the ground that "each holds a figure a comment states in prose".
    Two figures the same class states in prose are neither among the six
    nor pinned by anything: the check's own name,
    `test_the_twelve_named_markers_are_every_marker_the_module_defines`
    (`:16891`, and the reference to it at `:16782`), and "MARKERS holds
    eleven characters for twelve module markers" (`:16924`). The check
    compares `defined` with `named`, a set against a set, so no count is
    read there at all. Measured by rewriting `:16924` to "nine characters
    for five module markers": the suite is green at 1321 tests. A
    thirteenth marker - a fifth mode marker, which is the cheap case - is
    a name in `MODE_MARKER_NAMES`, a character in `MARKERS` and the two
    literals that then fail, `len(MARKERS)` at 11 and `len(MODE_MARKERS)`
    at 4; update those and the suite is green with a check named for
    twelve markers asserting thirteen and `:16924` still saying eleven
    characters for twelve. So the rewritten comment understates its own
    cost the way the "one line here" it replaced did, by a smaller margin
  - **Goal**: Either pin the figure the class states - one literal beside
    the three, `len(named)` at 12, named in the comment as the edit it
    adds - or take the figure out of the three places that state it in
    prose: the check's name, the reference to it at `:16782`, and the
    sentence at `:16924`. Either way the enumeration has to name every
    edit in that class a ninth field or a thirteenth marker really costs,
    since getting that enumeration right is what the comment was rewritten
    for
  - From: Code Review Override - the untracked year files nothing holds to
- [x] Named Fallbacks 3
  - **Issue**: the rewritten comment on `FALLBACK_MARKER_NAMES`
    (`test_py_maze.py:16786`) opens "Four literals hold the figures this
    class states in prose" and names `len(MazeStyle._fields)` at 8,
    `len(MARKERS)` at 11, `len(fallbacks)` at 7 and `len(named)` at 12.
    There are five. `len(self.MODE_MARKERS)` at 4 (`:16981`) is a literal
    of the same test, added by `1.0.0a20` in the commit that added
    `len(MARKERS)` at 11, and it holds a figure the class states in prose
    three times - "the four a mode lays over the maze itself" (`:16827`),
    "those four as characters" (`:16833`) and "four of them a mode's"
    (`:16966`). The comment's own next paragraph counts it among "the
    literals" (`:16811`), so the comment contradicts itself two paragraphs
    apart, and "all four literals, every one of which moves" (`:16798`) is
    wrong in both halves: there are five, and `len(MODE_MARKERS)` is the
    one of them a ninth field leaves where it is. Second, the comment this
    turn added above `len(named)` (`:16941`) is named in neither
    enumeration, and states two figures of its own - "`len(MARKERS)` at 11
    and `len(MODE_MARKERS)` at 4" (`:16953`). A ninth field drawn with a
    new glyph takes the 11 to 12; a thirteenth marker takes the 11 to 12
    and the 4 to 5. Every other figure-bearing comment in the class is
    named, so this is the one miss, and it is the comment the turn wrote
    while rewriting the list of prose a figure sends an editor to - the
    defect the archived item was filed for, one iteration on. Third,
    `:16953` says "a fifth mode marker drawn as a character `MARKERS`
    already holds leaves `len(MARKERS)` at 11 and `len(MODE_MARKERS)` at
    4, and every other count in this class with it", which holds only for
    the four glyphs `MODE_MARKERS` already holds. Measured by defining
    `DOORWAY_MARKER = COLLECTIBLE_MARKER` in `py_maze/rendering.py` and
    listing it in `MODE_MARKER_NAMES`: `len(self.MODE_MARKERS)` fails
    `5 != 4`, so seven of the eleven glyphs in `MARKERS` break the claim
  - **Goal**: say five where the comment says four and name
    `len(MODE_MARKERS)` at 4 in the list at `:16786`; have `:16798` name
    the four of the five a ninth field moves rather than "all four"; add
    the comment at `:16941` to both enumerations, or take its two figures
    out of prose so that there is nothing there to enumerate; and narrow
    `:16953` to a glyph `MODE_MARKERS` already holds. The `1.0.0a23` entry
    in `CHANGELOG.md` stated the first two counts wrong as well and was
    corrected in place by this review, so the entry now says the fifth
    literal of five and two of four old ones while the comment still says
    the fourth of four and two of three
  - From: Code Review Override - the untracked year files nothing holds to
- [x] **Style Markers**: Draw a mode's own markers in the style the run is
  drawing in. The
  chaser, the door, the box and the guide are module constants a style does
  not reach, and the door's glyph was picked to read heavier than the `*`
  wall beside it - which it does not do beside a full block, so a
  `--style block --mode quest` run draws a shut door reading lighter than
  the wall it is set into and saying the opposite of what it means. Give a
  style the four markers it is missing, or a mode a way to say what it
  draws in each style, without re-making the argument the ASCII glyphs
  already settled
  - From: Rendering Styles and Character Sets
- [x] Report the style in the JSON document, so a program that reads a
  document knows how the picture beside it was drawn
  - From: Rendering Styles and Character Sets
- [x] Add a table of the style names to `docs/library.md`, since a caller
  drawing a maze with `maze_lines` picks a style the same way the command
  line does. The public surface half of this item shipped with `--style`
  itself: `py_maze` re-exports every module's `__all__`, so the names were
  exported the moment they existed and the page is what is still owed
  - From: Rendering Styles and Character Sets
- [x] Extend `TestCarvingSectionExamples` to run each documented style, so a
  style that stops drawing what the documentation shows fails the suite
  - From: Rendering Styles and Character Sets
- [x] Style Markers 1
  - **Issue**: two comments in `py_maze/rendering.py` still describe the
    eight-field style this item replaced. `drawable_style` asks one
    question of the whole style, and the comment above it
    (`py_maze/rendering.py:624`) calls it "one question for the eight of
    them" where `''.join(style)` is now twelve characters: that sentence is
    the only prose saying what the single `can_display` call covers, so an
    editor adding a thirteenth field reads that the join reaches eight of
    them. `grep -rn '\beight\b' py_maze/ docs/` finds it as the one stale
    number word left in the package and its pages, every other figure this
    turn moved having been carried. Second, the paragraph this turn added
    at `py_maze/rendering.py:126` opens "All four of the markers above"
    from inside the comment block that sits above `DOOR_MARKER = '#'`, so
    three of the four it names - the door, the box and the guide - are
    defined below it and `CHASER_MARKER` is the only one above; a reader
    sent up the file finds one marker of the four
  - **Goal**: say twelve where the comment says eight, or better, word it
    off the fields so the next field added moves no figure at all - "one
    question for every field of the style" states no count to go stale.
    Then point the paragraph at `:126` at the markers it means, the chaser
    above it and the three the block it opens introduces, rather than at
    "above". Nothing reads either sentence, so neither can fail: the
    literals that hold this class of figure live in
    `TestEveryFieldOfAStyleDraws`, and a count worth keeping in prose here
    is a count worth pinning there
  - From: Rendering Styles and Character Sets
- [x] **Quest Door Clause**: Two places still name a quest door `#` with
  nothing beside it
  - **Issue**: `1.0.0a24`'s **Changed** entry says "Three pages say which
    marker a style re-picks", and that sweep reached the options page, the
    cheat sheet and the "What Each Mode Draws" section of the modes page.
    Two places naming the glyph were left. `docs/playing.md:211` says "A
    door (`#`) is a cell you cannot pass yet rather than a corridor, and it
    is drawn heavier than the `*` wall beside it to say so" - the same
    argument this turn narrowed on `docs/modes.md` for belonging to the
    `ascii` style rather than to every style - and the word "style" appears
    nowhere on that page at all. `docs/modes.md:100`, in that page's own
    Quest Mode section, says "A **door**, drawn `#`, stays closed" with no
    caveat, 45 lines after the caveat its earlier section now carries. A
    reader meeting quest mode at either place and playing
    `--mode quest --style block` looks for a `#` that is drawn `▓`
  - **Goal**: give each the clause the options page's own quest section
    already carries at `docs/options.md:410` - that those are the default
    style's glyphs, and `--style block` draws the door with the dark shade
    - pointing at `options.html#drawing-styles` the way the modes page
    points from its first section. `test_the_section_says_which_marker_a_
    style_re_picks` reads the options page alone, so weigh whether the
    pages that name the glyph are worth reading the same way: a page
    written later is how this miss happens again
  - From: Code Review Override - the eight a twelve-field style joins up into
- [x] Quest Door Clause 1
  - **Issue**: the survey the completed item was worked from counted two
    places and there were three. `README.md:146` says "a door (`#`) stays
    closed until you are carrying what opens it, and that is in a box
    (`&`) somewhere behind you, with a guide (`@`) in the maze to say what
    is next" - the quest door named by its `ascii` glyph with no caveat,
    exactly as `docs/playing.md:211` and `docs/modes.md:100` did before
    1.0.0a25. The page names `--style` 123 lines earlier, in the
    **Drawing Styles** bullet at `README.md:23`, and never joins the two:
    a reader who meets quest mode there and plays
    `python -m py_maze --mode quest --style block` looks for a `#` the
    run draws `▓`, which is the failure the completed item was written
    against. `1.0.0a25`'s **Changed** entry carries the same miscount -
    "left the two places that name a quest door in prose of their own" -
    and `quest_door_is_named_both_ways` names `docs/modes.md` and
    `docs/playing.md` only, so nothing in the suite reads the README for
    the pair
  - **Goal**: give the README's quest sentence the clause the other three
    pages carry, in the shortest form that page can afford - the README is
    the one document under a size check, so weigh a clause against a
    pointer into [game modes](docs/modes.md), which the paragraph already
    ends with and which now carries the caveat in full. Then decide
    whether the README joins the two pages
    `quest_door_is_named_both_ways` reads: it is not a docs page, its link
    is `docs/modes.md` rather than `options.html#drawing-styles`, and the
    helper asserts that anchor, so reading it needs either a second
    helper or a pointer argument rather than a third call
  - From: Rendering Styles and Character Sets
- [x] The drawing styles charter counts three pages, the class reads five
  - **Issue**: the class comment at `test_py_maze.py:17426` says "`--style`
    is tabled on two pages and named on a third, and the names have to be
    the registry's in all of them", which is no longer what the class
    does. Five of its tests read nothing about a style's name: the three
    `section()` readings pin the fallback wording, the legacy-writer code
    page and `BLOCK_STYLE.door`, and 1.0.0a25 added
    `test_the_modes_page_names_the_quest_door_both_ways` and
    `test_the_playing_page_names_the_quest_door_both_ways`, which read
    `docs/modes.md` and `docs/playing.md` for a glyph pair and an anchor.
    Five files are read where the comment accounts for three, and the two
    newest are the ones an editor would never find from it
  - **Goal**: say what the class holds now - the option tabled and named,
    the Drawing Styles paragraph read for what a terminal hides, and the
    quest door read for both glyphs wherever a page draws one in prose -
    so the list of pages read is in the comment that sits over them. The
    drift started at 1.0.0a24, when the first reading of
    `BLOCK_STYLE.door` joined a class about names
  - From: Code Review Override - a third place names the quest door
- [x] **Named Page Sweep**: Nothing in the suite reports a page the
  quest-door list has missed
  - **Issue**: `TestDrawingStylesDocumented` reads the quest door's pair of
    glyphs on three pages named by hand in the test file -
    `test_the_modes_page_names_the_quest_door_both_ways`,
    `test_the_playing_page_names_the_quest_door_both_ways` and
    `test_the_readme_names_the_quest_door_both_ways` at
    `test_py_maze.py:17589-17598`. Nothing compares that list against the
    pages that actually draw a quest door in prose, so a page the list
    leaves out is green rather than failing. That has now happened three
    releases running: 1.0.0a24's sweep left `docs/modes.md` and
    `docs/playing.md`, 1.0.0a25 reached those two and left `README.md`,
    and 1.0.0a26 reached the README. Every one of the three gaps was found
    by a code review reading the pages, and none by the suite, so a fourth
    - a docs page added later that draws a quest in prose, or
    `docs/CHEATSHEET.md` or `docs/library.md` changing the form it carries
    the pair in - is caught by nothing. The comment over those tests names
    this as the cost of naming the pages; what it does not say is that the
    cost is paid silently
  - **Goal**: give the list a check of its own, so an omission fails
    rather than passes. Derive the set of pages under `docs/` plus
    `README.md` whose prose draws a quest door and assert it equals the
    named list. A bare `` `#` `` sweep is already ruled out and the reason
    is in that comment - `docs/saving.md` and `docs/save-format.md` carry
    the backticked hash as the save format's comment character without
    drawing a quest - so the signal has to be narrower: a backticked
    `DOOR_MARKER` in a section that also carries `box` or `quest`, with
    the two save pages and the two table pages named as known exceptions
    rather than as the whole list. Where no derivation reads cleanly
    enough to hold, pin the exception list instead and say in the comment
    that it is a list, so a page added later is at least an assertion
    somebody has to look at rather than a release nobody notices
  - From: Code Review Override - the named-page list has no check of its own
- [x] Named Page Sweep 1: the comment over the sweep credits the word half
  of the gate with narrowing it does not do
  - **Issue**: `pages_naming_the_door` at `test_py_maze.py:17644-17680`
    gates a section on a backticked `DOOR_MARKER` *and* `quest` or `box`,
    and the comment at lines 17645-17655 says the word half is "what keeps
    this from answering the whole site" and that "a section about a box or
    a quest is the narrowest reading that finds all three pages above".
    Measured against `docs/` as it stands, neither claim holds. The sweep
    opens 17 pages; the backticked marker alone takes that to the same 8
    the gate returns, and dropping the word test entirely returns those
    same 8, so the word half excludes nothing. `quest` on its own also
    returns all 8 - the three read above and the four exceptions - so
    `box` is not needed for anything the comment credits it with and
    `box or quest` is strictly wider than the narrowest reading that
    works. The opening line is wrong in a second way: it says the section
    must be "about a quest or a style", and no reading tests for `style` -
    an editor who greps the gate for that word finds nothing. The reason
    this is worth a run is the fault this class keeps coming back with:
    1.0.0a24, 1.0.0a25 and 1.0.0a26 each shipped a comment here that
    described a class it had stopped describing, and 1.0.0a27 was the
    release that removed two of them
  - **Goal**: make the comment true rather than differently wrong. Say what
    each half of the gate actually does - the backtick is what takes the
    sweep from every page to the eight that name the door, and the word
    test excludes none of them today and is a guard against a page added
    later that carries a backticked `#` in a section about neither - and
    drop "narrowest" or name the page that makes it narrowest. Then settle
    `box`: either name a section it is needed for, or drop it and read for
    `quest` alone, which returns the same set. Correct the opening line to
    name the words the code reads, so it agrees with the paragraph under
    it. Do not restate a count of pages or sections anywhere in it; that
    is the figure 1.0.0a27 removed on purpose
  - From: Code Review Override - the named-page list has no check of its own
- [x] Named Page Sweep 2: the sweep reads fenced content as prose, so a
  fenced heading can hide the omission it was added to catch
  - **Issue**: `pages_naming_the_door` splits a page with
    `re.split(r'(?m)^## ', text)` and searches the pieces as prose, with no
    use of `fenced_lines` at `test_py_maze.py:318`. Every other document
    reader in this file goes the other way: `changelog_entries` at line 530
    skips fenced lines so a `## [Unreleased]` shown as an example is not an
    entry, and the comment at lines 600-608 records that reading the fences
    on one side only was worse than reading them on neither, because "the
    fenced `## ` heading was skipped, so it opened" a section. Nothing
    under `docs/` fences a `## ` line or a backticked `#` today - all 17
    pages were scanned - so the suite is green, which is exactly why this
    is queued rather than fixed. A page added later that draws a quest door
    in prose and carries a fenced example with a `## ` line in the same
    section is split by that regex, and the marker can land in one piece
    with `quest` and `box` in the other; the page is then absent from the
    derived set, the set equality still holds, and the omission
    `test_every_page_naming_the_door_is_read_or_accounted_for` exists to
    report passes silently - the one failure this test was added to end.
    The method also takes no argument, so unlike `changelog_entries(path)`
    there is no way to pin the reading without editing a real page
  - **Goal**: build the sections from the lines `fenced_lines` reports as
    outside a fence, the way `changelog_entries` does, so a fenced `## `
    cannot split a section and fenced content can supply neither the marker
    nor the words. Give the method a parameter for the pages or the root it
    reads, defaulting to this repository, so the fenced reading can be
    pinned with a synthetic page written by the test rather than by
    changing something under `docs/` - the pattern `changelog_entries`
    already uses for this - and add that test. Say in the comment that the
    fences are read, since the sentence about `#` being a heading, a wall
    and a comment character is where a reader will look for it
  - From: Code Review Override - the named-page list has no check of its own
- [x] Named Page Sweep 3: the rewritten comment states a premise about
  sections that the pages do not bear out
  - **Issue**: `pages_naming_the_door` at `test_py_maze.py:17796` carries
    the comment `Named Page Sweep 1` was queued to make true, and the
    rewrite says at lines 17806-17809 that "every section the backticked
    marker stands in names a quest as well, so dropping the word test
    returns the same pages". The clause after the comma holds and was
    measured again this review; the one before it does not. Over the 17
    pages the sweep opens, 13 sections carry a backticked `DOOR_MARKER`
    and two of them name no quest: the "Save file" section of
    `docs/CHEATSHEET.md` and the "Comment Lines" section of
    `docs/save-format.md`. Both pages are still in the derived set, each
    through a second section that does name one, which is why a false
    premise reaches a true conclusion and no test reports it. The
    sentence after compounds it - the word test is called "a guard
    against a page added later that writes a backticked `#` in a section
    about neither", and two sections of exactly that shape are under
    `docs/` today, so the guard is described as waiting for something
    that has already arrived. This is the fourth release running whose
    comment over this method describes something the method does not do,
    and the `1.0.0a28` entry states that the comment "no longer credits
    the word half of its gate with narrowing it does not do"
  - **Goal**: make the two halves of the gate describe what was
    measured. The pages are what the backtick narrows and what the word
    test leaves alone; the sections are not, and the two named above are
    what the word test does exclude. Say that the pages survive because
    another section of each names a quest, and name those two sections
    in place of the later page the guard is currently said to be waiting
    for. State no count of pages or sections while doing it - that is
    the figure 1.0.0a27 removed on purpose, and the counts belong in
    this item rather than in the file
  - From: Code Review Override - the named-page list has no check of its own
- [x] The one claim the credited-version readers check is anchored on an
  entry no clone can read, so all three skip in CI from now on
  - **Issue**: `credited_claims(SUITE_PATH)` finds exactly one claim in
    the suite - `QUEST_CONTROLS_LINE` at 79 characters credited to
    `1.0.0a6`, at `test_py_maze.py:15554`, which is also
    `TestTheVersionsTheCommentsCredit.ANCHOR`. The `1.0.0a28` archive
    rolled that entry into `CHANGELOG-2026.md`, a file `.gitignore`
    keeps out of the repository, so the claim is out of reach of every
    checkout but the one the roll ran in. Measured this review in a
    `git clone` of `45216bc`: 1340 tests, `OK (skipped=3)` - every one
    of `test_every_version_a_comment_credits_states_the_count`,
    `test_the_entry_the_anchored_claim_credits_states_it` and
    `test_a_wrapped_statement_is_read_as_one` skips, so the pairing
    those three exist to hold is checked nowhere CI runs, and stays
    that way with every release. The skips are honest and the `1.0.0a28`
    entry says so; what no reading says is that the whole check is now
    inert there. `claim_out_of_reach` carries the second half of it: it
    cannot tell a version the roll moved from one that never existed, so
    a comment crediting `1.0.0a99` fails in a checkout holding its
    rolled files and skips in a clone, because no version is readable
    and `away` is not empty
  - **Goal**: put a credited claim back inside the roll's window, which
    is whatever `CHANGELOG.md` still carries - `1.0.0a7` upward as of
    `1.0.0a28` - either by moving `ANCHOR` to a claim whose entry is in
    there or by holding the suite to carrying one that is, so the three
    readings run in a clone again. A check that fails when no claim at
    all is in reach is the smaller version of the same thing and would
    at least make the inertness loud. Then narrow `claim_out_of_reach`
    so a version that never existed is not read as one the roll has
    overtaken: comparing against the oldest heading `CHANGELOG.md`
    carries is one way, and skipping only for `ANCHOR`'s own version -
    which `test_the_claim_the_file_carries_is_one_of_the_claims_read`
    already pins - is another that needs no version comparison at all
  - From: Code Review Override - the sweep comment's section claim, and an anchor no clone can read
- [x] Make `--wall-char` and `--open-char` apply to writing as well as
  reading, so a maze can be drawn with the characters it will be read back
  with, and say plainly in the documentation what that costs: a picture
  drawn with anything but the format's own characters is no longer a save
  file
  - From: Rendering Styles and Character Sets
- [x] **Readable By Construction**: Refuse a style whose characters a save
  file could not be read back from, rather than writing a file `parse_save`
  will turn down
  - From: Rendering Styles and Character Sets
- [x] Pin what the legacy stdio writer's code page actually is, on the
  `windows-latest` runner the matrix already has.
  `test_the_section_says_which_code_page_the_legacy_writer_reads` checks
  that the Drawing Styles paragraph *says* `PYTHONLEGACYWINDOWSSTDIO` and
  `ANSI code page`, which pins the clause's wording and not its truth: the
  sentence has now been corrected twice for naming the wrong half of the
  fallback, and the behaviour it reports is pinned nowhere, so a third
  misreading would pass the suite exactly as the first two did. A test on
  the Windows runner could assert the pair directly - put the console's
  output code page somewhere `GetACP()` is not, run a child with
  `PYTHONLEGACYWINDOWSSTDIO=1`, and assert its `sys.stdout.encoding` names
  `cp<GetACP()>` rather than `cp<GetConsoleOutputCP()>`, with a child run
  without the variable reporting `utf-8` on that same console as the
  control that keeps a test which refused everything from passing. Measured
  11-24-26 on conhost at `chcp` 437, 1252 and 65001: `cp1252` on all three
  with the variable set and `utf-8` on all three without it, so the
  assertion holds on every code page the two differ on. Skip where
  `sys.platform` is not `win32` and where no console is attached, leaving
  the other eleven matrix combinations untouched
  - From: Rendering Styles and Character Sets
- [x] **Readable By Construction 1**: the save header stands over a picture
  that reads back as a different maze
  - **Issue**: `save_lines` runs `picture_unreadable` only under
    `if not own:` (`py_maze/saves.py:344`), so a picture drawn with the
    format's own `*` and space is written with the `# py_maze save` header
    and never read back. The header is the claim that the format decides
    the file's characters, and for a maze carrying a row of nothing but
    open cells it is false: that row draws as a line of spaces, which
    `parse_save` skips as blank (`py_maze/saves.py:819`), so the maze comes
    back a row short with no error anywhere. Verified on 12-25-26 against
    `f45d91b`: a JSON document whose grid is
    `[[T,T,T,T,T],[F,F,F,F,F],[T,T,T,T,T]]` run through
    `py_maze --load flat.json --save out.txt` writes a three-row picture
    under the header, and `py_maze --load out.txt` draws two rows - both
    runs exit `0`. This is the same defect the new check refuses a named
    pair for, on the one path the check is not asked about. No generated
    maze reaches it: 1800 grids across the three algorithms and braid
    shares `0.0`, `0.5` and `1.0` all round trip, so the route in is a
    loaded document or a library caller.
  - **Goal**: decide which of the three the format wants and do that one -
    run `picture_unreadable` on the default path too, paying one
    `parse_save` per text save; or stop `parse_save` dropping a blank line
    once a grid has started, so a whitespace row is a row; or keep the
    behaviour and say in `docs/save-format.md` that a maze with an all-open
    row has no picture form. The first contradicts
    `test_the_format_s_own_pair_is_never_refused`, which pins the skip, and
    the sentence "The format's own pair is never read back: a save file is
    readable by construction" in the `1.0.0a30` entry, so whichever is
    chosen the test and that claim move with it. Not fixed in review: every
    route changes behaviour the turn deliberately chose, tested and
    documented, which is a design call rather than a correction.
  - From: Rendering Styles and Character Sets
- [x] The scripting page shows output its own command cannot produce
  - **Issue**: `docs/scripting.md`, under `## Writing a Maze for Something
    Else to Read`, gives
    `python -m py_maze --wall-char '#' --open-char '.' --save drawn.txt
    --quiet` and shows `drawn.txt` as the seven-by-three picture
    `#.#####` / `#.....#` / `#####.#`. With no `--width`, `--height` or
    `--difficulty` the run generates the `normal` preset, nine by eleven
    cells, which draws nineteen characters across and twenty-three down -
    verified on 12-25-26. The picture shown is the one the *loading*
    section above it uses as its input file, and it cannot be generated at
    all: `--width 3 --height 1` would draw it and both options have a
    minimum of `2`. A reader following the page gets a maze six times the
    size under the same file name.
  - **Goal**: either name a size and a seed the command really draws and
    paste that picture, or write the block as an excerpt rather than as the
    whole file. Give the written file a name of its own while you are
    there - `drawn.txt` is the loading section's input two headings up, so
    the page reads as though the write produced the file the read consumed.
    Consider covering the block the way the suite already covers the other
    documented commands.
  - From: Code Review Override - the named pair is checked and the format's own is not
- [x] The legacy-writer test asserts a code page CPython spells differently
  - **Issue**: `TestTheLegacyWriterReadsTheAnsiCodePage` asserts
    `sys.stdout.encoding == 'cp%d' % GetACP()` (`test_py_maze.py`, in
    `test_the_legacy_writer_names_the_ansi_code_page`). On a Windows machine
    whose ANSI code page is `65001` - the "Beta: Use Unicode UTF-8
    worldwide" setting, which is not the `windows-latest` default but is a
    setting users turn on - CPython reports that locale encoding as
    `utf-8` rather than `cp65001`, and the assertion fails on a machine
    where the paragraph it is pinning is perfectly correct. The candidate
    loop already skips `page == self.acp`, so `65001` as the ANSI page is
    the one value the class does not account for.
  - **Goal**: skip where `GetACP()` is `65001`, there being no `cp` name to
    compare against, or accept `utf-8` as the answer for that one page.
    **Not verified from this checkout** - the class skips off Windows and
    the CPython spelling was read from the simulation rather than measured,
    so check it on a Windows box or a `windows-latest` row before changing
    anything. The CI shape, ANSI `1252` with the console moved to `437`,
    was simulated on 12-25-26 and passes, and both fault modes the class
    exists to catch fail as intended.
  - From: Code Review Override - the named pair is checked and the format's own is not
- [x] The save refusal catches an error that is not about the two options
  - **Issue**: `py_maze/cli.py:916` catches `ValueError` around
    `write_save` and reports every one of them as
    `--wall-char and --open-char: %s`. `write_save` raises `ValueError`
    for `form not in FORMATS` as well (`py_maze/saves.py:518`), so that
    message would name two options that had nothing to do with it.
    `args.format` comes from `choices=list(FORMATS)`, so nothing reaches
    it today and this is not a defect anyone can trigger - it is a catch
    that will mislabel the next `ValueError` the writer learns to raise.
  - **Goal**: narrow the catch to the refusal it is for, by checking the
    format before the call or by giving the picture refusal an exception
    of its own, and leave a comment saying which `ValueError` the handler
    answers.
  - From: Code Review Override - the named pair is checked and the format's own is not
- [x] Check that every option `build_parser` defines is tabled on
  `docs/options.md`, the way the library page's tables are already checked
  against `__all__`, so an option added without documentation fails
  - From: The Documentation Site
- [x] Check that every status code `py_maze.cli` exports is tabled on
  `docs/scripting.md` with the same wording the message uses
  - From: The Documentation Site
- [x] Check every link on the site in the suite: an internal link that names
  no page, and an anchor that names no heading, are both failures worth
  catching before a reader finds them
  - From: The Documentation Site
- [x] **Anchor Landing**: Add anchor links to every heading on a page, so a
  reader can link to the paragraph they mean rather than to the page it is
  on
  - From: The Documentation Site
- [x] Add an in-page table of contents to the longer pages, built from their
  own level 2 headings, fixed beside the text on a wide screen and folded
  above it on a narrow one
  - From: The Documentation Site
- [x] Add a "copy" control to every code block, so a reader takes a command
  without selecting it, and leave the block readable with the script turned
  off
  - From: The Documentation Site
- [x] Add a search over the pages, built from a small index generated at
  build time rather than from a hosted service, so the site keeps its
  promise of no dependency and no network call
  - From: The Documentation Site
- [x] Record the site's URL in one place rather than in the README, the
  manifest and `docs/_config.yml` separately, and check the three agree
  - From: The Documentation Site
- [x] Give the site a page of worked examples: a maze piped through another
  tool, a maze drawn by a script and played by py_maze, and a maze read out
  of a document, each runnable as written and each run by the suite
  - From: The Documentation Site
- [x] Add the mazes the site shows as generated images rather than as
  characters, only where the characters are genuinely hard to read, and keep
  the text version beside each so a screen reader still reaches it
  - From: The Documentation Site

</details>
