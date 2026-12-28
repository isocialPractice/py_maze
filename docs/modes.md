---
title: Game modes
summary: >-
  The three ways a maze can be played, the options belonging to each one and
  the markers each one draws.
toc: true
---

A mode is the maze that is already there played differently: the same grid,
the same solver, the same picture and the same keys. `--mode` picks one, and
a run naming none plays exactly as py_maze always has.

| Mode | Short | Playing it | Its own options |
| --- | --- | --- | --- |
| `plain` | `-m plain` | Walk from the entrance to the exit. The default | |
| `chase` | `-m chase` | The same walk, with something following you | `--chase-point`, `--chase-speed` |
| `quest` | `-m quest` | The way on is shut until you find what opens it | `--quest-stages` |

An option belonging to a mode is ignored by every other one, so passing
`--chase-point` to a quest does no harm and changes nothing.

## What Each Mode Draws

Every mode draws the same maze with the same `o` player. What a mode adds
is its own markers, and no two modes share one. The characters below are the
`ascii` style's, which is what a run draws with unless `--style` says
otherwise, and [drawing styles](options.html#drawing-styles) says which of
them another style re-picks:

| Marker | Mode | What it is |
| --- | --- | --- |
| `o` | every mode | The player |
| `$` | every mode | A collectible waiting to be picked up |
| `?` | every mode | The cell a hint is lighting up |
| `X` | `chase` | The chaser, drawn over the player on the step that catches them |
| `#` | `quest` | A door you cannot pass yet, shut until you carry the item that opens it |
| `&` | `quest` | A box, with an item still in it |
| `@` | `quest` | The guide, who says what the next errand is |

A `#` is a door and not a corridor, and the glyph is chosen to say so.
Nothing on the play screen names a marker - the screen carries the maze,
the tally and the controls line, and no room to spare for a legend - so
a player meeting a door for the first time has only the character to
read. Up to 1.0.0a6 that character was `+`, which in most terminal fonts
is the lighter mark of the two: four thin arms through the middle of its
cell against the `*`'s heavier six, so a cell holding one *looked* more
passable than the wall it stood in, which is the opposite of what it
means. `#` reads heavier than `*` instead, which is the way round that
matches it.

That argument is made against the asterisk, so it belongs to the `ascii`
style rather than to every style. `--style block` draws its wall with the
full block, which nothing out-weighs, so that style draws the door with the
dark shade `▓`: a filled cell where a corridor is empty, which reads as a
piece of the wall rather than as a gap in one. `--style box` keeps the `#`,
its wall being lighter than the asterisk. Whichever glyph is drawn, the
convention is the one this table states: the door is shut, and the way
through it is the item.

None of the three quest markers is a character a maze is ever saved as. A
picture can draw a door and cannot say which item opens it, so a picture
carrying one is refused exactly as a picture carrying a `.` is, and the JSON
document is the form that round-trips a quest maze. [The save file
format](save-format.html) has the whole of that.

## Plain Mode

The walk from the entrance at the top to the exit at the bottom, with a
timer and a move counter running and `h` lighting up the next step of the
way through. Everything in [how to play](playing.html) is this mode, and
every other mode is this mode with something added.

```bash
python -m py_maze --mode plain
```

## Chase Mode

Nothing follows the player at first. Once they have walked far enough into
the maze, a chaser appears at the entrance and starts after them, drawn with
an `X`. It walks the route the solver finds from itself to wherever the
player is standing, so it never crosses a wall and it turns when they turn.

Being caught ends the run the way the exit does: the same tallies, with a
line naming which of the two happened.

```bash
# start the chase a fifth of the way in, and give it the fastest preset
python -m py_maze --mode chase --chase-point 20 --chase-speed 5
```

`--chase-point` is how far in the chase begins, as a whole percent of the
maze the player has walked, from `20` to `90`. `--chase-speed` names one of
six preset speeds rather than a delay: the preset is the moves the chaser
makes in a second, so `0` is one a second and `5` is six.
[Command-line options](options.html#game-modes) has how each reads a value
it was not expecting.

## Quest Mode

The maze is the same and the way on is shut. A **door**, drawn `#`, stays
closed until the matching item is carried; the item is in a **box**, drawn
`&`, somewhere in the part of the maze the player can already reach. Opening
door one reaches the part of the maze box two is hidden in, and so on, so a
quest maze is played for what is in it rather than only for the way out.
Those are the `ascii` style's glyphs, as the table above says, and
`--style block` draws the door with the dark shade `▓` instead, for the
reason [drawing styles](options.html#drawing-styles) gives.

```bash
python -m py_maze --mode quest --quest-stages 4
```

`--quest-stages` is how many door-and-box pairs the chain runs to, from `1`
to `9`, defaulting to `3`. The doors are spaced evenly along the route
through the maze, so a quest of three shuts it a quarter, a half and three
quarters of the way along.

Walking onto a box opens it and the item is yours. Walking into a door whose
item you are not carrying costs nothing: the step is refused the way walking
into a wall is, and no move is counted. Walking into one whose item you are
carrying opens it, and it stays open - nothing is ever spent.

The running tally under the maze gains the inventory, and so does the
end-of-game summary:

```
time 0:42   moves 61   items 2/3
```

### The Guide

A quest maze has somebody in it. The guide waits just inside the entrance,
drawn `@`, and answers from anywhere in the maze: press `n` and it lights up
where the errand in front of you is and says what it is in words. The two
come down at different times, because they are read at different speeds. The
cell has the moment a solution hint has; the words are a sentence and stay
for six seconds, with the game still being played underneath them - the clock
counts, and a step taken while the answer is up is a step like any other.

It is a second kind of hint rather than a second way to ask for the first.
`h` points at the next step of the way to the exit; `n` points at the box
you still need, or at the door it opens once you are carrying it, and says
so in words where the controls line usually sits:

```
The guide says: item 2 is still in a box, somewhere you can already reach
```

Once every door is open it says so, and from there the maze is an ordinary
walk to the exit.

Every answer is written short enough to fit inside the controls line it is
drawn over, which is 79 characters in quest mode. That is what keeps asking a
question from changing the height of the screen: a console breaks a line on
the column it runs out of, so a sentence longer than the line it replaces
stands a row taller on every console narrow enough to break it further, and
the maze is what pays for that row.

An answer never outlasts the errand it was about. Finding the box it named
rewords it to the door that item opens, on the row it is already on, and
opening that door takes it down, whatever is left of its six seconds: the
errand it was an answer to is finished.

The end of the game takes it down as well, however much of the six seconds
is left. A quit, the exit and the chaser are three ways out of the same maze
and all three print their summary under the frame, where the last row is the
keys again: a sentence about the box you were sent for has nothing to say to
a player who has just stopped looking for it.

### Braiding Opens a Way Round

A quest holds because a carved maze has exactly one route between any two
cells, which is what makes a door on that route a door the player has to
open. `--braid` opens the dead ends and gives the maze a second way through,
and a door with a way round it gates nothing:

```bash
# a quest that can be walked out of without opening anything
python -m py_maze --mode quest --braid
```

That is a real combination rather than an error, and nothing refuses it.
A quest meant to be played as a quest is carved without `--braid`.

### Saving a Quest

Only the JSON document carries a quest:

```bash
python -m py_maze --mode quest --format json --save quest.json
python -m py_maze --mode quest --load quest.json
```

The document records the doors, the boxes and the guide, so the maze loads
back as the same quest with nothing collected. A text save of the same maze
is the plain maze under it - the picture has no room to say which item opens
which door - and loading that one with `--mode quest` lays a fresh chain
into it instead. That chain has a seed of its own: `--seed` where the run
gives one, the seed the picture's header records where it does not, and
fresh randomness where there is neither. [Saving and loading](saving.html)
has the table.

The mode on the loading run is what decides, so the second command above
needs its `--mode quest`. Loading a quest document in any other mode plays
the plain maze under the chain and draws none of it: what is drawn over a
loaded maze is always what is in play on it.
