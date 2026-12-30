---
title: Worked examples
summary: >-
  Three whole jobs, each runnable exactly as it is written: a maze piped
  through another tool, a maze drawn by a script and played by py_maze, and a
  maze read out of a document.
toc: true
---

The rest of the site takes one option at a time. This page takes three whole
jobs instead, each one a command, the files it reads or writes, and exactly
what it prints. Nothing is left out and nothing is abbreviated: every example
is run by the test suite as it is written here, the scripts included, so a
page that has drifted from the package fails a test rather than costing a
reader an afternoon.

Each of them assumes py_maze is on the path, which
[installation](installation.md) sets out, and each fixes the maze with
`--seed` so that the output below is the output you get.

## A Maze Piped Through Another Tool

`--format json` writes the maze as a document on standard output, and nothing
else goes there, so the run stands in a pipeline in front of anything that
reads JSON. The tool on the other end needs to know nothing about py_maze.

This one reports the size of a maze and how hard it scored, which is the shape
of a job worth scripting: a hundred seeds through the same pipe, and the
report says which of them are worth playing.

**`report.py`:**

```python
import json
import sys

maze = json.load(sys.stdin)
print('%d by %d, difficulty %d'
      % (len(maze['grid'][0]), len(maze['grid']), maze['stats']['difficulty']))
```

```bash
python -m py_maze -d easy --seed 2024 --stats --format json | python report.py
```

**Output:**

```
13 by 13, difficulty 36
```

`grid` is the drawn picture as rows of `true` and `false`, so its length and
the length of its first row are the maze's size in characters rather than in
cells - a 6 by 6 maze is 13 by 13 drawn, a wall running between each pair of
cells and around the outside. `stats` is there because `--stats` asked for
it, and `--quiet` is not needed: a document run prints no banner and no seed
line, a document with `Generating maze...` in front of it being no document.

[Scripting py_maze](scripting.md) has the whole of what a document carries,
and [reading a maze](analysis.md) says what each measurement under `stats`
means.

## A Maze Drawn by a Script and Played by py_maze

`--load` reads a picture, and nothing about that picture has to have come
from py_maze. `--wall-char` and `--open-char` say which two characters it was
drawn with, and the rest of the game follows: the solver, the keys, the
renderer and every mode work on a loaded maze exactly as they do on a carved
one.

The script below draws a maze py_maze's own algorithms never would. A carved
maze has one route between any two cells; this is a comb - a corridor along
the bottom with a dead-end tooth climbing from every second cell of it - and
it is drawn by counting rather than by searching.

**`draw.py`:**

```python
WIDTH = 9
HEIGHT = 7

rows = [['#'] * WIDTH for _ in range(HEIGHT)]
for x in range(1, WIDTH - 1, 2):
    for y in range(1, HEIGHT - 1):
        rows[y][x] = '.'
for x in range(1, WIDTH - 1):
    rows[HEIGHT - 2][x] = '.'

rows[0][1] = '.'                    # the way in, on the top row
rows[HEIGHT - 1][WIDTH - 2] = '.'   # and the way out, on the bottom

for row in rows:
    print(''.join(row))
```

```bash
python draw.py > comb.txt
```

**`comb.txt`:**

```
#.#######
#.#.#.#.#
#.#.#.#.#
#.#.#.#.#
#.#.#.#.#
#.......#
#######.#
```

```bash
python -m py_maze --load comb.txt --wall-char '#' --open-char '.' --solve --quiet
```

**Output:**

```
start
*.*******
*.* * * *
*.* * * *
*.* * * *
*.* * * *
*.......*
*******.*
end
```

The picture comes back drawn in py_maze's own characters because that is what
the screen is drawn with - `--style` is what changes those - and the solution
runs down the first tooth, along the corridor and out, leaving the other three
teeth as the dead ends they are. Drop `--solve` and `--quiet` and the same
file is a maze to play with the arrow keys.

A drawn maze needs its way in on the top row and its way out on the bottom,
which is the pair of open cells the two lines at the end of the script put
there. What else the two options reach is on
[loading a maze drawn by something else](scripting.md#loading-a-maze-drawn-by-something-else).

## A Maze Read Out of a Document

The same `--load` reads the document form, and a document says outright what
a picture leaves to be worked out: where the entrance and the exit are, and
where the pickups were put. A program writing one does not have to draw
anything at all.

This document was written by hand rather than by py_maze. `py_maze` is the
format's version, `grid` is the maze with `true` for a wall, `entrance` and
`exit` are the two cells the walk runs between, and `collectibles` is where
the pickups are - each of them an `[x, y]` pair indexing the drawn picture.

**`hand.json`:**

```json
{"py_maze": 1, "entrance": [1, 0], "exit": [5, 4],
 "collectibles": [[1, 3], [5, 1]],
 "grid": [[true, false, true, true, true, true, true],
          [true, false, true, false, false, false, true],
          [true, false, true, true, true, false, true],
          [true, false, false, false, false, false, true],
          [true, true, true, true, true, false, true]]}
```

```bash
python -m py_maze --load hand.json --quiet --stats
```

**Output:**

```
start
* *****
* *  $*
* *** *
*$    *
***** *
end
cells 35   open 13   dead ends 1   junctions 1
longest corridor 5   solution 8   solution share 69%   difficulty 31
```

The two `$` are the collectibles the document placed, drawn where it asked for
them, and the measurements under the maze are read off the grid that was
handed over rather than off one py_maze carved. A document carrying no
`collectibles` key is read as a maze with none, and one carrying `seed` or
`solution` is read without either being recomputed.

[The save file format](save-format.md) specifies every key, including the
ones left out above, and [saving and loading](saving.md) covers the picture
form of the same file.
