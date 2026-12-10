#!/usr/bin/env python3
"""py_maze: a command-line maze generator, solver and game.

The package is a handful of small modules over one shared type. A maze is
a **grid**: a list of rows, each row a list of booleans, with ``True`` for a
wall and ``False`` for a cell the player can stand on. ``grid[y][x]``
addresses row ``y``, column ``x``, and a cell is always the pair ``(x, y)``.
Every module reads and writes that same grid, so nothing is converted
between generating a maze, solving it, drawing it and saving it.

    >>> import py_maze
    >>> grid = py_maze.MazeGenerator(width=6, height=6, seed=2024).generate()
    >>> path = py_maze.solve_maze(grid)
    >>> print('\\n'.join(py_maze.maze_lines(
    ...     grid, py_maze.solution_overlay(path))))

The modules, and what each one owns:

- :mod:`py_maze.grid` - the grid, and the helpers that build and read it
- :mod:`py_maze.algorithms` - the ways a maze can be carved, one to a module
- :mod:`py_maze.generation` - carving a maze and scattering its pickups
- :mod:`py_maze.solving` - breadth-first search over a grid, and how far
  along one a cell is
- :mod:`py_maze.analysis` - measuring a maze that already exists, and
  reading a difficulty out of the measurements
- :mod:`py_maze.rendering` - drawing a maze, and measuring the terminal it
  is drawn on
- :mod:`py_maze.saves` - reading and writing save files
- :mod:`py_maze.keys` - single keypresses, and the only terminal imports
- :mod:`py_maze.game` - playing a maze at the terminal
- :mod:`py_maze.chase` - the antagonist chase mode sets on the player
- :mod:`py_maze.quest` - the doors quest mode shuts, and what opens them
- :mod:`py_maze.modes` - the ways a maze can be played, one to a name
- :mod:`py_maze.cli` - the options, the parser and :func:`main`

Importing the generator or the solver never pulls in terminal machinery:
``msvcrt``, ``tty`` and ``termios`` are imported by :mod:`py_maze.keys`
alone.

Run a source checkout with ``python -m py_maze``, or the installed console
script with ``py_maze``.
"""

from .algorithms import (ALGORITHM_NOTES, ALGORITHMS, DEFAULT_ALGORITHM,
                         carve_backtracker, carve_division, carve_prim, carver)
from .analysis import (DIFFICULTY_PARTS, JUNCTION_CEILING, dead_ends,
                       difficulty_score, junctions, longest_corridor,
                       maze_stats, solution_share)
from .chase import (CHASE_SPEEDS, DEFAULT_CHASE_POINT, DEFAULT_CHASE_SPEED,
                    MAX_CHASE_CATCH_UP, MAX_CHASE_POINT, MAX_CHASE_SPEED,
                    MIN_CHASE_POINT, MIN_CHASE_SPEED, Chaser, chase_setting)
from .cli import (DEFAULT_DIFFICULTY, DIFFICULTIES, EXIT_FILE_ERROR,
                  EXIT_NO_WAY_THROUGH, EXIT_OK, EXIT_SAVE_FILE, EXIT_USAGE,
                  algorithm_summary, asks_to_play, braid_share, build_game,
                  build_maze, build_parser, chase_number, chase_point,
                  chase_speed, collectible_count, content_seed,
                  difficulty_summary, is_quiet, main, maze_char,
                  maze_dimension, mode_summary, notice,
                  quest_stage_count, resolve_dimensions, style_summary)
from .game import (CAUGHT_BANNER, CAUGHT_OUTCOME, CONTROLS_LINE,
                   ESCAPED_OUTCOME, EXIT_PROMPT, GOODBYE_MESSAGE, GUIDE_LINE,
                   GUIDE_SECONDS, HINT_SECONDS, HINT_STEPS,
                   PLAIN_CAUGHT_BANNER, PLAIN_WIN_BANNER,
                   QUEST_CONTROLS_LINE, QUIT_MESSAGE, TICK_SECONDS,
                   WIN_BANNER, MazeGame, caught_banner, win_banner)
from .generation import (MAX_SEED, MazeGenerator, braid_maze, maze_seed,
                         place_collectibles)
from .grid import (MIN_DIMENSION, MIN_GRID_WIDTH, MOVES, find_entrance,
                   find_exit, has_ends, open_cells, open_ends, open_neighbors,
                   walled_grid)
from .keys import (INTERRUPT_KEY, KEY_POLL_INTERVAL, WINDOWS_INTERRUPT_KEY,
                   read_key, read_key_posix, read_key_timed,
                   read_key_timed_posix, read_key_timed_windows,
                   read_key_windows, read_response)
from .modes import (CHASE_MODE, DEFAULT_MODE, MODE_CONTENT, MODE_CONTROLS,
                    MODE_ITEMS, MODE_NOTES, MODE_OPTIONS, MODES, PLAIN_MODE,
                    QUEST_MODE, chase_game, game_mode, mode_content,
                    mode_controls, mode_status, plain_game, quest_content,
                    quest_game)
from .quest import (DEFAULT_QUEST_STAGES, MAX_QUEST_STAGES, MIN_QUEST_STAGES,
                    Quest, door_cells, place_quest, reachable)
from .rendering import (ANSI_CLEAR, ANSI_CLEAR_LINE, ANSI_HOME, ANSI_ROW,
                        ASCII_STYLE, BLOCK_STYLE, BOX_DRAWING_STYLE,
                        BOX_MARKER, CHASER_MARKER, COLLECTIBLE_MARKER,
                        CUT_ABOVE, CUT_BELOW, CUT_FORMAT,
                        DEFAULT_STYLE, DOOR_MARKER, FRAME_DELAY,
                        FRAME_FOOT_ROWS,
                        FRAME_HEAD_ROWS, FRONTIER_MARKER, GUIDE_MARKER,
                        HINT_MARKER,
                        LAST_BMP_CODE_POINT, OPEN_MARKER, PLAYER_MARKER,
                        RENDER_ROW_OVERHEAD, SOLUTION_MARKER, STYLES,
                        STYLE_NOTES, VISITED_MARKER,
                        WALL_MARKER, WINDOWS_TERMINAL_VARIABLE, MazeStyle,
                        animate_search, ansi_enabled, can_display, can_encode,
                        clear_screen, collectible_overlay, cut_marker,
                        drawable_style, fit_dimension,
                        fit_frame, fit_to_terminal, format_duration,
                        frame_diff, frame_height, frame_text,
                        frame_wraps, line_fills_row, maze_lines, named_style,
                        print_maze,
                        quest_overlay, solution_overlay, stats_lines,
                        status_line, style_name, summary_lines,
                        terminal_size, wipe_rows, wrap_on_spaces)
from .saves import (DEFAULT_FORMAT, FORMATS, JSON_FORMAT, JSON_FORMAT_KEY,
                    JSON_QUEST_KEY, SAVE_CHARS, SAVE_FORMAT, SAVE_HEADER,
                    STDIN_NAME, STDIO_PATH, TEXT_FORMAT, SaveFileError,
                    SavedMaze, parse_json_save, parse_save, picture_chars,
                    read_save, save_json, save_lines, style_document,
                    write_save)
from .solving import (UNSEARCHED, maze_progress, search_frames,
                      solution_runs, solve_maze)
from .version import __version__

__all__ = [
    '__version__',
    # grid
    'MIN_DIMENSION',
    'MIN_GRID_WIDTH',
    'MOVES',
    'find_entrance',
    'find_exit',
    'has_ends',
    'open_cells',
    'open_ends',
    'open_neighbors',
    'walled_grid',
    # algorithms
    'ALGORITHMS',
    'ALGORITHM_NOTES',
    'DEFAULT_ALGORITHM',
    'carve_backtracker',
    'carve_division',
    'carve_prim',
    'carver',
    # generation
    'MAX_SEED',
    'MazeGenerator',
    'braid_maze',
    'maze_seed',
    'place_collectibles',
    # solving
    'UNSEARCHED',
    'maze_progress',
    'search_frames',
    'solution_runs',
    'solve_maze',
    # analysis
    'DIFFICULTY_PARTS',
    'JUNCTION_CEILING',
    'dead_ends',
    'difficulty_score',
    'junctions',
    'longest_corridor',
    'maze_stats',
    'solution_share',
    # rendering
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
    # saves
    'DEFAULT_FORMAT',
    'FORMATS',
    'JSON_FORMAT',
    'JSON_FORMAT_KEY',
    'JSON_QUEST_KEY',
    'SAVE_CHARS',
    'SAVE_FORMAT',
    'SAVE_HEADER',
    'STDIN_NAME',
    'STDIO_PATH',
    'TEXT_FORMAT',
    'SaveFileError',
    'SavedMaze',
    'parse_json_save',
    'parse_save',
    'picture_chars',
    'read_save',
    'save_json',
    'save_lines',
    'style_document',
    'write_save',
    # keys
    'INTERRUPT_KEY',
    'KEY_POLL_INTERVAL',
    'WINDOWS_INTERRUPT_KEY',
    'read_key',
    'read_key_posix',
    'read_key_timed',
    'read_key_timed_posix',
    'read_key_timed_windows',
    'read_key_windows',
    'read_response',
    # game
    'CAUGHT_BANNER',
    'CAUGHT_OUTCOME',
    'CONTROLS_LINE',
    'ESCAPED_OUTCOME',
    'EXIT_PROMPT',
    'GOODBYE_MESSAGE',
    'GUIDE_LINE',
    'GUIDE_SECONDS',
    'HINT_SECONDS',
    'HINT_STEPS',
    'PLAIN_CAUGHT_BANNER',
    'PLAIN_WIN_BANNER',
    'QUEST_CONTROLS_LINE',
    'QUIT_MESSAGE',
    'TICK_SECONDS',
    'WIN_BANNER',
    'MazeGame',
    'caught_banner',
    'win_banner',
    # chase
    'CHASE_SPEEDS',
    'DEFAULT_CHASE_POINT',
    'DEFAULT_CHASE_SPEED',
    'MAX_CHASE_CATCH_UP',
    'MAX_CHASE_POINT',
    'MAX_CHASE_SPEED',
    'MIN_CHASE_POINT',
    'MIN_CHASE_SPEED',
    'Chaser',
    'chase_setting',
    # modes
    'CHASE_MODE',
    'DEFAULT_MODE',
    'MODES',
    'MODE_CONTENT',
    'MODE_CONTROLS',
    'MODE_ITEMS',
    'MODE_NOTES',
    'MODE_OPTIONS',
    'PLAIN_MODE',
    'QUEST_MODE',
    'chase_game',
    'game_mode',
    'mode_content',
    'mode_controls',
    'mode_status',
    'plain_game',
    'quest_content',
    'quest_game',
    # quest
    'DEFAULT_QUEST_STAGES',
    'MAX_QUEST_STAGES',
    'MIN_QUEST_STAGES',
    'Quest',
    'door_cells',
    'place_quest',
    'reachable',
    # cli
    'DEFAULT_DIFFICULTY',
    'DIFFICULTIES',
    'EXIT_FILE_ERROR',
    'EXIT_NO_WAY_THROUGH',
    'EXIT_OK',
    'EXIT_SAVE_FILE',
    'EXIT_USAGE',
    'algorithm_summary',
    'asks_to_play',
    'braid_share',
    'build_game',
    'build_maze',
    'build_parser',
    'chase_number',
    'chase_point',
    'chase_speed',
    'collectible_count',
    'content_seed',
    'difficulty_summary',
    'is_quiet',
    'main',
    'maze_char',
    'maze_dimension',
    'mode_summary',
    'notice',
    'quest_stage_count',
    'resolve_dimensions',
    'style_summary',
]
