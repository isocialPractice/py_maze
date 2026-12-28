"""Draw a maze py_maze printed as an SVG picture of it.

Two of the pictures the site shows are drawn with characters a browser
reads badly, and both of them are there to be judged by eye. The light
cross of the `box` style is meant to join into a lattice and the full
block of the `block` style is meant to read as one solid wall; on a page
both are set in whatever monospace face the reader's browser falls back
to, at the line height the prose around them uses, so both arrive with
gaps between the rows that the terminal they were drawn for does not
have. A reader shown those two pages is being shown a style to choose
between, which is the one thing the characters there cannot do.

So those two are drawn here as the shapes the characters stand for: a
full block is the whole cell filled, a light cross is a bar across the
cell and a bar down it, each spanning the cell edge to edge so a run of
them joins up the way the terminal joins them. Nothing is set in a font,
so nothing depends on the reader having one. The colour is the rule
colour DESIGN_LANGUAGE.md records, over no background at all, so one
file reads on the light theme and on the dark one.

The pictures are generated rather than drawn by hand, and committed
rather than built, so that the repository and the site show the same
maze: this reads a picture on standard input and writes the SVG, and the
suite redraws both of them from the commands the page shows and holds
the committed files to what comes out. Regenerating one is two commands,
which docs/development.md also carries:

    python -m py_maze -d easy --seed 2024 -q --style box \\
        | python3 docs/_build/maze_images.py \\
            --out docs/assets/mazes/style-box.svg

A character this knows no shape for is refused rather than guessed at,
so a picture carrying a marker laid over the maze - a player, a pickup,
a solution - is turned down instead of having the marker drawn as a
wall.
"""

import argparse
import os
import sys

__all__ = [
    'SHAPES',
    'draw',
    'read_picture',
    'wall_runs',
]

# the markers py_maze prints above and below a maze, which are prose
# rather than part of the picture
MARKERS = ('start', 'end')

# how wide a cell is drawn. A 13 by 13 maze comes out 208px square,
# which is well inside the measure the pages are set to, and every
# fraction below lands on a whole pixel at this size
CELL = 16

# the walls, in the rule colour DESIGN_LANGUAGE.md records. There is no
# background: the page's own ground shows through, so one file reads on
# both themes rather than there being one file for each
WALL_COLOR = '#6c757d'

# the shapes the characters stand for, as rectangles inside a cell one
# unit square. A rectangle spanning the cell edge to edge across is
# stretched over a run of the same character, which is what makes a row
# of crosses one bar rather than thirteen touching ones
SHAPES = {
    # FULL BLOCK, the wall of the block style
    '\u2588': ((0, 0, 1, 1),),
    # BOX DRAWINGS LIGHT VERTICAL AND HORIZONTAL, the wall of the box
    # style: the one box-drawing character that joins on all four sides
    '\u253c': ((0, 0.4375, 1, 0.125), (0.4375, 0, 0.125, 1)),
}


def read_picture(text):
    """The maze out of what py_maze printed.

    Args:
        text: Everything the run printed

    Returns:
        list: The rows of the picture, without the markers around it and
        without their line endings
    """

    rows = [line.rstrip('\n') for line in text.splitlines()
            if line.strip() not in MARKERS]

    while rows and not rows[-1].strip():
        rows.pop()

    return rows


def wall_runs(rows):
    """Every run of one wall character in the picture, left to right.

    A run rather than a cell apiece so that a wall spanning the maze is
    one rectangle rather than thirteen touching ones, which is what
    keeps a joined-up shape joined up however a browser rounds it.

    Args:
        rows: The picture, as read_picture() returns it

    Returns:
        list: One (x, y, length, character) for each run, in reading
        order
    """

    found = []
    for y, row in enumerate(rows):
        at = None
        for x, character in enumerate(row + ' '):
            if at is not None and character != row[at]:
                found.append((at, y, x - at, row[at]))
                at = None
            if character != ' ' and at is None:
                at = x

    return found


def draw(rows):
    """The SVG picture of a maze.

    Args:
        rows: The picture, as read_picture() returns it

    Returns:
        str: The whole of the SVG document

    Raises:
        ValueError: There is no maze in the picture, or it is drawn with
            a character there is no shape for
    """

    if not rows:
        raise ValueError('there is no maze in that picture')

    unknown = sorted({character for row in rows for character in row
                      if character != ' ' and character not in SHAPES})
    if unknown:
        raise ValueError('no shape is known for %s'
                         % ', '.join('U+%04X' % ord(character)
                                     for character in unknown))

    drawn = []
    for x, y, length, character in wall_runs(rows):
        for left, top, width, height in SHAPES[character]:
            if width == 1:
                # the shape spans the cell across, so one rectangle
                # covers the whole run and a row of crosses is one bar
                drawn.append((round(x * CELL), round((y + top) * CELL),
                              round(length * CELL), round(height * CELL)))
                continue

            for cell in range(length):
                drawn.append((round((x + cell + left) * CELL),
                              round((y + top) * CELL),
                              round(width * CELL), round(height * CELL)))

    path = ''.join('M%d %dh%dv%dh-%dz' % (left, top, width, height, width)
                   for left, top, width, height in drawn)
    width = max(len(row) for row in rows)
    height = len(rows)

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"\n'
        '     width="%d" height="%d" role="img">\n'
        '<title>A %d by %d maze, drawn as the characters it is drawn '
        'with</title>\n'
        '<path fill="%s" d="%s"/>\n'
        '</svg>\n'
        % (width * CELL, height * CELL, width * CELL, height * CELL,
           width, height, WALL_COLOR, path))


def main(argv=None, text=None):
    """Read a picture and write the SVG of it.

    Args:
        argv: The arguments, or None to read them from the command line
        text: The picture, or None to read it from standard input

    Returns:
        int: 0, there being nothing to report but the file
    """

    parser = argparse.ArgumentParser(
        prog='maze_images',
        description='Draw a maze py_maze printed as an SVG picture.')
    parser.add_argument('--out', required=True,
                        help='Where to write the picture')
    options = parser.parse_args(argv)

    picture = draw(read_picture(sys.stdin.read() if text is None else text))

    folder = os.path.dirname(os.path.abspath(options.out))
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)

    with open(options.out, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(picture)

    return 0


if __name__ == '__main__':
    sys.exit(main())
