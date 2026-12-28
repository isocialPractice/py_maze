---
title: Command-line options
summary: >-
  Every flag py_maze takes, the short form beside it, what it defaults to and
  what it changes.
toc: true
---

| Option | Short | Default | Description |
| --- | --- | --- | --- |
| `--width` | `-w` | from the preset | Width of the maze in cells (minimum 2) |
| `--height` | `-H` | from the preset | Height of the maze in cells (minimum 2) |
| `--difficulty` | `-d` | `normal` | Preset maze size: `easy`, `normal` or `hard` |
| `--algorithm` | `-A` | `backtracker` | How the maze is carved: `backtracker`, `prim` or `division` |
| `--braid` | `-b` | `0` | Open this share of the dead ends, from `0` for none to `1` for all |
| `--seed` | `-s` | chosen at random | Seed for the maze generator |
| `--collectibles` | `-c` | `0` | Scatter this many pickups through the maze |
| `--mode` | `-m` | `plain` | How the maze is played: `plain`, `chase` or `quest` |
| `--chase-point` | | `55` | Share of the maze walked before the chase begins, from `20` to `90` |
| `--chase-speed` | | `2` | How fast the chaser moves, from `0` for the slowest preset to `5` |
| `--quest-stages` | | `3` | How many doors a quest shuts the way on with, from `1` to `9` |
| `--save` | `-o` | | Write the maze to a file so it can be played again, or to standard output as `-` |
| `--load` | `-l` | | Play the maze saved in a file instead of generating one, or in standard input as `-` |
| `--wall-char` | | `*` | Character a wall is drawn with in a picture `--load` reads and `--save` writes |
| `--open-char` | | space | Character an open cell is drawn with in the same |
| `--style` | | `ascii` | Characters the maze is drawn with: `ascii`, `box` or `block` |
| `--format` | `-f` | `text` | How the maze is written: `text`, the picture, or `json`, a document |
| `--solve` | `-S` | off | Print the solution path overlaid on the maze |
| `--animate` | `-a` | off | Step through the solver's search on screen |
| `--stats` | | off | Print what the maze measures under it: `cells` and `open` over the drawn picture, then dead ends, junctions, longest corridor, solution, the share of the maze it walks and a difficulty score |
| `--quiet` | `-q` | off | Print the maze and nothing else: no banner, no seed line, no prompt |
| `--version` | `-V` | | Show the installed version and exit |
| `--help` | `-h` | | Show usage and exit |

Note that the short flag for height is a capital `-H`. Lowercase `-h` is
reserved by argparse for `--help`. The same goes for `-S` and `-s`: capital
`-S` solves the maze, lowercase `-s` seeds it, and capital `-A` picks the
algorithm. The short flag for `--save` is `-o`, as in an output file, since
`-s` is already the seed. `--wall-char` and `--open-char` have no short
flags: they are a file's characters rather than everyday typing. `-m` is the
mode; the chase options and `--quest-stages` have no short flags, being
settings for a mode rather than everyday typing. `--stats` has none either, there being no letter
left that reads as it: `-s` is the seed and `-S` solves. `--style` has none
for the same reason, both `s` letters being spoken for.

`--stats` prints under the maze rather than into it, so the picture is the
one a run without it draws. A quiet run still reports the measurements,
because a flag that was asked for is not what `--quiet` drops, and this is
how `--solve` is already read. A `--format json` run prints the document
alone, carrying the same measurements under its `stats` key instead of
printing them underneath.

A run that braided reports one tally the others do not: how many dead ends
`--braid` opened, beside how many are left. [Reading a maze](analysis.html)
sets out every measurement, and what the difficulty score is made of.

A maze is drawn with walls between cells, so a maze of `W` by `H` cells
renders as `W * 2 + 1` characters wide and `H * 2 + 1` characters tall.

`--stats` counts `cells` and `open` over that drawn picture rather than over
the `W` by `H` that was asked for, so `python -m py_maze -d easy --stats`
reports `cells 169` for a maze of 6 by 6 cells: 13 characters each way, walls
counted alongside the positions the player can stand on. Every other tally
reads the same picture, which is the maze the solver crosses and the player
walks.

Values below 2 cells cannot produce a maze with an interior path, so they
are rejected:

```bash
python -m py_maze -w 1
```

**Output:**

```
usage: py_maze [-h] [--width WIDTH] [--height HEIGHT]
               [--difficulty {easy,normal,hard}]
               [--algorithm {backtracker,prim,division}] [--braid [SHARE]]
               [--seed SEED] [--collectibles COUNT]
               [--mode {plain,chase,quest}] [--chase-point PERCENT]
               [--chase-speed PRESET] [--quest-stages COUNT] [--save FILE]
               [--load FILE] [--wall-char CHAR] [--open-char CHAR]
               [--style {ascii,box,block}] [--format {text,json}] [--solve]
               [--animate] [--stats] [--quiet] [--version]
py_maze: error: argument --width/-w: maze dimensions must be at least 2 cells, got 1
```

## Difficulty Presets

Each preset is just a maze size, so picking one is a shorter way of passing
`--width` and `--height`:

| Preset | Size in cells | Rendered size |
| --- | --- | --- |
| `easy` | 6 by 6 | 13 by 13 characters |
| `normal` | 9 by 11 | 19 by 23 characters |
| `hard` | 16 by 20 | 33 by 41 characters |

```bash
python -m py_maze --difficulty hard
```

`normal` is the size py_maze has always generated, so a run with no options
is unchanged. Either dimension can still be set by hand, and doing so
overrides that half of the preset:

```bash
# a hard maze, but only 8 cells tall
python -m py_maze -d hard -H 8
```

## Fitting the Terminal

A maze larger than the screen scrolls out of view and cannot be played, so
sizes are measured against the terminal before the maze is generated. When a
requested size does not fit, it is capped to the largest one that does and a
warning explains the change:

```bash
python -m py_maze -w 60 -H 60
```

**Output (on an 80 by 24 terminal):**

```
warning: --width 60 needs 121 columns but only 80 are available; using 39
warning: --height 60 needs 121 rows but only 19 are available; using 9
```

Five rows are reserved for the `start` and `end` markers, the status line, the
spacer and the controls line, which is why the height allowance is smaller
than the terminal is tall.

Those five lines stand six rows tall on a terminal too narrow for the
controls line, which carries it onto the row below. The reserve counts the
rows rather than the lines, so a narrow terminal gives up one more cell of
height and the maze it carves is still one the terminal can show whole:

```bash
python -m py_maze -w 60 -H 60
```

**Output (on a 50 by 24 terminal):**

```
warning: --width 60 needs 121 columns but only 50 are available; using 24
warning: --height 60 needs 121 rows but only 18 are available; using 8
```

The line is the mode's, so a quest reserves the rows its own longer line
needs: the plain line is 60 characters and the quest one is 79, and there are
widths where the two differ by a row of maze.

The status line is counted the same way, and it is the other line of those
five that can outrun the terminal. How wide it will be is settled before the
maze is carved: a collectible tally is on it whenever `--collectibles` asks
for any, and an inventory tally whenever the mode fills one, so
`--mode quest --collectibles 9` draws 47 characters before a key has been
pressed. On a terminal narrower than that it takes a second row, and the
reserve is seven rows rather than six:

```bash
python -m py_maze -w 60 -H 60 --mode quest --collectibles 9
```

**Output (on a 40 by 24 terminal):**

```
warning: --width 60 needs 121 columns but only 40 are available; using 19
warning: --height 60 needs 121 rows but only 17 are available; using 8
```

Only the maze rows are measured against the terminal's columns, which is why
these two lines are the ones that wrap: `--width` caps a maze row to the
columns there are, and nothing caps the foot. The `start` and `end` markers
and the spacer never reach the edge of a terminal with room for a maze in it.

Two limits apply to the capping:

- Mazes are never capped below the 2 cell minimum. If the terminal cannot
  hold even the smallest maze, the requested size is generated as asked and
  the warning says the maze will not fit on screen.
- Nothing is capped when the output is piped or redirected, since there is no
  terminal to fit. Writing a large maze to a file works exactly as before:

```bash
python -m py_maze -w 60 -H 60 > maze.txt
```

A difficulty preset is capped the same way, so `--difficulty hard` on a small
terminal generates the largest hard-ish maze that fits.

## Drawing Styles

A maze is drawn one character to a cell: a wall, or a space the player can
stand on. `--style` picks which characters those are. It changes nothing
about the maze, the solver or the keys, only what the picture is made of:

| Style | Wall | Draws |
| --- | --- | --- |
| `ascii` | `*` | Asterisk walls, as py_maze has always drawn one |
| `box` | the light cross | Box-drawing walls, which join up into a lattice |
| `block` | the full block | Solid walls, for a font the asterisk reads poorly in |

`ascii` is the default, so a run naming no style draws exactly what py_maze
drew before the option existed, and naming it draws the same picture again:

```bash
python -m py_maze -d easy --seed 2024 -q --style ascii
```

**Output:**

```
start
* ***********
* *     *   *
* *** * *** *
*   * *     *
*** * *******
*   *       *
* *** ***** *
*   * *   * *
*** * * *** *
*   *   *   *
* ******* * *
*         * *
*********** *
end
```

The same maze, drawn with the light box-drawing characters:

```bash
python -m py_maze -d easy --seed 2024 -q --style box
```

**Output:**

<figure class="maze-figure">
<img src="assets/mazes/style-box.svg" width="208" height="208"
     alt="A thirteen by thirteen maze whose walls are drawn as a lattice: each wall cell is a bar across it and a bar down it, and the bars of neighbouring cells join into unbroken lines.">
<figcaption>Drawn as the shapes the characters stand for, so the lattice joins up here the way it joins up in a terminal rather than the way the browser's own monospace font happens to set it. The characters themselves are under the picture.</figcaption>
</figure>

<details class="maze-text">
<summary>The same maze as characters</summary>
<pre><code>start
┼ ┼┼┼┼┼┼┼┼┼┼┼
┼ ┼     ┼   ┼
┼ ┼┼┼ ┼ ┼┼┼ ┼
┼   ┼ ┼     ┼
┼┼┼ ┼ ┼┼┼┼┼┼┼
┼   ┼       ┼
┼ ┼┼┼ ┼┼┼┼┼ ┼
┼   ┼ ┼   ┼ ┼
┼┼┼ ┼ ┼ ┼┼┼ ┼
┼   ┼   ┼   ┼
┼ ┼┼┼┼┼┼┼ ┼ ┼
┼         ┼ ┼
┼┼┼┼┼┼┼┼┼┼┼ ┼
end
</code></pre>
</details>

A wall here is a whole cell rather than the edge of one, so the character
has to fill a cell. The light cross is the one box-drawing character that
joins to the cell beside it on all four sides, which is why a run of them
reads as the lattice a maze is; a corner or a straight piece would read as a
wall with the wrong ends on it.

`block` is for a terminal whose font leaves the asterisk hard to pick out
from the spaces around it. The cell stays a space, so the maze reads as one
wall with the corridors cut out of it rather than as a grid of characters:

```bash
python -m py_maze -d easy --seed 2024 -q --style block
```

**Output:**

<figure class="maze-figure">
<img src="assets/mazes/style-block.svg" width="208" height="208"
     alt="A thirteen by thirteen maze whose walls are drawn as solid filled cells, so the maze reads as one wall with the corridors cut out of it.">
<figcaption>Drawn as the shapes the characters stand for, so the wall is solid here rather than seamed by the line height the prose around it uses. The characters themselves are under the picture.</figcaption>
</figure>

<details class="maze-text">
<summary>The same maze as characters</summary>
<pre><code>start
█ ███████████
█ █     █   █
█ ███ █ ███ █
█   █ █     █
███ █ ███████
█   █       █
█ ███ █████ █
█   █ █   █ █
███ █ █ ███ █
█   █   █   █
█ ███████ █ █
█         █ █
███████████ █
end
</code></pre>
</details>

A style carries every marker a picture is made of, a mode's own included,
so whatever is laid over the maze is drawn in the style the run is drawing
in. Almost all of it is the same in all three: the player is an `o`, the
solution a `.`, a pickup a `$`, the chaser an `X`, a quest's box a `&` and
its guide an `@`, because each of those is read against the corridor it
stands on and a corridor is a space in every style.

**A shut door is the one marker read against the wall**, and it is the one
that moves. Quest mode's `#` was picked to out-weigh the `*` it stands
against, nothing on a terminal out-weighs the full block, and a cell that
reads lighter than a wall reads as more passable than one - which is the
opposite of what a shut door means. So `block` draws the door with the dark
shade `▓` instead: it fills its cell where a corridor is empty, so it reads
as a piece of the wall rather than as a gap in one, and it still reads apart
from the wall, so a player can see which cell the door is. `box` keeps the
`#`, its light cross being lighter than the asterisk that glyph already
out-weighs.

Two things about a style are easy to miss, because neither of them says
anything at the terminal.

**A style the destination cannot carry falls back to `ascii`**, without a
word, the way the win banner falls back to its plain wording. What decides
it is the encoding of the stream being written to, and on Windows that is
not the console's code page: CPython writes to a console through
`WriteConsoleW`, so `sys.stdout.encoding` reads `utf-8` there whatever `chcp`
is set to, and both of these walls draw at `chcp 1252` as readily as at
`chcp 437`. The fallback fires where a stream really names a legacy code
page, and there are two such destinations. One is output redirected to a
file or a pipe under such a locale, where the stream takes the locale's own
code page: `cp437` and `cp850` carry both of these walls while `cp1252`
carries neither. The other is a run with `PYTHONLEGACYWINDOWSSTDIO=1`,
which puts the legacy writer back in front of the console - and there
`sys.stdout.encoding` names a legacy code page rather than `utf-8`, so the
fallback can fire at all. *Which* legacy code page is the interpreter's
answer and not py_maze's. An interpreter without the fix for
[CPython gh-86427](https://github.com/python/cpython/issues/86427) names
the process's ANSI code page, so `chcp` decides no more there than it does
on a console: at `chcp 437` with the variable set `sys.stdout.encoding`
reads `cp1252` and both of these walls fall back, though `cp437` carries
them. An interpreter carrying that fix names the console's output code page
instead, so the same run reads `cp437` and both walls draw. Measured on
`windows-latest` on 12-24-26: `cp1252` on Python 3.10, 3.11 and 3.12, and
`cp437` on 3.13. So a run under the variable has to be asked rather than
assumed, and what it is asked is the stream's encoding - never the
console's code page, which neither destination reads. The whole style
falls back rather than the one character that failed, so a picture is never
half in one style and half in another.

**A maze is saved in `ascii` whatever it is drawn in.** The save format
fixes the characters a picture is read back from, so a file drawn with the
lattice is one `--load` would turn down. `--style` names what the screen is
drawn with; `--wall-char` and `--open-char` name what a *file* is drawn
with, and they are the only way to change that.

### What a named pair costs

`--wall-char` and `--open-char` name the characters a picture is written
with as well as the ones it is read with, so a maze can go out in the
characters it will come back in:

```bash
python -m py_maze --wall-char '#' --open-char '.' --save drawn.txt
python -m py_maze --load drawn.txt --wall-char '#' --open-char '.'
```

**Say it plainly: a picture drawn with anything but the format's own `*` and
space is no longer a save file.** The `# py_maze save` header is what tells
a reader the format decides a file's characters, so it can only ever stand
over a file drawn with them - and py_maze leaves it off rather than writing
a header that would make `--load` read the file with the wrong characters
and turn it down. What a named pair writes is a plain picture. Three things
follow from that, and all three are the point of the option rather than
faults in it:

- **The file has no header**, so `--load` needs the same two characters
  named to it again. A reader that is handed the file and not the command
  line has no way to work out what it was drawn with.
- **The seed line goes with the header** where the pair could have drawn
  one. A comment is a line the maze itself could not have drawn, so a
  picture drawn with `#` carries no seed comment: the reader would read it
  as a row. Drawn with any other pair - `+` and `.`, say - the seed line is
  written and read back as usual.
- **Only the lattice changes.** A collectible is still drawn with `$`, the
  character the reader looks for, and a document written with `--format
  json` is the same document whatever the pair: a document carries the grid
  as JSON, which has no characters to change.

**A pair this maze could not be read back from is refused rather than
written.** py_maze reads the picture back before it writes it, with the
characters `--load` would be given, and stops with an option error - status
`2`, and no file on disk - where what comes back is not the maze that went
in. Two pairs are refused that way:

| The pair | Why the reader loses the maze |
| --- | --- |
| A wall or a cell drawn with `$` | `$` is the collectible marker, so a maze with pickups comes back with them in the wrong places, or with every open cell holding one |
| A whitespace wall, for a maze with a row of nothing but wall | That row is a blank line, and a reader skips blank lines, so the maze comes back a row short |

The second one is refused for the maze rather than for the pair: a maze
with no such row round trips through the very pair that is refused here, so
the reading is what decides and not a rule about characters.

**One row is refused whatever the pair, the format's own included.** A row
that draws as nothing but whitespace is a line the reader skips, so the
picture would come back a row short - and with the format's own space for
an open cell, that is a row of nothing but open cells. py_maze refuses it
the same way, with status `2` and no file on disk, and says `--save` rather
than naming two options a run drawing in the default pair has no need of.
The maze still has a picture form, and the refusal names it: a pair that
draws that row with a non-whitespace character carries it - `--open-char .`
over a row of open cells - and so does `--format json`, a grid entry being a
row whether or not the default pair could draw it. No maze py_maze
carves has such a row - the left and right columns are wall - so the route
in is a document loaded with `--load` or a grid built by a caller of the
library. That one is read off the drawn lines rather than out of a reading,
so a save still pays for no reading it did not already pay for.

## Game Modes

A mode is the maze that is already there played differently: the same grid,
the same solver, the same picture and the same keys. A run naming no mode
plays exactly as py_maze always has.

| Mode | Playing it |
| --- | --- |
| `plain` | Walk from the entrance to the exit |
| `chase` | The same walk, with something following you |
| `quest` | The way on is shut until you find what opens it |

```bash
python -m py_maze --mode chase
```

An option belonging to a mode is ignored by every other one, so passing
`--chase-point` to a plain game does no harm and changes nothing.

[Game modes](modes.html) is the page for all three: what each one plays
like, what each one draws and the options belonging to each. What follows
here is how the options themselves read a value.

### Chase Mode

Nothing follows the player at first. Once they have walked far enough into
the maze, a chaser appears at the entrance and starts after them, drawn with
an `X`. It walks the route the solver finds from itself to wherever the
player is standing, so it never crosses a wall and it turns when they turn.

Being caught ends the run the way the exit does: the same tallies, with a
line naming which of the two happened.

`--chase-point` is how far in the chase begins, as a share of the maze the
player has walked. It is read off the solution measured as the straight runs
it is made of, so a route of four runs of 4, 2, 5 and 3 steps totals 14 and
the default of 55 begins the chase 7.7 steps along it:

```bash
# start the chase a fifth of the way in, and give it the fastest preset
python -m py_maze --mode chase --chase-point 20 --chase-speed 5
```

`--chase-speed` names one of six preset speeds rather than a delay. The
preset is the moves the chaser makes in a second: `0` is one a second,
rising by one to `5` at six a second.

| Given | Read as |
| --- | --- |
| A number inside the range | Itself |
| A number under the range | The bottom of it, `20` or `0` |
| A number over the range | The top of it, `90` or `5` |
| A decimal | The nearest whole number, `60.5` becoming `61` |
| Something that is not a number | A notice, and the run carries on without it |

The last of those is not an error and does not stop the run:

```bash
python -m py_maze --mode chase --chase-point a34
```

**Output on standard error:**

```
py_maze: --chase-point: 'a34' is not a number, carrying on without it
```

### Quest Mode

The way on is shut by a door, drawn `#`, and what opens it is in a box,
drawn `&`, hidden in the part of the maze the player can already reach.
A guide, drawn `@`, waits just inside the entrance and says what the next
errand is when `n` is pressed. Those are the glyphs of the default style;
`--style block` draws the door with the dark shade instead, for the reason
[Drawing Styles](#drawing-styles) gives.

`--quest-stages` is how many door-and-box pairs the chain runs to, from `1`
to `9`:

```bash
python -m py_maze --mode quest --quest-stages 5
```

It shapes the maze before a word is drawn, the way `--collectibles` and
`--braid` do, so unlike the chase options it is refused rather than settled
into its range:

```bash
python -m py_maze --mode quest --quest-stages 40
```

**Output on standard error:**

```
py_maze: error: argument --quest-stages: a quest runs from 1 to 9 stages, got 40
```

The maze is then played with the default chase point, exactly as though the
option had not been given. The notice goes to standard error, so a `--quiet`
run's standard output is still the maze and nothing else.

Nothing is walked by the chaser until the player is at least a fifth of the
way in, which is what stops it reaching them the moment it appears, and the
default speed is one a player who keeps moving matches without hurrying.
Standing still is what a chase punishes.

## Status codes

A run that could not do what it was asked exits with a code naming what went
wrong. Those are tabled under
[Scripting py_maze](scripting.md#status-codes), along with everything else a
script needs.
