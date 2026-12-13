#!/usr/bin/env python3
"""Drawing a maze, and measuring the terminal it is drawn in.

Every picture py_maze produces comes from here: the maze printed at the end
of a run, the in-game screen, a solved maze, the frames of the animated
solver and the body of a save file. They all go through :func:`maze_lines`,
so an overlay marker lands the same way in all of them.

An overlay is a ``(marker, cells)`` pair. :func:`maze_lines` takes a
sequence of them and the first pair holding a cell decides what is drawn
there, so the pairs run from the most important marker to the least.
"""

import collections
import os
import shutil
import sys
import time

from .grid import MIN_DIMENSION
from .solving import search_frames

__all__ = [
    'ANSI_CLEAR',
    'ANSI_CLEAR_LINE',
    'ANSI_HOME',
    'ANSI_ROW',
    'ASCII_STYLE',
    'BLOCK_STYLE',
    'BOX_DRAWING_STYLE',
    'BOX_MARKER',
    'CHASER_MARKER',
    'COLLECTIBLE_MARKER',
    'CUT_ABOVE',
    'CUT_BELOW',
    'CUT_FORMAT',
    'DEFAULT_STYLE',
    'DOOR_MARKER',
    'FRAME_DELAY',
    'FRAME_FOOT_ROWS',
    'FRAME_HEAD_ROWS',
    'FRONTIER_MARKER',
    'GUIDE_MARKER',
    'HINT_MARKER',
    'LAST_BMP_CODE_POINT',
    'OPEN_MARKER',
    'PLAYER_MARKER',
    'RENDER_ROW_OVERHEAD',
    'SOLUTION_MARKER',
    'STYLES',
    'STYLE_NOTES',
    'VISITED_MARKER',
    'WALL_MARKER',
    'WINDOWS_TERMINAL_VARIABLE',
    'MazeStyle',
    'animate_search',
    'ansi_enabled',
    'can_display',
    'can_encode',
    'clear_screen',
    'collectible_overlay',
    'cut_marker',
    'drawable_style',
    'fit_dimension',
    'fit_frame',
    'fit_to_terminal',
    'format_duration',
    'frame_diff',
    'frame_height',
    'frame_text',
    'frame_wraps',
    'line_fills_row',
    'maze_lines',
    'named_style',
    'print_maze',
    'quest_overlay',
    'solution_overlay',
    'stats_lines',
    'status_line',
    'style_name',
    'summary_lines',
    'terminal_size',
    'wipe_rows',
    'wrap_on_spaces',
]

# characters the maze itself is drawn with
WALL_MARKER = '*'
OPEN_MARKER = ' '

# characters drawn over the maze
PLAYER_MARKER = 'o'
SOLUTION_MARKER = '.'
VISITED_MARKER = '~'
FRONTIER_MARKER = '?'
HINT_MARKER = '?'
COLLECTIBLE_MARKER = '$'
CHASER_MARKER = 'X'

# the characters a quest is drawn with: a door still shut, a box with an
# item in it, and the character who says what the next errand is. None of
# them is a character a maze is saved as - a picture says there is a door
# and cannot say which item opens it - so all three are drawn on screen
# and refused by the save format, as the player and the solution are.
#
# The door is the one marker whose glyph has to argue against the wall
# beside it. A shut door is impassable and nothing on the play screen
# says so, so the glyph is the whole of the telling: '+' draws four thin
# arms centred in the cell against the asterisk's heavier six, and a
# cell that reads lighter than a wall reads as more passable than one.
# '#' is the one common ASCII glyph that reads heavier than '*', and it
# needs no room on the controls line to explain itself. It is also the
# character a save file opens a comment with, which costs nothing: no
# marker reaches a file at all. save_lines draws the grid through
# SAVE_CHARS and lays nothing over it but the collectibles, so a
# reader never meets a '#' inside a grid in the first place.
#
# What makes it safe is that, and not the column a door sits on. A
# door does reach column 0: a loaded picture whose route runs along
# its left edge puts one there, and parse_save reads a line opening
# with '#' as a comment whenever '#' is not one of the picture's own
# characters, so such a row would be dropped rather than refused as
# the unexpected character it is anywhere else on the line. That only
# ever happens to a grid drawn on screen, which nothing reads back
#
# The chaser above and the three markers this block introduces - the
# door, the box and the guide - are the ascii style's answers rather
# than every style's, and MazeStyle carries them as fields of its own
# so that a style says what a mode draws in it. The door is the one
# whose argument a new wall can take out from under it: '#' out-weighs
# the asterisk and the light cross both, so the box style keeps it,
# and nothing out-weighs a full block, so BLOCK_STYLE re-picks it and
# leaves the other three alone
DOOR_MARKER = '#'
BOX_MARKER = '&'
GUIDE_MARKER = '@'


class MazeStyle(collections.namedtuple(
        'MazeStyle',
        ('wall', 'open_cell', 'player', 'solution', 'frontier', 'visited',
         'hint', 'collectible', 'chaser', 'door', 'box', 'guide'))):
    """The characters one drawing of a maze is made of.

    Every marker above, gathered so that a second way of drawing a maze
    is a second object rather than a branch inside :func:`maze_lines`.
    The wall and the open cell belong here for the same reason the
    player and the solution do: they are characters a picture is made
    out of, not facts about the maze, and a caller who wants the
    lattice drawn differently wants all of them settled together.

    Every field is exactly one character. A maze is drawn one character
    to a cell, and every measurement taken of a frame - the row a line
    fills, the window a console is cut to, the lines a redraw has to
    write again - counts characters, so a marker two characters wide
    would move the whole picture rather than change what is on it.

    The last four are a mode's own: the chaser chase mode sets on the
    player, and the shut door, the box and the guide of a quest. They
    are fields here because a mode draws on the screen the style drew,
    and a glyph picked against one wall can say something else beside
    another - a shut door has to read heavier than the wall it is set
    against, as the comment above sets out, which '#' does beside an
    asterisk and does not beside a full block. None of those arguments
    is made twice: :data:`ASCII_STYLE` names the module constants, and
    a style built from it with ``_replace`` re-picks the fields its own
    wall breaks and inherits the rest.
    """

    __slots__ = ()


# the style py_maze has always drawn with, so a run naming none draws
# exactly what it drew before there was an option. It is built out of
# the constants above rather than repeating their characters, so the
# default style and the markers a caller imports by name cannot drift
ASCII_STYLE = MazeStyle(wall=WALL_MARKER, open_cell=OPEN_MARKER,
                        player=PLAYER_MARKER, solution=SOLUTION_MARKER,
                        frontier=FRONTIER_MARKER, visited=VISITED_MARKER,
                        hint=HINT_MARKER, collectible=COLLECTIBLE_MARKER,
                        chaser=CHASER_MARKER, door=DOOR_MARKER,
                        box=BOX_MARKER, guide=GUIDE_MARKER)

# the same maze drawn with the light box-drawing characters. The wall is
# the one field that changes: a wall is a whole cell here rather than
# the edge of one, so the character has to fill a cell, and the light
# cross is the only one in that set that joins to the cell beside it on
# all four sides - a run of them reads as the lattice a maze is, where
# a corner or a straight piece would read as a wall with the wrong ends
# on it. What is drawn over the lattice stays as it is: those markers
# are read against whatever the wall turns out to be, and all of them
# already draw wherever this wall does. The door is read against the
# wall rather than against the corridor, and the light cross is
# lighter than the asterisk its glyph was picked against, so '#'
# out-weighs this wall as well and the argument holds unchanged
BOX_DRAWING_STYLE = ASCII_STYLE._replace(
    wall='\N{BOX DRAWINGS LIGHT VERTICAL AND HORIZONTAL}')

# the same maze drawn with a solid block, for a console whose font
# leaves the asterisk hard to pick out from the spaces around it. The
# open cell stays a space, so the maze reads as one wall with the
# corridors cut out of it rather than as a grid of characters.
#
# The door is the one marker this wall takes the argument out from
# under. Nothing reads heavier than a full block, so the ascii '#'
# arrives lighter than the wall it is set against and says the
# opposite of what a shut door means. The dark shade answers from the
# other side instead: it fills its cell with ink where a corridor is
# empty, so it reads as a piece of the wall rather than as a gap in
# one, and it still reads apart from the full block, so a player can
# see which cell the door is. It sits in the same code pages as the
# wall - cp437 and cp850 carry both, cp1252 neither - so the style is
# carried or falls back whole, as drawable_style demands of one.
#
# The chaser, the box and the guide are read against the corridor
# rather than against the wall: each is something standing in a
# corridor, and a space is what every style leaves around them, so all
# three keep the glyph the ascii style picked
BLOCK_STYLE = ASCII_STYLE._replace(wall='\N{FULL BLOCK}',
                                   door='\N{DARK SHADE}')

# the name each style answers to, and the characters it draws with
STYLES = {
    'ascii': ASCII_STYLE,
    'box': BOX_DRAWING_STYLE,
    'block': BLOCK_STYLE,
}

# what each one looks like, for the --style help text. The note lives
# beside the style so a new one is still a single entry to add
STYLE_NOTES = {
    'ascii': 'asterisk walls, as py_maze has always drawn one',
    'box': 'light box-drawing walls, where the destination carries them',
    'block': 'solid block walls, for a font the asterisk reads poorly in',
}

# the style py_maze has always drawn with, so a bare run is unchanged
DEFAULT_STYLE = 'ascii'

# how a frame's edge marker reads when the window it drew does not
# reach that edge of the maze. `start` and `end` are the only labels on
# a play screen and a player reads them as naming the two ends of the
# maze, because on a console with rows to spare that is what they name.
# A console the frame fills is cut to a window, and the head and foot
# are kept whole, so the markers sit flush against an interior row and
# say the maze ends where the window does - with the exit nowhere on
# screen for the whole of a game. Naming the rows that are off screen
# costs no rows of its own and is true at every width
CUT_FORMAT = '%s %d row%s %s'
CUT_ABOVE = 'above'
CUT_BELOW = 'below'

# seconds each frame of the animated solver stays on screen
FRAME_DELAY = 0.05

# lines a play screen carries above the maze itself: the "start" marker
FRAME_HEAD_ROWS = 1

# lines it carries below the maze: the "end" marker, the status line,
# the blank spacer and the controls line
FRAME_FOOT_ROWS = 4

# lines a play screen carries around the maze itself. They are the
# rows those lines occupy only while each of them fits on a row of its
# own, and two of them reach: the controls line and the status line. A
# console narrower than either carries it onto a second row, which the
# maze is what pays for. So this is the floor :func:`fit_to_terminal`
# reserves, and the two lines it is handed are what raise it
RENDER_ROW_OVERHEAD = FRAME_HEAD_ROWS + FRAME_FOOT_ROWS

# ANSI escape sequences: wipe the screen and put the cursor back at the
# top left, put the cursor there without wiping anything, and wipe the
# rest of the line the cursor is on
ANSI_CLEAR = '\x1b[2J\x1b[H'
ANSI_HOME = '\x1b[H'
ANSI_CLEAR_LINE = '\x1b[K'

# the escape that puts the cursor at the start of a numbered row, with
# the top of the screen as row 1. Taking a row number is what lets a
# redraw address one line rather than walking the cursor down to it
ANSI_ROW = '\x1b[%d;1H'

# console mode flag that makes a Windows console read an escape sequence
# rather than print it, and the handle of the device to set it on
ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
STD_OUTPUT_HANDLE = -11

# the last code point a Windows console screen buffer cell can hold. A
# cell is one UCS-2 code unit, so a character above this is stored as
# U+FFFD and drawn as a replacement character however well the console's
# code page encodes it
LAST_BMP_CODE_POINT = 0xFFFF

# the environment variable Windows Terminal announces itself in. It
# draws a character above the plane the console host it replaced is
# limited to, so the two are not the same destination.
#
# That last claim is Windows Terminal's documented behaviour rather than
# anything measured here: the banners have never been read back inside
# one. Windows Terminal is a packaged application and will not start
# from an unattended run - the `wt.exe` alias, a `-w _new` window, a
# child batch file and `shell:appsFolder` each returned at once and left
# no window and no process - so the console runs kept beside this
# repository can only set the variable and watch the branch below be
# taken. What they do show is that setting it lets both banners through,
# which is the regression that would make every Windows terminal plain
WINDOWS_TERMINAL_VARIABLE = 'WT_SESSION'

# what enable_windows_ansi() last answered, so the console mode is asked
# for and set once rather than once a frame
_windows_ansi = None


def maze_lines(grid, overlays=(), style=None):
    """Draw a maze, with markers laid over it.

    Args:
        grid: 2D list of booleans (True = wall, False = path)
        overlays: Sequence of (marker, cells) pairs. The first pair
            holding a cell decides what is drawn there, so the pairs run
            from the most important marker to the least
        style: The :class:`MazeStyle` the grid itself is drawn with,
            defaulting to :data:`ASCII_STYLE`. The overlays carry their
            own characters, so a caller drawing in another style takes
            them from the same style it passes here

    Returns:
        list: One string per row of the maze
    """

    if style is None:
        style = ASCII_STYLE

    lines = []
    for y, row in enumerate(grid):
        line = ''
        for x, wall in enumerate(row):
            for marker, cells in overlays:
                if (x, y) in cells:
                    line += marker
                    break
            else:
                line += style.wall if wall else style.open_cell
        lines.append(line)

    return lines


def print_maze(grid, overlays=(), stream=None, style=None):
    """Print a maze between its start and end markers.

    Args:
        grid: 2D list of booleans (True = wall, False = path)
        overlays: Sequence of (marker, cells) pairs, as for maze_lines
        stream: Where the maze is written, defaulting to standard output
        style: The :class:`MazeStyle` the maze is drawn with, as for
            maze_lines
    """

    if stream is None:
        stream = sys.stdout

    print("start", file=stream)
    for line in maze_lines(grid, overlays, style):
        print(line, file=stream)
    print("end", file=stream)


def is_a_terminal(stream):
    # Report whether a stream is a terminal that can be drawn over.
    #
    # Args:
    #     stream: The stream to ask about
    #
    # Returns:
    #     True when the stream is a terminal, False when it has been
    #     piped or redirected, or replaced with something that has no
    #     file descriptor to ask about. A stand-in whose fileno()
    #     answers with something that is not a descriptor is the last
    #     of those rather than a fault, so it is refused like the rest

    try:
        return os.isatty(stream.fileno())
    except (AttributeError, TypeError, ValueError, OSError):
        return False


def enable_windows_ansi():
    # Switch a Windows console over to reading escape sequences.
    #
    # Virtual terminal processing is off by default on Windows and is
    # turned on per process, so the answer is worked out once and kept:
    # a console that took the mode keeps it for the rest of the run.
    #
    # Returns:
    #     True when the console honours escape sequences, False when it
    #     refused the mode or there is no console to set it on

    global _windows_ansi

    if _windows_ansi is None:
        try:
            import ctypes

            # a library object of its own, so declaring the signatures
            # below cannot change them for anything else in the process.
            # A handle is pointer-wide, and the default return type
            # would cut a 64-bit one in half
            kernel32 = ctypes.WinDLL('kernel32')
            kernel32.GetStdHandle.restype = ctypes.c_void_p
            kernel32.GetStdHandle.argtypes = (ctypes.c_int,)
            kernel32.GetConsoleMode.argtypes = (
                ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong))
            kernel32.SetConsoleMode.argtypes = (ctypes.c_void_p,
                                                ctypes.c_ulong)

            handle = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                _windows_ansi = bool(kernel32.SetConsoleMode(
                    handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING))
            else:
                # a pipe or a file behind standard output, with no
                # console mode to read
                _windows_ansi = False
        except (AttributeError, ImportError, OSError, ValueError):
            # no ctypes, no kernel32, or a call that would not go through
            _windows_ansi = False

    return _windows_ansi


def ansi_enabled(stream=None):
    """Report whether escape sequences written to a stream are honoured.

    Args:
        stream: The stream the escapes would be written to, defaulting
            to standard output

    Returns:
        True when the stream is a terminal that reads an escape
        sequence as an instruction, False when the escape would be
        printed, written into a file or sent down a pipe
    """

    if stream is None:
        stream = sys.stdout

    # a terminal that calls itself dumb means it
    if os.environ.get('TERM') == 'dumb':
        return False

    if not is_a_terminal(stream):
        return False

    if sys.platform == 'win32':
        return enable_windows_ansi()

    return True


def can_encode(text, stream=None):
    """Report whether a stream's encoding can carry the given text.

    This is half of the question a caller with a glyph to print is
    really asking: an encoding that carries a character is not a
    destination that draws it. :func:`can_display` asks the whole of it
    and calls this for the encoding half.

    Args:
        text: The text that is about to be written
        stream: The stream it would be written to, defaulting to
            standard output

    Returns:
        True when the text can be written as it stands, False when the
        encoding would raise rather than carry it. A stream that names
        no encoding, such as one collecting text in memory, takes
        anything
    """

    if stream is None:
        stream = sys.stdout

    encoding = getattr(stream, 'encoding', None)
    if not encoding:
        return True

    try:
        text.encode(encoding)
    except (LookupError, UnicodeEncodeError):
        return False

    return True


def can_display(text, stream=None):
    """Report whether a stream can draw the given text, not merely carry it.

    Encoding is only half of it. A Windows console screen buffer cell
    holds one UCS-2 code unit, so a character above the basic
    multilingual plane is stored as U+FFFD and drawn as a replacement
    character however well the console's code page encodes it: on a
    console reporting ``utf-8``, which encodes anything, the party
    poppers of the win banner arrive as two question marks. Windows
    Terminal draws them, so the limit belongs to the console host rather
    than to the platform.

    Which console host is reported rather than measured, and Windows has
    more than the two this asks about. A terminal that sets no
    ``WT_SESSION`` and leaves standard output a console is read as the
    classic host, so ConEmu and a conpty-backed editor terminal are
    handed the plain wording where they could have drawn the glyphs.
    That is the safe direction of the two - the plain wording arrives
    everywhere, where a wrong guess the other way puts replacement
    characters on the screen - and it is where the guessing stops:
    ``GetConsoleMode`` reports nothing about what a cell can hold, and
    writing a character to read the cell back would put a glyph on
    screen ahead of the banner the player is waiting for.

    Args:
        text: The text that is about to be written
        stream: The stream it would be written to, defaulting to
            standard output

    Returns:
        True when the text arrives as it was written, False when the
        encoding would raise rather than carry it or the destination
        would draw something else in its place, so a caller with a plain
        alternative to hand knows to reach for it. A Windows console
        that did not announce itself as Windows Terminal is answered
        False for a character above the plane, whichever terminal it
        turns out to be
    """

    if stream is None:
        stream = sys.stdout

    if not can_encode(text, stream):
        return False

    # a host that announced itself as Windows Terminal is taken at its
    # word, on the documented behaviour recorded with the variable above
    if sys.platform != 'win32' or os.environ.get(WINDOWS_TERMINAL_VARIABLE):
        return True

    # a redirected stream is a file or a pipe rather than a screen
    # buffer, and takes whatever the encoding carried
    if not is_a_terminal(stream):
        return True

    # every Windows console left is read as the classic host, the
    # emulators among them included: the plain wording is what a Windows
    # console gets unless Windows Terminal announced itself
    return all(ord(character) <= LAST_BMP_CODE_POINT for character in text)


def named_style(name):
    """Look up the characters a maze is drawn with by name.

    Args:
        name: One of the keys of :data:`STYLES`

    Returns:
        MazeStyle: The style, whatever the destination can draw.
        :func:`drawable_style` is what asks that second question

    Raises:
        ValueError: If no style goes by that name
    """

    try:
        return STYLES[name]
    except KeyError:
        raise ValueError(
            "no maze style called '%s', there is %s"
            % (name, ", ".join(sorted(STYLES))))


def drawable_style(name=DEFAULT_STYLE, stream=None):
    """Settle on a style the destination can actually draw.

    A style outside ASCII is a request rather than a setting: a stream
    whose encoding is a legacy code page cannot carry the light cross,
    and a destination whose cells hold a single code unit could carry a
    character and draw something else in its place. So the named style
    is checked against the stream before it is handed over, the way the
    win banner is checked before it is printed.

    Neither half of that is the console's code page, which this never
    reads. CPython writes to a Windows console through ``WriteConsoleW``,
    so ``sys.stdout.encoding`` is ``utf-8`` there on every code page and
    :func:`can_encode` is never asked about ``cp1252``: read back off
    a real console at ``chcp 1252``, both walls draw. What does reach
    the encoding half is a stream naming a code page of its own -
    output redirected under such a locale, or the legacy Windows stdio
    writer ``PYTHONLEGACYWINDOWSSTDIO`` puts back in front of the
    console - and what reaches the cell half is a character above the
    basic multilingual plane, which no style shipped here holds.

    The whole style falls back or none of it does. A picture half drawn
    in one style and half in another is a worse answer than either
    style on its own, and the character that failed is the wall, which
    is most of what is on the screen.

    Args:
        name: One of the keys of :data:`STYLES`
        stream: The stream the maze will be drawn to, defaulting to
            standard output

    Returns:
        MazeStyle: The named style where the destination draws every
        character of it, and :data:`ASCII_STYLE` where it does not. A
        run that asked for nothing gets the default either way, so the
        fallback costs it no check it would have failed

    Raises:
        ValueError: If no style goes by that name, as
        :func:`named_style` raises for one
    """

    style = named_style(name)

    # every field is one character, so the style joins up into the text
    # can_display is asked about: one question for every field of it,
    # which states no count for a thirteenth field to leave behind
    if can_display(''.join(style), stream):
        return style

    return ASCII_STYLE


def style_name(style):
    """Name the style a maze was drawn with, where it has a name.

    Args:
        style: The :class:`MazeStyle` a picture was drawn in

    Returns:
        str: The key of :data:`STYLES` it answers to, or None for a
        style built by a caller rather than shipped here. The
        characters are the whole of what a style is, so a name is
        shorthand for one py_maze ships and never the answer itself
    """

    for name, shipped in STYLES.items():
        if shipped == style:
            return name

    return None


def clear_screen(stream=None):
    """Clear the terminal screen.

    The screen is wiped with an escape sequence wherever one is
    honoured, so an animated run writes to the terminal it already has
    rather than spawning a shell for every frame.

    Args:
        stream: Where the escape is written, defaulting to standard
            output. Ignored on a terminal that does not honour it,
            which is cleared by the shell as before
    """

    if stream is None:
        stream = sys.stdout

    if ansi_enabled(stream):
        stream.write(ANSI_CLEAR)
        stream.flush()
        return

    os.system('cls' if sys.platform == 'win32' else 'clear')


def line_fills_row(line, size):
    """Report whether a line ends flush with the terminal's last column.

    That is the one place :data:`ANSI_CLEAR_LINE` must not be written.
    A console that has just had its last column written leaves the
    cursor *on* that column with the wrap pending rather than past it,
    and ``\\x1b[K`` erases from where the cursor stands - so the escape
    that is there to clear the tail of a longer line erases the
    character just written instead. A line that fills its row has no
    tail beside it to clear, so there is nothing lost by leaving the
    escape off and one character gained.

    A wrapped line is measured by its final row, which is the only row
    the escape ever follows: the rows above it are full by construction
    and the whole string is written before the escape.

    Args:
        line: The line as it is written
        size: The terminal the line is drawn on, or None when output is
            piped or redirected and there is no last column to end
            flush with

    Returns:
        bool: True when the line ends on the terminal's last column.
        False for an empty line, which occupies its row without
        writing to any column of it, and False where there is no
        terminal to measure against
    """

    if size is None or size.columns < 1 or not line:
        return False

    return len(line) % size.columns == 0


def frame_text(lines, home=None, stream=None, size=None):
    """Join the lines of a screen into the one string that draws it.

    Args:
        lines: The lines of the frame, in the order they are drawn
        home: True to put the cursor back at the top left and draw over
            the frame already on screen, False to write the lines where
            the cursor stands. Defaults to whether the stream honours
            escape sequences
        stream: The stream the frame is headed for, used to work out
            the default for home
        size: The terminal the frame is drawn on, for the row the
            cursor is parked on: a frame carrying a wrapped line stands
            taller than it has lines, so the row below it is below its
            height rather than below its line count. None parks on the
            line count, which is the row below a frame nothing wrapped

    Returns:
        str: The whole frame, ready to be written in a single call so
        the screen never stands part-drawn. A homed frame ends by
        parking the cursor on the row below itself, the way
        :func:`frame_diff` parks it, rather than by ending its last
        line with a newline
    """

    if home is None:
        home = ansi_enabled(stream)

    if not home:
        return ''.join(line + '\n' for line in lines)

    if not lines:
        return ANSI_HOME

    # each line wipes whatever it lands on rather than the screen being
    # wiped first, so there is no moment where the screen is empty -
    # except a line that fills its row to the last column, which has no
    # tail beside it to wipe and whose own last character the wipe
    # would take, per line_fills_row. The last line ends without a
    # newline: one written on the bottom row of the screen scrolls
    # everything up a row, and every line of the frame is then sitting
    # a row above where a redraw addressing rows would look for it
    body = '\n'.join(
        line + ('' if line_fills_row(line, size) else ANSI_CLEAR_LINE)
        for line in lines)

    return ANSI_HOME + body + ANSI_ROW % (frame_height(lines, size) + 1)


def frame_diff(previous, current, whole=False, size=None):
    """Build the writes that turn the frame on screen into the next one.

    Only the lines that differ are written, each addressed by the row it
    belongs on, so a step that moves the player one cell rewrites the
    maze rows it touched rather than every line of the screen. The lines
    that did not change are left alone, which is what a player reads as
    a still controls line instead of a screen that blinks whole.

    A line is addressed by the screen row it belongs on rather than by
    its place in the list, and the two are the same count only while
    every line fits on one row. A console carries a line longer than it
    is wide onto the row below, so from the first wrapped line onward
    the list and the screen have drifted apart and a line addressed by
    its index lands on the row a wrap is sitting on. The status line
    reaches 47 characters for a quest played with ``--collectibles 9``
    and wraps every console under 48 columns, where the blank spacer
    that follows it was addressed to its second row and the spacer's
    clear-line escape took the tail of the tally off the screen.

    The rows of a line that was skipped count toward where the next
    written line goes, exactly as a written one's do: a line left alone
    is still occupying the rows it was drawn on.

    Args:
        previous: Lines of the frame already on screen
        current: Lines of the frame that should be on it
        whole: True to write every line of the frame rather than the
            ones that changed. What is on screen is only known while
            nothing has moved it, and a caller that has reason to doubt
            that draws the whole frame instead: every row is addressed
            and written, so the picture is put back wherever it drifted
            to rather than being repaired a changed line at a time
        size: The terminal the frame is drawn on, for the rows its
            lines are carried onto and the row the cursor is parked on.
            A frame carrying a wrapped line stands taller than it has
            lines, so the row below it is below its height rather than
            below its line count - and the end of a game is printed
            from where this leaves the cursor. None addresses a line by
            its place in the list and parks on the line count, which is
            what a frame nothing wrapped occupies

    Returns:
        str: The escapes and the text that turn the one frame into the
        other, leaving the cursor on the line below the frame where
        writing the whole of it would have left it. Empty when the two
        frames are the same and the whole of it was not asked for, since
        drawing nothing is what keeps a still screen still
    """

    writes = []
    row = 1

    for index, line in enumerate(current):
        if whole or index >= len(previous) or previous[index] != line:
            # the wipe is left off a line that fills its row, which has
            # no tail beside it to clear and would lose its own last
            # character to the escape, per line_fills_row
            writes.append(ANSI_ROW % row + line
                          + ('' if line_fills_row(line, size)
                             else ANSI_CLEAR_LINE))

        # the row the line after this one belongs on, which is below
        # every row this one occupies whether or not it was written:
        # the rows a wrapped line is carried onto are held by the
        # console rather than by this call
        row += frame_height([line], size)

    # a frame shorter than the one it replaces would leave the tail of
    # the older one on screen, so the rows the lines it dropped were
    # occupying are wiped. Those rows run from below the lines `current`
    # kept to the bottom of the older frame, and both ends are measured
    # as `previous` was drawn: a dropped line is sitting on the row the
    # frame it belonged to put it on rather than on one counted off the
    # frame replacing it.
    #
    # A row the new frame has taken for itself is never wiped. A line
    # `current` keeps can stand taller than the one it replaces, which
    # carries the dropped lines' old rows up under the new frame, and a
    # wipe reaching back that far would erase what was just written -
    # so the wipe starts no higher than the row the addressing above
    # counted to. The one caller that can hand over frames of different
    # lengths - MazeGame.render - cuts `previous` to the length of
    # `current` before it gets here, so nothing is dropped there and
    # the rows a shrunken console took are wiped at the call site, in
    # rows
    kept = frame_height(previous[:len(current)], size)
    wiped = wipe_rows(max(row - 1, kept), frame_height(previous, size), size)

    if not writes and not wiped:
        return ''

    return ''.join(writes) + wiped + ANSI_ROW % row


def frame_wraps(lines, size):
    """Report whether a frame runs past the terminal's last column.

    A line longer than the screen is wide is carried onto the row below
    it, and one carried over on the bottom row takes the whole screen up
    with it exactly as a newline there would. That is a scroll no line
    of the frame asked for, so a frame it happens to is one whose rows
    can no longer be addressed on the understanding that its first line
    sits on the first row of the screen.

    Args:
        lines: The lines of the frame
        size: The terminal the frame is drawn on, or None when output is
            piped or redirected and there is no terminal to measure

    Returns:
        True when a line is wider than the terminal, False when every
        line fits on a row of its own or there is no terminal to measure
        the frame against
    """

    if size is None:
        return False

    return any(len(line) > size.columns for line in lines)


def frame_height(lines, size):
    """Report the rows of the screen a frame actually occupies.

    A frame is a list of lines and a screen is a grid of rows, and the
    two are the same count only while every line fits on one row. A
    console carries a line longer than it is wide onto the row below, so
    a frame of eighteen lines whose last line runs to 88 characters
    occupies nineteen rows of an 80 column console. Fitting such a frame
    by its line count hands it a screen it is one row too tall for, and
    the write of its last line scrolls the buffer.

    Args:
        lines: The lines of the frame
        size: The terminal the frame is drawn on, or None when output is
            piped or redirected and there is no terminal to wrap against

    Returns:
        int: Rows the frame occupies, counting a line that wraps as the
        several rows it is carried onto. The line count itself where
        there is no terminal to measure against, since nothing wraps
        what is piped to a file
    """

    if size is None or size.columns < 1:
        return len(lines)

    # an empty line still occupies the row it is on, and ceiling
    # division of a length by a width is the rows it is carried onto
    return sum(max(1, -(-len(line) // size.columns)) for line in lines)


def cut_marker(marker, rows, where):
    """Qualify an edge marker the window drawn does not reach.

    Args:
        marker: The marker line as the frame built it, ``start`` for
            the head of the frame and ``end`` for the first line of
            its foot
        rows: Maze rows between the window's edge and the maze's own
        where: Which side of the window those rows lie on,
            :data:`CUT_ABOVE` or :data:`CUT_BELOW`

    Returns:
        str: The marker with the distance to the edge it names after
        it, in the singular for one row
    """

    return CUT_FORMAT % (marker, rows, '' if rows == 1 else 's', where)


def wrap_on_spaces(text, size):
    """Move the breaks a console makes in a line onto its spaces.

    A console wraps on the column rather than on the word, so a line
    longer than the screen is wide is carried onto the row below
    wherever its last column happens to fall. The guide's answer is the
    line that reaches: at 104 characters on a 100 column console it
    read back as ``...the part of the maze you can already r`` with
    ``each`` on the row under it.

    The line stays one line. A frame's foot is a fixed number of lines
    and :func:`fit_frame` reads the maze window off it, so a second
    line here would be a maze row read as part of the foot. What can be
    moved is where the break lands: padding each row out to its last
    column with spaces leaves the next word to start the row below,
    which is what the console would have done had it been counting
    words.

    A break can fall inside a run of spaces rather than on a single
    one, and the rest of the run would then lead the row below. Those
    spaces go with the break, so the row below starts on its word
    whether its separator was one space wide or three.

    Which space it falls on is a choice where the row holds more than
    one of them. A tally separates its fields with a run of three
    spaces and a field's name from its value with a single space, so
    the last space that still fills the row is as likely to be inside
    a field as between two of them, and a cut inside one leaves its
    name on one row and its value opening the next. The run is
    preferred wherever there is one, which is what keeps a field
    whole - but a run early in the row leaves that row short of the
    width, and a short row is how a padded line buys a row the
    console's own break never needed. Where the run costs a row the
    single space is kept, and the field parted from its value is what
    that row is worth.

    Args:
        text: The line as the frame built it
        size: The terminal it is drawn on, or None when output is piped
            or redirected and there is nothing wrapping it

    Returns:
        str: The line, padded at the breaks a console would otherwise
        make inside a word or between a field's name and its value.
        The line itself where it fits on one row, where there is no
        terminal to wrap it against, or where the padding would cost a
        row - a line whose words leave more rows than the console's own
        break needs is a maze row given up to tidy a break, which is
        the worse trade
    """

    if size is None or size.columns < 1 or len(text) <= size.columns:
        return text

    width = size.columns

    def padded(on_runs):
        # the line with each of its breaks padded out to the width,
        # cutting on the last run of two or more spaces where on_runs
        # asks for one and the row holds one, and on the last single
        # space otherwise
        rows = []
        rest = text

        while len(rest) > width:
            # a run of spaces is what separates two fields, so cutting
            # on one is what keeps a field whole. Any column of the run
            # is the same cut: what comes before it is padded out to
            # the width either way, and the rest of the run is taken
            # off the row below
            cut = rest.rfind('  ', 0, width + 2) if on_runs else -1

            if cut <= 0:
                # the last space that still leaves the row above it
                # full. A space on the column after the row's last is
                # the break the console was going to make anyway, so it
                # counts as one here
                cut = rest.rfind(' ', 0, width + 1)

            if cut <= 0:
                # a word longer than the row has no space to break on,
                # so the console's own break inside it is the only one
                # there is: the row is filled and what is left carries
                # on below
                rows.append(rest[:width])
                rest = rest[width:]
                continue

            # a break that falls on a run of spaces leaves the rest of
            # that run leading the row below. The controls line
            # separates its words with one space and never showed this;
            # the tally separates its fields with three, so a cut on
            # the second of them opened the row under it on a space and
            # the field there no longer lined up with the one above.
            # Taking the run's remaining spaces off with the break can
            # only shorten the padded line, so it never costs the line
            # a row and the reserve fit_to_terminal counts is the same
            # either way
            rows.append(rest[:cut].ljust(width))
            rest = rest[cut + 1:].lstrip(' ')

        return ''.join(rows) + rest

    on_fields = padded(True)
    on_spaces = padded(False)

    # the field separator is the better cut of the two, and the tally
    # is the only line that has one - the controls line separates its
    # words with single spaces, so both passes come back with the same
    # line there and nothing about it moves. What the preference is not
    # worth is a row: where cutting on the separator leaves a row short
    # enough of the width to need another one, the single space inside
    # a field is kept and its value still opens the row below
    chosen = on_fields

    if frame_height([on_fields], size) > frame_height([on_spaces], size):
        chosen = on_spaces

    if frame_height([chosen], size) > frame_height([text], size):
        return text

    return chosen


def solution_overlay(path, style=None):
    """Build the overlay that draws a solution path over a maze.

    Args:
        path: Cells of the solution, or None when there is no solution
        style: The :class:`MazeStyle` the route is drawn in, defaulting
            to :data:`ASCII_STYLE`. It is the style the maze under it is
            drawn in: the two are read together, so they come from one
            object

    Returns:
        list: Overlays for maze_lines, empty when there is nothing to draw
    """

    if style is None:
        style = ASCII_STYLE

    return [(style.solution, set(path))] if path else []


def collectible_overlay(collectibles, style=None):
    """Build the overlay that draws collectibles over a maze.

    Args:
        collectibles: Cells holding a collectible, empty for a bare maze
        style: The :class:`MazeStyle` the pickups are drawn in, as for
            solution_overlay. A save file is written in the default
            style whatever a run is drawing in, the format fixing the
            characters a picture is read back from

    Returns:
        list: Overlays for maze_lines, empty when there is nothing to draw
    """

    if style is None:
        style = ASCII_STYLE

    return [(style.collectible, set(collectibles))] if collectibles else []


def quest_overlay(doors=(), boxes=(), guide=None, style=None):
    """Build the overlays that draw a quest over a maze.

    The three are returned from the most important to the least, as
    :func:`maze_lines` reads a sequence of overlays: a door and a box
    never share a cell, and the guide gives way to either rather than
    hiding one.

    Args:
        doors: Cells holding a door that is still shut. An opened door
            is drawn as the corridor it has become, so only the closed
            ones are handed over
        boxes: Cells holding a box that has not been opened
        guide: The cell the hint-giving character waits on, or None for
            a maze with nobody in it
        style: The :class:`MazeStyle` the three are drawn in, as for
            solution_overlay, defaulting to :data:`ASCII_STYLE`. A shut
            door is read against the wall it is set against, so the
            style the maze under it is drawn in is the style these are
            taken from

    Returns:
        list: Overlays for maze_lines, empty when there is nothing of a
        quest to draw
    """

    if style is None:
        style = ASCII_STYLE

    drawn = [(style.door, set(doors)), (style.box, set(boxes)),
             (style.guide, {tuple(guide)} if guide is not None else set())]

    return [pair for pair in drawn if pair[1]]


def format_duration(seconds):
    """Write a length of time the way a stopwatch would.

    Args:
        seconds: Seconds elapsed, whole or fractional

    Returns:
        str: The time as m:ss, or h:mm:ss once it passes an hour
    """

    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return "%d:%02d:%02d" % (hours, minutes, seconds)
    return "%d:%02d" % (minutes, seconds)


def status_line(elapsed, moves, collected=0, total=0, carried=0, items=0):
    """Build the running tally shown under the maze while it is played.

    Args:
        elapsed: Seconds since the game started
        moves: Steps the player has taken
        collected: Collectibles picked up so far
        total: Collectibles the maze started with
        carried: Quest items in the inventory so far
        items: Quest items the maze holds, one to a stage

    Returns:
        str: The tally, naming collectibles only when the maze holds any
        and the inventory only when there is a quest to fill it
    """

    line = "time %s   moves %d" % (format_duration(elapsed), moves)
    if total:
        line += "   collected %d/%d" % (collected, total)
    if items:
        line += "   items %d/%d" % (carried, items)

    return line


def summary_lines(elapsed, moves, collected=0, total=0, outcome=None,
                  carried=0, items=0):
    """Build the end-of-game summary, one line per tally.

    Args:
        elapsed: Seconds the game lasted
        moves: Steps the player took
        collected: Collectibles picked up
        total: Collectibles the maze started with
        outcome: How the game ended, for a mode that can end more than
            one way. Chase mode gives it, the exit and the chaser being
            two ways out of the same maze; the plain game leaves it out,
            having only the one
        carried: Quest items the player ended up carrying
        items: Quest items the maze held, one to a stage

    Returns:
        list: One string per line, naming collectibles only when the
        maze held any, the inventory only when there was a quest, and
        the outcome only when there was a choice of them
    """

    lines = ["Time:  %s" % format_duration(elapsed),
             "Moves: %d" % moves]
    if total:
        lines.append("Collected: %d of %d" % (collected, total))
    if items:
        lines.append("Items: %d of %d" % (carried, items))
    if outcome:
        lines.append("Outcome: %s" % outcome)

    return lines


def stats_lines(stats):
    """Build the measurements shown under a maze, as --stats prints them.

    Each line is a run of tallies written the way :func:`status_line`
    writes its own - the label, the number, and three spaces to the next
    pair - rather than as a table, so what a player reads under a maze
    reads like what they read under one being played. Two lines rather
    than one keeps either from running past a terminal's last column: the
    first says what the maze is made of and the second how far through it
    goes and how hard that is.

    ``solution_share`` is the one measurement printed in a form of its
    own. It is held as the exact share a script can compare, and read
    by a player as a whole percent, so the line says ``48%`` for a share
    of ``0.4794520547945205``.

    ``dead_ends_opened`` is the one tally a line prints only sometimes.
    Only a braided run has a before to compare against, so the tally
    sits beside the dead ends it is about on a run that braided and is
    left off a run that did not, rather than printing a nought that
    would read as a braid that opened nothing.

    Args:
        stats: The measurements, as :func:`py_maze.analysis.maze_stats`
            returns them

    Returns:
        list: One string per line. A maze with no way through has no
        solution to measure, and every tally read off the route says so
        in that word rather than in a number that would read as a route
        of no steps
    """

    solution = stats['solution']
    share = stats['solution_share']
    opened = stats['dead_ends_opened']
    score = stats['difficulty']

    made_of = ["cells %d" % stats['cells'], "open %d" % stats['open'],
               "dead ends %d" % stats['dead_ends']]
    if opened is not None:
        made_of.append("opened %d" % opened)
    made_of.append("junctions %d" % stats['junctions'])

    return ['   '.join(made_of),
            "longest corridor %d   solution %s   solution share %s"
            "   difficulty %s"
            % (stats['longest_corridor'],
               'none' if solution is None else solution,
               'none' if share is None else '%d%%' % round(share * 100),
               'none' if score is None else score)]


def animate_search(grid, start=None, end=None, delay=FRAME_DELAY,
                   stream=None, clear=None, pause=None, style=None):
    """Play the solver's search through the terminal, frame by frame.

    Args:
        grid: 2D list of booleans (True = wall, False = path)
        start: Cell to search from, defaulting to the entrance
        end: Cell to search for, defaulting to the exit
        delay: Seconds each frame stays on screen
        stream: Where frames are written, defaulting to standard output
        clear: Callable that wipes the screen between frames
        pause: Callable that waits between frames
        style: The :class:`MazeStyle` the frames are drawn with,
            defaulting to :data:`ASCII_STYLE`. The legend under each
            frame names the three markers out of the same style, so it
            names what is on the screen above it

    Returns:
        list: The solution path, or None when the exit cannot be reached
    """

    if stream is None:
        stream = sys.stdout
    if style is None:
        style = ASCII_STYLE
    if clear is None:
        # the escape that wipes the screen goes to the stream being
        # animated rather than to whatever standard output happens to be
        def clear():
            clear_screen(stream)
    if pause is None:
        pause = time.sleep

    legend = ("frontier %s   explored %s   solution %s"
              % (style.frontier, style.visited, style.solution))

    path = None
    for visited, frontier, path in search_frames(grid, start, end):
        clear()
        print("Solving...", file=stream)
        # the frontier is drawn first so the wave stays visible on top of
        # the cells behind it, and the finished path on top of both
        print_maze(grid, [(style.frontier, frontier)] +
                   solution_overlay(path, style) +
                   [(style.visited, visited)], stream=stream, style=style)
        print(legend, file=stream)
        pause(delay)

    return path


def fit_dimension(cells, available, option, unit):
    """Cap one maze dimension to the space the terminal has for it.

    Args:
        cells: Requested size in cells
        available: Characters the terminal has along this axis, with
            the lines printed around the maze already taken out
        option: Name of the option being capped, for the warning text
        unit: What available counts, for the warning text

    Returns:
        tuple: (cells to generate, warning text or None). The warning is
        None whenever the requested size already fits
    """

    # a maze of N cells draws as N*2+1 characters, so the reverse is how
    # many cells the available characters can hold
    fits = (available - 1) // 2

    if cells <= fits:
        return cells, None

    needed = cells * 2 + 1

    if fits < MIN_DIMENSION:
        # the terminal cannot hold even the smallest maze, so there is
        # nothing to cap to: generate what was asked for and say so
        return cells, (
            "warning: --%s %d needs %d %s but only %d are available; the "
            "maze will not fit on screen"
            % (option, cells, needed, unit, max(available, 0)))

    return fits, (
        "warning: --%s %d needs %d %s but only %d are available; using %d"
        % (option, cells, needed, unit, available, fits))


def terminal_size():
    """Measure the terminal the maze will be drawn in.

    Returns:
        os.terminal_size: The size of the terminal on standard output,
        or None when output is piped or redirected and there is no
        terminal to fit the maze to
    """

    if not is_a_terminal(sys.stdout):
        return None

    # COLUMNS and LINES override the measured size when they are set
    return shutil.get_terminal_size()


def fit_to_terminal(width, height, size=None, stream=None, controls=None,
                    status=None):
    """Shrink a maze so its render fits the current terminal.

    This is the call that decides how tall a maze to carve, so the rows
    it reserves for the frame are the difference between a maze a
    console can show whole and one :func:`fit_frame` has to cut a
    window out of on every frame. The lines of the frame are a fixed
    count and the rows they occupy are not: the foot of the play screen
    is the part of it the console's width is measured against nowhere,
    so its lines are the ones long enough to be carried onto a second
    row, and a maze carved without counting those rows is a maze too
    tall for the console it was carved for, with no resize anywhere in
    it.

    Both lines of the foot that can wrap are taken here. The maze rows
    cannot: :func:`fit_dimension` caps them to the terminal's columns,
    which is why an 80 column console draws maze rows 79 characters
    wide against a 60 character controls line. The two lines the foot
    has left are the end marker and a blank spacer, and neither is
    wide enough to reach the edge of a console with room for a maze in
    it.

    Args:
        width: Requested width in cells
        height: Requested height in cells
        size: Terminal size to measure against, or None to measure the
            terminal on standard output
        stream: Where warnings are written, defaulting to sys.stderr
        controls: The controls line the play screen will carry under
            the maze, for a caller that knows which mode is about to be
            played - :func:`py_maze.mode_controls` is what answers
            that. None counts no row for it
        status: The running tally the play screen will carry under the
            maze, as the first frame will draw it -
            :func:`py_maze.mode_status` is what builds one from the
            mode and the options. None counts no row for it

    Returns:
        tuple: (width, height) in cells, capped to what fits on screen.
        The requested size is returned unchanged when output is not
        going to a terminal. Handing over neither line reserves
        :data:`RENDER_ROW_OVERHEAD`, the rows a frame occupies while
        none of its lines wrap
    """

    if size is None:
        size = terminal_size()
        if size is None:
            return width, height
    if stream is None:
        stream = sys.stderr

    width, width_warning = fit_dimension(
        width, size.columns, "width", "columns")

    # the maze shares its rows with the markers, the status line and
    # the controls line, and either of the two that is too long for the
    # console takes a second row of them. The status line was ruled out
    # here once, on a figure for the quest tally alone: status_line puts
    # a collectible tally beside it, so --mode quest --collectibles 9
    # draws 47 characters and wraps every console under 48 columns, and
    # 20 to 39 columns carved a maze a row too tall for itself
    reserve = RENDER_ROW_OVERHEAD
    for line in (status, controls):
        if line is not None:
            reserve += frame_height([line], size) - 1

    height, height_warning = fit_dimension(
        height, size.lines - reserve, "height", "rows")

    for warning in (width_warning, height_warning):
        if warning:
            print(warning, file=stream)

    return width, height


def wipe_rows(first, last, size=None):
    """Build the writes that clear a run of rows of the screen.

    A frame drawn shorter than the one already on screen leaves the rows
    it gave up holding lines of the old one, and what is printed under a
    frame writes over a row rather than clearing it, so a blank line of
    an ending would read as whatever the maze had there.

    Rows a shrunken console took are a different matter and are not
    cleared: there is no row below the last one, so an address past it
    lands on the last row and a wipe there would take the controls line
    off it.

    Args:
        first: First row to clear, counted from 0 as a frame's rows
            are - which is what :func:`frame_height` measures, and is
            a row more than the frame's line count for every line it
            wrapped
        last: The row after the last one cleared
        size: The terminal the rows are on, or None when output is piped
            and there is no bottom of the screen to stop at

    Returns:
        str: The escapes that address and clear each row, or an empty
        string when there is no row between the two to clear
    """

    if size is not None:
        last = min(last, size.lines)

    return ''.join(ANSI_ROW % (row + 1) + ANSI_CLEAR_LINE
                   for row in range(first, last))


def fit_frame(lines, size, focus=None, reserve=0):
    """Cut a play screen down to the rows the terminal actually has.

    :func:`fit_to_terminal` asks this question of the maze before it is
    carved, and a console the player shrinks afterwards is a terminal
    that never gets asked again. There is no row below the last one to
    carry the overflow onto: every address past the bottom of the screen
    lands on the bottom of the screen, so a frame taller than the
    console writes its exit marker, its tally, its spacer and its
    controls line over one another on the last row and the player reads
    whichever of them went out last. The foot of the screen is gone, and
    a player standing on one of the maze rows that went with it is not
    drawn at all.

    Cutting the maze is what a console can afford to lose. The maze rows
    drawn are a window onto the maze rather than the whole of it, and
    the window follows the row given as the focus, so the row being
    played on is on screen however little of the maze is.

    A window says that it is one. The head and the foot are kept whole,
    so an uncut frame prints ``start`` directly above the maze's first
    row and ``end`` directly below its last, and a cut one would print
    the same two words against whichever interior rows the window
    happened to stop at - with the exit, which is the gap in the bottom
    wall, nowhere on screen and nothing saying so. An edge the window
    does not reach is named with the rows between the two instead, by
    :func:`cut_marker`. A frame that fits is returned untouched, so
    every console with rows to spare reads exactly as it always did.

    The frame is measured in screen rows rather than in lines, by
    :func:`frame_height`. A line longer than the console is wide is
    carried onto the row below it, so a frame of eighteen lines whose
    controls line runs to 88 characters stands nineteen rows tall on an
    80 column console and has to give up a maze row for the one it
    wrapped onto. Counting lines instead hands such a frame a screen it
    is a row too tall for, and the write of its last line scrolls the
    buffer and takes the start marker off the top.

    Args:
        lines: The lines of the frame, as :meth:`MazeGame.frame` builds
            them: the start marker, then the maze, then the foot
        size: The terminal the frame is drawn on, or None when output is
            piped or redirected and there is no terminal to fit it to
        focus: Row of the maze the window is centred on, counted from
            the first row of the maze itself. None to show the top of it
        reserve: Rows to keep clear below the frame, for a caller with
            something to print under it. The end of a game is printed
            there, and a screen the frame fills leaves it none: what is
            printed takes the screen up a row as it goes out, and the
            frame's first line goes off the top with it. Cutting the
            frame by the rows the ending needs is what keeps both on
            the screen together

    Returns:
        list: The lines that fit, never more than the screen has rows,
        with either edge marker naming the rows of maze off screen past
        it. The frame itself whenever it already fits; the foot alone on
        a terminal with no room for even one row of maze, the tally and
        the controls line being what is left worth reading there, and
        the blank spacer between them the first thing given up when even
        the foot does not fit
    """

    if size is None:
        return lines

    rows = max(size.lines - reserve, 0)
    if frame_height(lines, size) <= rows:
        return lines

    foot = lines[len(lines) - FRAME_FOOT_ROWS:]
    head = lines[:FRAME_HEAD_ROWS]
    maze = lines[FRAME_HEAD_ROWS:len(lines) - FRAME_FOOT_ROWS]

    # an edge the window does not reach is said so on the marker that
    # names it, and a qualified marker is the wider line of the two: on
    # a console narrow enough it is carried onto a row the bare word did
    # not need. So the rows left for the maze are counted from the
    # widest either marker can become - the whole maze but one row lying
    # off screen - rather than from what is written once the window
    # turns out to reach an edge after all. Counting the bare words
    # would hand the maze a row the markers then take back, and the
    # frame would stand a row taller than the screen it was fitted to
    reach = max(len(maze) - 1, 1)
    widest_head = [cut_marker(head[0], reach, CUT_ABOVE)] + head[1:]
    widest_foot = [cut_marker(foot[0], reach, CUT_BELOW)] + foot[1:]

    # the head and the foot are kept whole, so the rows left for the
    # maze are the ones they do not occupy - measured as rows rather
    # than as lines, since a controls line that wraps is paid for out of
    # the maze window the way the reserve already is
    room = (rows - frame_height(widest_head, size)
            - frame_height(widest_foot, size))

    # every row of a maze is as wide as every other, so a maze row that
    # wraps costs the same rows as the rest of them and the window is
    # however many of them the rows left will carry
    if room >= 1 and maze:
        room //= frame_height(maze[:1], size)

    if room < 1:
        # nothing of the maze can be drawn, and the start marker names
        # the top of a maze that is not there, so the foot is the whole
        # of it. The blank spacer is the first thing given up once even
        # that does not fit, and what is left is taken from the bottom up
        kept = (foot if rows >= frame_height(foot, size)
                else [line for line in foot if line])

        while kept and frame_height(kept, size) > rows:
            kept = kept[1:]

        return kept

    # the window is centred on the focus and then pushed back inside the
    # maze, so a player near either end of it reads a full window rather
    # than one hanging half off the maze
    top = 0 if focus is None else focus - room // 2
    top = max(0, min(top, len(maze) - room))

    # the markers name the two ends of the maze, so an end the window
    # stops short of is named with the rows between the two. An edge the
    # window does reach is the edge the marker always meant and is left
    # as the frame wrote it, which is every console with rows to spare
    below = len(maze) - top - room

    if top > 0:
        head = [cut_marker(head[0], top, CUT_ABOVE)] + head[1:]
    if below > 0:
        foot = [cut_marker(foot[0], below, CUT_BELOW)] + foot[1:]

    return head + maze[top:top + room] + foot
