#!/usr/bin/env python3
# test_py_maze
# Unit tests for the py_maze generator, game and command-line parser.

import argparse
import collections
import contextlib
import copy
import doctest
import fnmatch
import importlib
import importlib.util
import inspect
import io
import json
import os
import pickle
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import tokenize
import unicodedata
import unittest
from unittest import mock

import py_maze

# the checkout the tests run against, so a subprocess started by one can
# find the package without depending on the working directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# the package itself, so the modules under it can be read as text as
# well as imported
PACKAGE_DIR = os.path.join(PROJECT_ROOT, 'py_maze')

# every module of the package, and the one that is allowed a terminal
PACKAGE_MODULES = ('algorithms', 'algorithms.backtracker',
                   'algorithms.division', 'algorithms.prim', 'analysis',
                   'chase', 'cli', 'game', 'generation', 'grid', 'keys',
                   'modes', 'quest', 'rendering', 'saves', 'solving',
                   'version')
TERMINAL_FREE_MODULES = ('algorithms', 'algorithms.backtracker',
                         'algorithms.division', 'algorithms.prim', 'analysis',
                         'chase', 'generation', 'grid', 'quest', 'rendering',
                         'saves', 'solving')

# the platform machinery that used to sit at the top of the flat module
TERMINAL_MODULES = ('msvcrt', 'termios', 'tty')

# the files the repository carries beside the package, each of which
# states something the package has to agree with
CHANGELOG_PATH = os.path.join(PROJECT_ROOT, 'CHANGELOG.md')
CONTRIBUTING_PATH = os.path.join(PROJECT_ROOT, 'CONTRIBUTING.md')
GITIGNORE_PATH = os.path.join(PROJECT_ROOT, '.gitignore')
LICENSE_PATH = os.path.join(PROJECT_ROOT, 'LICENSE')
MANIFEST_PATH = os.path.join(PROJECT_ROOT, 'pyproject.toml')
README_PATH = os.path.join(PROJECT_ROOT, 'README.md')
TODO_PATH = os.path.join(PROJECT_ROOT, 'TODO.md')
WORKFLOW_PATH = os.path.join(PROJECT_ROOT, '.github', 'workflows',
                             'tests.yml')
PAGES_WORKFLOW_PATH = os.path.join(PROJECT_ROOT, '.github', 'workflows',
                                   'workflow.yml')

# this file, read as text rather than run. Its comments date what they
# say about the package, and a date is a claim CHANGELOG.md either
# states or does not
SUITE_PATH = os.path.join(PROJECT_ROOT, 'test_py_maze.py')

# the module the command line is built in, read as text where what is
# wanted is the comment beside a definition rather than the value
CLI_PATH = os.path.join(PROJECT_ROOT, 'py_maze', 'cli.py')

# the documentation site, one page to a file. The README is the front door
# now, so the prose these tests run against lives here rather than there
DOCS_DIR = os.path.join(PROJECT_ROOT, 'docs')
DEVELOPMENT_PATH = os.path.join(DOCS_DIR, 'development.md')
GENERATING_PATH = os.path.join(DOCS_DIR, 'generating.md')
ANALYSIS_PATH = os.path.join(DOCS_DIR, 'analysis.md')
CHEATSHEET_PATH = os.path.join(DOCS_DIR, 'CHEATSHEET.md')
LIBRARY_PATH = os.path.join(DOCS_DIR, 'library.md')
MODES_PATH = os.path.join(DOCS_DIR, 'modes.md')
OPTIONS_PATH = os.path.join(DOCS_DIR, 'options.md')
PLAYING_PATH = os.path.join(DOCS_DIR, 'playing.md')
SAVE_FORMAT_PATH = os.path.join(DOCS_DIR, 'save-format.md')
SCRIPTING_PATH = os.path.join(DOCS_DIR, 'scripting.md')
EXAMPLES_PATH = os.path.join(DOCS_DIR, 'examples.md')

# what the site is built out of, beside the pages themselves
DESIGN_LANGUAGE_PATH = os.path.join(PROJECT_ROOT, 'DESIGN_LANGUAGE.md')
SITE_ASSETS_DIR = os.path.join(DOCS_DIR, 'assets')
SITE_BUILD_DIR = os.path.join(DOCS_DIR, '_build')
SITE_MAZES_DIR = os.path.join(SITE_ASSETS_DIR, 'mazes')

# the build scripts site_build_module() has already imported. An anchor
# is read one heading at a time and the pages carry a hundred of them,
# so the script is read once rather than once a heading
SITE_BUILD_MODULES = {}
SITE_SCRIPT_PATH = os.path.join(SITE_ASSETS_DIR, 'js', 'site.js')
SITE_CONFIG_PATH = os.path.join(DOCS_DIR, '_config.yml')
SITE_CSS_PATH = os.path.join(SITE_ASSETS_DIR, 'css', 'site.css')
SITE_LAYOUT_PATH = os.path.join(DOCS_DIR, '_layouts', 'default.html')
SITE_NAV_PATH = os.path.join(DOCS_DIR, '_data', 'nav.yml')

# the README is a front door rather than a manual, and these are the sizes
# it is kept under. A README past either one is documentation that wants a
# page of its own
README_MAX_LINES = 300
README_MAX_CHARACTERS = 30000

# the length past which a page is given its own contents, standing
# beside the text on a wide screen and folded above it on a narrow one.
# A page is long when the side menu's single entry for it has stopped
# being enough to find a section by. The number was 200 while
# docs/examples.md did not exist, and that page is 190 lines of three
# whole jobs a reader picks between rather than reads down, so the line
# moved under it instead of the sentence being rewritten round it: at
# 150, the 11 pages over it carry 3 sections apiece or more, and the
# longest page under it is `docs/saving.md` at 130 lines with no
# heading in it at all. Both halves of that sentence are read back by
# the suite, the page it names included, so the next page added
# falsifies it out loud rather than quietly
SITE_TOC_MIN_LINES = 150

# the most the generated search index may weigh. It is fetched on the
# first key a reader presses, so its size is part of whether the search
# answers at all, and indexing the prose under the headings rather than
# the headings is what would break it: the pages are 194,160 bytes of
# Markdown between them, and their titles, summaries and headings 9,730
SITE_SEARCH_INDEX_MAX_BYTES = 65536

# the Markdown documents in the repository root that are written by a
# tool rather than by a person: the archive the completed-items roll
# creates beside TODO.md for a repository that asks for one, and the year
# files the changelog roll moves older entries into. Each holds text
# verbatim under a heading the roll writes itself, so the shape is the
# roll's and not this repository's to keep, and the checks that read the
# root for documents leave them out rather than measuring generated text.
# Neither is tracked - .gitignore names both - so neither need be on disk
# at all, and in a fresh clone neither is: each is written beside a
# working copy its roll has run in. That .gitignore is read back for
# both patterns by
# TestRepositoryTextShape.test_the_generated_documents_are_the_ones_
# gitignore_leaves_out, so a run that drops or negates either line
# fails a test rather than leaving this comment and the three
# documents that say the same thing wrong. What the index holds is the
# stronger fact and is not what is read: a `git add -f` on either file
# leaves .gitignore alone and still passes, which is the limit
# CONTRIBUTING.md, docs/development.md and the 1.0.0a21 entry now
# state and this comment used to overstate
#
# The changelog's are matched on the pattern rather than named, because
# there is one per year: a list of them is a list that falls behind on a
# January 1st, and what it would fail is the check holding the root
# against DOCUMENTS - which is to say the new year would be reported as
# an unread document rather than as a list needing a line
GENERATED_DOCUMENT = 'TODO-archive.md'
ROLLED_CHANGELOG = re.compile(r'^CHANGELOG-\d{4}\.md$')

# the width this file is written to. 3.0.1 re-wrapped a line whose
# backslash and newline had arrived as seventeen spaces, leaving a
# 144-character line that was still valid Python and still passed: the
# shape was the only thing about it that had changed, so the shape is
# what is read here
SUITE_MAX_LINE_LENGTH = 85

# the width the package is written to, which is a different number from
# the one above and deliberately so: CONTRIBUTING.md asks the package for
# lines under 80 characters, and this file is a test suite whose names are
# sentences. The same collapsed continuation leaves the same long line of
# valid Python wherever it is written, so both sides are read, each
# against its own number
PACKAGE_MAX_LINE_LENGTH = 79


def relative_luminance(color):
    # the relative luminance of a colour, as WCAG 2 defines it
    #
    # Args:
    #     color: The colour as "#rrggbb"
    #
    # Returns:
    #     float: Its luminance, 0 for black and 1 for white

    digits = color.lstrip('#')
    channels = [int(digits[at:at + 2], 16) / 255
                for at in (0, 2, 4)]
    linear = [value / 12.92 if value <= 0.03928
              else ((value + 0.055) / 1.055) ** 2.4
              for value in channels]

    return (0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2])


def contrast_ratio(one, other):
    # the contrast between two colours, as WCAG 2 measures it
    #
    # Args:
    #     one: A colour as "#rrggbb"
    #     other: The colour it is read against
    #
    # Returns:
    #     float: The ratio, from 1 for identical to 21 for black on white

    lighter = max(relative_luminance(one), relative_luminance(other))
    darker = min(relative_luminance(one), relative_luminance(other))

    return (lighter + 0.05) / (darker + 0.05)

# the box-drawing characters the documentation draws the project structure
# with, built from their code points so this file stays ASCII
TREE_BRANCH = chr(0x251C) + chr(0x2500) * 2 + ' '  # an entry, more below it
TREE_LAST = chr(0x2514) + chr(0x2500) * 2 + ' '    # the last at its level
TREE_TRUNK = chr(0x2502) + ' ' * 3                 # the line running down
TREE_GAP = ' ' * 4                                 # where that line ended


def read_project_file(path):
    # read one of the repository's own files
    #
    # Args:
    #     path: Absolute path to the file
    #
    # Returns:
    #     str: Its contents

    with open(path, encoding='utf-8') as handle:
        return handle.read()


def published_pages():
    # the Markdown files under docs/ that are pages, which is all of
    # them: the layout, the menu and the assets sit in their own folders
    #
    # Two classes read this. TestDocumentationSite holds the set against
    # the pages it knows by name, and TestRepositoryTextShape reads every
    # one of them for its shape, so a page added to docs/ and nowhere
    # else is caught by the first and measured by the second
    #
    # Returns:
    #     set: The file names, without the folder in front of them

    return {name for name in os.listdir(DOCS_DIR)
            if name.endswith('.md')}


def root_documents():
    # the Markdown documents the repository root carries, read from the
    # folder rather than named, so that a document added to the root is
    # found rather than waited on
    #
    # Two classes read this, the way the two beside published_pages()
    # do. TestRepositoryTextShape holds the set against the documents it
    # reads for their shape, and TestDevelopmentFileTree holds it
    # against the project structure the site draws, so a new root
    # document is caught by the first and has to be put on the map by
    # the second
    #
    # Returns:
    #     set: The file names, without the folder in front of them, and
    #     without the generated documents GENERATED_DOCUMENT and
    #     ROLLED_CHANGELOG name

    return {name for name in os.listdir(PROJECT_ROOT)
            if name.endswith('.md') and name != GENERATED_DOCUMENT
            and not ROLLED_CHANGELOG.match(name)}


def gitignore_ignores(name):
    # whether .gitignore, as the repository carries it, keeps a file of
    # this name in the repository root out of the index
    #
    # The patterns are read in order and the last one to match wins,
    # the way git reads them, so a `!` line below a pattern undoes it
    # rather than being counted as a second pattern. Only the root is
    # answered for: a line ending in a slash names a folder, which is
    # not what any caller here is asking about, and a leading slash is
    # already anchored at the root this reads
    #
    # Args:
    #     name: The file name, without a folder in front of it
    #
    # Returns:
    #     bool: True when the file would be ignored

    ignored = False
    for line in read_project_file(GITIGNORE_PATH).splitlines():
        # git drops trailing whitespace from a pattern unless it is
        # escaped, and the CHANGELOG-*.md line here carries one space
        pattern = line.rstrip()
        if not pattern or pattern.startswith('#') or pattern.endswith('/'):
            continue

        negated = pattern.startswith('!')
        if negated:
            pattern = pattern[1:]

        if fnmatch.fnmatchcase(name, pattern.lstrip('/')):
            ignored = not negated

    return ignored


def package_modules():
    # every module of the package as a file to read, rather than as a
    # name to import. The tree is walked rather than taken from
    # PACKAGE_MODULES so that __init__.py and __main__.py are read too
    #
    # Returns:
    #     list: Their names relative to the repository root, written with
    #     forward slashes whatever the platform, in sorted order

    found = []
    for folder, _, names in os.walk(PACKAGE_DIR):
        inside = os.path.relpath(folder, PROJECT_ROOT).replace(os.sep, '/')
        found += ['%s/%s' % (inside, name) for name in names
                  if name.endswith('.py')]

    return sorted(found)


def quoted_depth(line):
    # how deep in blockquotes a line sits, and what is left of the line
    # once the markers in front of it are taken off
    #
    # A blockquote marker is up to three spaces of indentation, a `>`,
    # and one optional space after it, which is the marker CommonMark
    # reads. They are counted one at a time rather than stripped in a
    # single pass, so that a quote inside a quote reads as two deep
    #
    # Args:
    #     line: The line, without its ending
    #
    # Returns:
    #     tuple: How many markers stood in front of the line, and what
    #     is left of it after them

    depth = 0
    rest = line
    marker = re.match(r' {0,3}>[ \t]?', rest)
    while marker:
        depth += 1
        rest = rest[marker.end():]
        marker = re.match(r' {0,3}>[ \t]?', rest)

    return depth, rest


def fenced_lines(lines):
    # which of a document's lines belong to a fenced code block, and
    # where a block the document never closed was opened
    #
    # A fence opens on three or more backticks or tildes and closes on a
    # run of the same character that is at least as long and carries
    # nothing after it, the way a Markdown reader pairs the two. Leading
    # whitespace is allowed on either, because the repository writes
    # fenced blocks inside list items
    #
    # Blockquote markers come off before a fence is matched, so a fence
    # written inside a quote opens a block rather than reading as prose.
    # That is the construct this repository writes most of - CHANGELOG.md
    # records every correction as a dated blockquote, and TODO.md and the
    # notes beside it carry long runs of them - and a fence pattern that
    # stopped at the quote marker left all of it unread. The depth the
    # fence opened at is kept with it: only a fence at that same depth
    # closes it, a line deeper than it is content, and a line shallower
    # than it has left the quote, which ends the block the way a Markdown
    # reader ends one whose container closed
    #
    # Blankness is read off the whole line rather than off what is left
    # after the markers, which is deliberate and is the boundary of this
    # reading: a blockquote writes its own blank line as a bare `>`, and
    # that is a line with content on it here
    #
    # Args:
    #     lines: The document's lines, without their endings
    #
    # Returns:
    #     tuple: The numbers of the lines inside a fenced block, counting
    #     from 1 and counting the two fences themselves, as a set; and
    #     the number of the opening fence of a block the document ended
    #     without closing, or None where every block it opened closed

    inside = set()
    opened = None
    opened_at = None
    opened_depth = 0
    for number, line in enumerate(lines, start=1):
        depth, rest = quoted_depth(line)
        fencing = re.match(r'\s*(`{3,}|~{3,})(.*)$', rest)

        if opened is not None and depth < opened_depth:
            opened = None
            opened_at = None

        if opened is not None:
            inside.add(number)
            if (depth == opened_depth and fencing
                    and fencing.group(1)[0] == opened[0]
                    and len(fencing.group(1)) >= len(opened)
                    and not fencing.group(2).strip()):
                opened = None
                opened_at = None
        elif fencing:
            inside.add(number)
            opened = fencing.group(1)
            opened_at = number
            opened_depth = depth

    return inside, opened_at


def strip_fenced_blocks(document):
    # a document with everything inside its fenced blocks taken out, so
    # the commands and the mazes a page shows are not read as the prose
    # around them. The lines stay, emptied, so a line of the result is
    # still the line of the file it came from
    #
    # Args:
    #     document: The whole of the file, as one string
    #
    # Returns:
    #     str: The document, with every line of a fenced block blank

    lines = document.splitlines()
    inside = fenced_lines(lines)[0]

    return '\n'.join('' if number in inside else line
                      for number, line in enumerate(lines, start=1))


def site_build_module(name):
    # one of the scripts under docs/_build that write the site's
    # generated files, imported from its path. They are not part of the
    # package and cannot be imported by name, and what they do is read
    # here rather than written out a second time: the anchor a heading
    # answers to is defined in exactly one place, and both the link
    # check and the search results are built from it
    #
    # Args:
    #     name: The script's file name, without the .py
    #
    # Returns:
    #     module: The imported module

    if name in SITE_BUILD_MODULES:
        return SITE_BUILD_MODULES[name]

    path = os.path.join(SITE_BUILD_DIR, '%s.py' % name)
    if not os.path.isfile(path):
        raise AssertionError('docs/_build/%s.py is missing, and the site '
                             'is built from it' % name)

    spec = importlib.util.spec_from_file_location('site_build_%s' % name,
                                                  path)
    module = importlib.util.module_from_spec(spec)
    # one of them imports another by name, which is what the workflow
    # gives it for nothing: Python puts a script's own folder on the
    # path when it runs one. Loaded from a path instead, the folder has
    # to be put there, and it is left there rather than taken off again
    # because these modules are cached above and kept for the run
    if SITE_BUILD_DIR not in sys.path:
        sys.path.insert(0, SITE_BUILD_DIR)
    spec.loader.exec_module(module)
    SITE_BUILD_MODULES[name] = module

    return module


def site_build_scripts():
    # every script under docs/_build as a file to read, the way
    # package_modules() reads the package
    #
    # Returns:
    #     list: Their names relative to the repository root, written
    #     with forward slashes whatever the platform, in sorted order

    if not os.path.isdir(SITE_BUILD_DIR):
        return []

    return sorted('docs/_build/%s' % name
                  for name in os.listdir(SITE_BUILD_DIR)
                  if name.endswith('.py'))


def heading_anchor(heading):
    # the anchor a heading answers to on the built site, as the script
    # that writes the search index reads one. The reading itself is
    # documented there, and defined only there
    #
    # Args:
    #     heading: The heading's text as the page writes it, without the
    #         # marks in front of it
    #
    # Returns:
    #     str: The anchor, without the # in front of it

    return site_build_module('search_index').heading_anchor(heading)


def doubled_blank_lines(lines):
    # the blank lines of a document that stand directly below another,
    # reading a line of nothing but whitespace as blank the way
    # markdownlint MD012 does
    #
    # What is inside a fenced code block is not read. MD012 exempts a
    # fence because the blank lines in there belong to the code rather
    # than to the prose around it, and two blank lines between top-level
    # definitions is exactly what PEP 8 asks of a Python example - which
    # is the example CONTRIBUTING.md tells a contributor to write.
    # fenced_lines() carries the fence rule and which lines it covers
    #
    # Args:
    #     lines: The document's lines, without their endings
    #
    # Returns:
    #     list: The number of the second blank line of each pair,
    #     counting from 1 as the file is read

    inside, _ = fenced_lines(lines)
    doubled = []
    blank_above = False
    for number, line in enumerate(lines, start=1):
        if number in inside:
            blank_above = False
        elif not line.strip():
            if blank_above:
                doubled.append(number)
            blank_above = True
        else:
            blank_above = False

    return doubled


def tripled_blank_lines(lines):
    # the blank lines of a Python file that stand third or later in a
    # run, which is one more than the file is written to anywhere: PEP 8
    # asks two between top-level definitions, one between methods, and
    # names no shape at all that takes three
    #
    # No fence is read, unlike doubled_blank_lines(). The exemption
    # there is MD012's, and the reason for it is that two blank lines
    # inside a block are PEP 8 asking for them - which is this rule
    # rather than something to be excused from it. No Python file here
    # carries a backtick fence at all, and a run of blank lines inside
    # a docstring is still a run a reader scrolls past
    #
    # Args:
    #     lines: The file's lines, without their endings
    #
    # Returns:
    #     list: The number of each blank line standing third or later in
    #     a run, counting from 1 as the file is read

    tripled = []
    blanks = 0
    for number, line in enumerate(lines, start=1):
        blanks = blanks + 1 if not line.strip() else 0
        if blanks > 2:
            tripled.append(number)

    return tripled


# how CHANGELOG.md heads an entry: the version in brackets and the date
# it was written. The one other shape is the dateless `## [Unreleased]`
# heading Keep a Changelog puts above the entries and CONTRIBUTING.md
# sends documentation and chore work to, which carries neither a version
# nor a date because neither is settled yet
#
# The label is held to that vocabulary rather than to being in brackets.
# `([^\]]+)` read any bracketed text as a version, so `## [TBD]`,
# `## [next]` and a real entry whose date was forgotten were all a third
# shape that passed the check written to catch a third shape. A
# forgotten date was caught only while its entry was the newest, by the
# version check reading dated[0]; an older entry losing its date was
# reported by nothing
#
# `## [1.0.0 under semver]` is the one label outside both shapes, and it
# is named here rather than allowed by a loose pattern: the scheme this
# counter replaced spent `1.0.0` on 2025-12-25, and the plain
# `## [1.0.0]` is kept for the release the counter is climbing to.
# Naming it is what makes it the only one - a fourth label coined later
# is reported until somebody writes it down beside this one
UNRELEASED_ENTRY = 'Unreleased'
SEMVER_FINAL_ENTRY = '1.0.0 under semver'
CHANGELOG_VERSION = r'\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?'
CHANGELOG_HEADING = re.compile(
    r'^## \[(?P<version>%s|%s)\] - (?P<date>\d{4}-\d{2}-\d{2})$'
    r'|^## \[(?P<waiting>%s)\]$'
    % (CHANGELOG_VERSION, re.escape(SEMVER_FINAL_ENTRY),
       re.escape(UNRELEASED_ENTRY)))

# one heading of CHANGELOG.md, read apart from the entry under it. The
# version is None where the line is neither shape above, so a heading
# written some third way is reported rather than skipped over
ChangelogEntry = collections.namedtuple('ChangelogEntry',
                                        'version date number')

# the heading each of TestVersion.SCHEME_DOCUMENTS writes its scheme
# under. CHANGELOG.md has none: what it says about the scheme is the
# preamble above its first entry, and everything below that is history,
# written under whatever scheme was current on the day
SCHEME_HEADING = 'The Version Number'

# the two level 2 sections of TODO.md that are not road map: the queue a
# run works from, and the archive of what it has worked. Neither opens
# with a paragraph saying what it covers, because neither is an area of
# work - one is this week's and the other is every week's before it
WORKING_SECTIONS = ('Current', 'Complete')

# the three words a single counter cannot carry out, and the one place
# they are allowed: named together, as the group the version has not
# got. "There is no patch, minor or major to move" is the sentence both
# scheme documents are written around, so the triple comes off before
# the words are looked for, and what is left is a weight named on its
# own - prose telling a run to move a number 1.0.0aN has nowhere to put
VERSION_WEIGHT_GROUP = re.compile(r'patch,\s+minor\s+or\s+major',
                                  re.IGNORECASE)
VERSION_WEIGHT = re.compile(r'\b(?:patch|minor|major)\b', re.IGNORECASE)


def starts_a_changelog_entry(number, line, inside):
    # whether this line of CHANGELOG.md starts an entry, which is the
    # one question both readers of the file ask
    #
    # They used to ask it differently, and the two answers diverged on
    # the likeliest spelling to meet: `## Unreleased`, which is
    # `## [Unreleased]` written from memory. changelog_entries() took
    # any `## ` line and reported it as a heading it could not read,
    # while scheme_prose() ended the preamble on `## [` and so did not
    # end it there at all - the preamble swallowed that section's body,
    # and the weight check failed on whatever it said about a patch or a
    # minor. Two checks failed for one mistake and the louder one
    # described the wrong thing. One reader is what stops that
    #
    # Args:
    #     number: The line's number, counting from 1
    #     line: The line as the file writes it
    #     inside: The fenced line numbers fenced_lines() reports
    #
    # Returns:
    #     bool: True where the line opens an entry

    return number not in inside and line.startswith('## ')


def changelog_entries(path=CHANGELOG_PATH):
    # every entry heading a changelog carries, in the order the file
    # writes them
    #
    # What is inside a fenced block is not read, so the `## [Unreleased]`
    # CONTRIBUTING.md shows a contributor stays an example even when the
    # same shape is shown here one day
    #
    # Args:
    #     path: Absolute path to the changelog. This project's unless a
    #         test writes a synthetic one, which is how the fenced
    #         reading below is pinned - this file carries no fence
    #
    # Returns:
    #     list: One ChangelogEntry per `## ` heading, its version and
    #     date None together where the heading is neither shape

    lines = read_project_file(path).splitlines()
    inside, _ = fenced_lines(lines)

    entries = []
    for number, line in enumerate(lines, start=1):
        if not starts_a_changelog_entry(number, line, inside):
            continue

        heading = CHANGELOG_HEADING.match(line)
        if heading:
            version = heading.group('version') or heading.group('waiting')
            date = heading.group('date')
        else:
            version = date = None

        entries.append(ChangelogEntry(version, date, number))

    return entries


# where one statement of an entry gives way to the next: a bullet of any
# marker, or a numbered item. A wrapped line of the statement above is
# indented and opens with none of them, which is what the join below
# reads it as
STATEMENT_OPENER = re.compile(r'\s*(?:[-*+]|\d+\.)\s')

# the openers that give way inside a paragraph, which is the narrower
# set. A number other than 1 is only a marker where a numbered list is
# already running: Markdown lets a numbered item interrupt a paragraph
# only where it is numbered 1, and a line opening "20." under running
# prose is a figure the line above ran out of room for. The 1.0.0a9
# entry wraps `collected 0/9` at 20 onto a line of its own
PARAGRAPH_OPENER = re.compile(r'\s*(?:[-*+]|1\.)\s')


def changelog_statements(path=CHANGELOG_PATH):
    # every entry of a changelog as the statements it is written in,
    # keyed by the version heading them
    #
    # A statement is one bullet or one paragraph, its wrapped lines
    # joined back into a line. The file wraps at the width it is read
    # to, so a claim naming a constant and counting its characters is as
    # likely to straddle a break as not, and a reader working a line at
    # a time would see half of one. The join ends at the next bullet,
    # the next blank line and the next heading, which is as far as one
    # statement reaches
    #
    # Which openers end it depends on what is running. Inside a list
    # any numbered item opens the next statement; inside a paragraph
    # only a bullet or a `1.` does, because a line of running prose
    # opening "20." carries a figure the line above ran out of room for
    # rather than a list starting at 20
    #
    # What is inside a fenced block is an example and never prose of the
    # entry holding it, which is how changelog_entries() already reads
    # one. Reading the fences on one side only was worse than reading
    # them on neither: the fenced `## ` heading was skipped, so it opened
    # no entry, while the bullet under it was appended to the enclosing
    # entry's statements - and that entry then answered for a count it
    # never stated. CONTRIBUTING.md shows a contributor a worked entry of
    # exactly that shape, so it is a block this file can come to carry. A
    # fence closes the statement running into it and none of its lines
    # joins one
    #
    # Args:
    #     path: Absolute path to the changelog. This project's unless a
    #         test writes a synthetic one
    #
    # Returns:
    #     dict: Version to its statements, one string each, keyed in the
    #     order the file writes its entries. The preamble above the first
    #     entry is under None, as is a heading neither shape, and nothing
    #     looks either up

    lines = read_project_file(path).splitlines()
    inside, _ = fenced_lines(lines)
    heads = {entry.number: entry.version
             for entry in changelog_entries(path)}

    statements, version, current, listed = {}, None, [], False
    for number, line in enumerate(lines, start=1):
        opens = number in heads
        fenced = number in inside
        opener = STATEMENT_OPENER if listed else PARAGRAPH_OPENER
        if current and (opens or fenced or not line.strip()
                        or line.startswith('#') or opener.match(line)):
            statements.setdefault(version, []).append(' '.join(current))
            current = []

        if opens:
            version = heads[number]
        elif not fenced and line.strip() and not line.startswith('#'):
            if not current:
                listed = bool(STATEMENT_OPENER.match(line))
            current.append(line.strip())

    if current:
        statements.setdefault(version, []).append(' '.join(current))

    return statements


# the line the changelog roll writes for each file it has moved entries
# into, which names that file and counts what is in it
ROLLED_CHANGELOG_LINE = re.compile(
    r'^>\s*(?P<count>\d+)\s+earlier\s+entr(?:y|ies)\s+in\s+'
    r'`(?P<name>CHANGELOG-\d{4}\.md)`')


def rolled_changelogs(path=CHANGELOG_PATH):
    # the rolled changelogs a changelog names, split by whether the
    # file is on disk to be read
    #
    # The roll moves entries older than the window it keeps into a
    # CHANGELOG-<year>.md beside the changelog, one file a year, and
    # writes a line here counting each. .gitignore names those files, so
    # each stands beside a working copy the roll has run in and none of
    # them is in a clone - which is the whole of why this answers in two
    # lists. An entry in the first is still readable; an entry the
    # second accounts for is in the changelog's history rather than in a
    # document, and a reading that wanted it can say it was out of reach
    # rather than report it missing
    #
    # The lines are read in the order the file writes them, which is the
    # order the entries themselves are written in, newest year first
    #
    # Args:
    #     path: Absolute path to the changelog
    #
    # Returns:
    #     tuple: The paths of the rolled files that are on disk, and the
    #     names of the ones that are not

    here, away = [], []
    for line in read_project_file(path).splitlines():
        named = ROLLED_CHANGELOG_LINE.match(line.strip())
        if not named:
            continue

        beside = os.path.join(os.path.dirname(path), named.group('name'))
        if os.path.exists(beside):
            here.append(beside)
        else:
            away.append(named.group('name'))

    return here, away


def changelog_history(path=CHANGELOG_PATH):
    # every entry's statements, read across the changelog and whatever
    # the roll has moved out of it that is still on disk
    #
    # changelog_statements() answers for one file, which is what every
    # reading of this project's own shape wants: those hold the
    # changelog to how it is written, and the rolled files are written
    # by the roll rather than by a run. A claim about an entry older
    # than the roll's window wants the history instead, and gets as much
    # of it as the checkout holds
    #
    # The order is the order the entries were written in, which
    # settling_entry() reads the earliest entry off: the changelog's own
    # first, then each rolled file in the order its line is written,
    # newest year first. An entry heading both files is read from the
    # changelog, which is the copy a run maintains
    #
    # Args:
    #     path: Absolute path to the changelog
    #
    # Returns:
    #     dict: Version to its statements, newest first. The preamble
    #     each file opens with is left out, since nothing looks it up

    here, _ = rolled_changelogs(path)
    history = {}
    for one in [path] + here:
        for version, statements in changelog_statements(one).items():
            if version is not None:
                history.setdefault(version, statements)

    return history


def oldest_changelog_entry(path=CHANGELOG_PATH):
    # the version of the oldest entry the changelog itself still
    # carries, which is the bottom of the window the roll keeps
    #
    # The roll moves the oldest entries out, so everything below this
    # one is in a rolled file and everything from it upward is in the
    # document. That is the line claim_out_of_reach() reads a credited
    # version against, and it is read off the file rather than kept
    # here, since the roll moves it on whatever day it next runs
    #
    # The waiting entry is passed over: it carries no version and
    # stands above the dated entries rather than below them
    #
    # Args:
    #     path: Absolute path to the changelog
    #
    # Returns:
    #     str: That version, or None where the file carries no entry
    #     with one

    versions = [entry.version for entry in changelog_entries(path)
                if entry.version and entry.version != UNRELEASED_ENTRY]

    return versions[-1] if versions else None


# a version read apart for the one comparison this file makes: the core
# numbers, and the pre-release counter under them where there is one
COUNTED_VERSION = re.compile(r'^(?P<major>\d+)\.(?P<minor>\d+)'
                             r'\.(?P<patch>\d+)'
                             r'(?:(?P<kind>a|b|rc)(?P<counter>\d+))?$')

# how the three pre-release kinds sort under one core, as PEP 440 orders
# them. A core with no counter at all is ordered by version_order()
# rather than here, since this project's un-countered numbers belong to
# the scheme that ran before the counter rather than to a release above
# it
PRERELEASE_ORDER = {'a': 0, 'b': 1, 'rc': 2}


def version_order(version):
    # a sort key for one version of this project, for comparing it with
    # another of its own
    #
    # An un-countered number sorts below every countered one however
    # large it reads. This project numbered itself with semver until
    # 2026-10-09 and reached 3.0.4 there, so a core comparison alone
    # would put the whole of that history above a counter climbing from
    # 1.0.0a1 - and the history ran first. The two schemes are told
    # apart by the counter, which is the only mark either carries
    #
    # The release the counter is climbing to is the one number that
    # will read the other way, since it carries no counter either. It
    # costs nothing: the only caller asks whether a version stands below
    # the oldest entry a changelog carries, and the newest release ever
    # written is the entry at the top of it rather than a version
    # anything has to reach past the roll for
    #
    # Args:
    #     version: The version, as a heading or a comment writes it
    #
    # Returns:
    #     tuple: A key comparable with another of these, or None where
    #     the string is neither shape

    read = COUNTED_VERSION.match(version or '')
    if not read:
        return None

    core = (int(read.group('major')), int(read.group('minor')),
            int(read.group('patch')))
    if not read.group('kind'):
        return (0, core)

    return (1, core, PRERELEASE_ORDER[read.group('kind')],
            int(read.group('counter')))


def predates_the_changelog(version, oldest):
    # whether an entry credited to this version would stand below the
    # oldest entry the changelog still carries
    #
    # This is what tells an entry the roll has moved from one that was
    # never written. The roll only ever moves the oldest entries, so a
    # version standing at or above the bottom of the window is one the
    # document itself covers: an entry of that version that cannot be
    # read is an entry that does not exist, whatever the rolled files
    # hold. Below the window there is no telling, and the reading leans
    # the way that skips rather than the way that calls a true comment
    # wrong
    #
    # An unreadable version on either side answers True for the same
    # reason: it is the lenient answer, and it leaves a shape nobody has
    # met reported by the check that was already reading it rather than
    # by this one
    #
    # Args:
    #     version: The version a claim credits
    #     oldest: The oldest version the changelog carries, as
    #         oldest_changelog_entry() reads it
    #
    # Returns:
    #     bool: True where the version stands below that entry

    mine, theirs = version_order(version), version_order(oldest)
    if mine is None or theirs is None:
        return True

    return mine < theirs


def claim_out_of_reach(statements, versions, away, oldest):
    # why a claim about an entry cannot be checked, where the roll has
    # moved every entry it credits out of the checkout
    #
    # A claim credits one version or a few, and one of them carrying the
    # pairing is enough, so this only answers where none of them can be
    # read at all. A clone carries no rolled file, so this is the state
    # of a claim credited below the window from the run that rolls its
    # entry onward - and a skip naming the file says that, where a
    # failure would report a true comment as a wrong one and the earliest
    # entry still in the file would answer for an entry that is not
    #
    # The window is what keeps a version nobody ever wrote out of that
    # answer. Absence alone cannot tell the two apart, and read on
    # absence alone this reported a comment crediting 1.0.0a99 as an
    # entry the roll had overtaken - so the same comment failed in a
    # checkout holding its rolled files and skipped in a clone, which is
    # the one place the two readings must not differ
    #
    # Args:
    #     statements: The history, as changelog_history() keys it
    #     versions: The versions the claim credits
    #     away: The rolled files that are not on disk, as
    #         rolled_changelogs() names them
    #     oldest: The oldest version the changelog carries, as
    #         oldest_changelog_entry() reads it
    #
    # Returns:
    #     str: The reason, for a test to skip with, or None where one of
    #     the entries can be read or stands inside the window

    if any(version in statements for version in versions):
        return None
    if not away:
        return None
    if not all(predates_the_changelog(version, oldest)
               for version in versions):
        return None

    return ('the entry this is read against is credited to %s, which the '
            'changelog roll has moved into %s - a file .gitignore keeps '
            'out of the repository, so the entry is in the changelog\'s '
            'history rather than on disk here'
            % (' or '.join(versions), ' or '.join(away)))


def scheme_prose(path):
    # the part of a document that says how this project numbers itself
    # now, as against the part that uses a number
    #
    # Reading a span rather than a whole file is the whole point of this.
    # CHANGELOG.md names a major version three times inside the 3.0.0
    # entry, and correctly, because that is what the project was
    # numbering itself with in September. History stays as it was
    # written; the standing instruction is what is held to the counter
    #
    # A heading nested inside the span is part of it, and only a heading
    # at the span's own level or shallower closes it. That is what a
    # reader of the section sees, and it is the stricter reading here: a
    # subsection titled "Bumping the minor" is drift in the one place
    # prose is read quickest
    #
    # What is inside a fenced block is content and never a heading. The
    # toml example on docs/development.md opens with the comment
    # `# pyproject.toml`, which reads as a level 1 heading to any pattern
    # that does not know where the fences are - and a span that ended
    # there stopped above the sentence this is read for, while the PEP 440
    # link above it went on satisfying the check
    #
    # Args:
    #     path: Absolute path to one of the scheme documents
    #
    # Returns:
    #     str: The prose, its lines joined as the document writes them.
    #     Empty where the document carries no such span, which the tests
    #     reading this report rather than skip over

    lines = read_project_file(path).splitlines()
    inside, _ = fenced_lines(lines)

    if path == CHANGELOG_PATH:
        above = []
        for number, line in enumerate(lines, start=1):
            if starts_a_changelog_entry(number, line, inside):
                break
            above.append(line)

        return '\n'.join(above)

    kept = []
    depth = None
    for number, line in enumerate(lines, start=1):
        heading = (None if number in inside
                   else re.match(r'(#{1,6})\s+(.*)$', line))
        if heading:
            level = len(heading.group(1))
            if depth is not None and level <= depth:
                break
            if depth is None:
                if heading.group(2).strip() == SCHEME_HEADING:
                    depth = level
                continue

        if depth is not None:
            kept.append(line)

    return '\n'.join(kept)


def version_weights_named(text):
    # the version weights a piece of prose names on its own
    #
    # The allowance is deliberately narrow: the triple is recognized in
    # the one order the repository writes it, so a reworded denial fails
    # here rather than passing quietly. That is the right way round - a
    # failure names the line and a person reads it, where a looser
    # pattern would let the drift back in beside the denial
    #
    # Args:
    #     text: The prose, as one string
    #
    # Returns:
    #     list: The weight words it names on their own, as they are
    #     written and in the order they are written

    return VERSION_WEIGHT.findall(VERSION_WEIGHT_GROUP.sub('', text))


def version_weights_named_by_line(prose):
    # the weights a block of prose names on its own, line by line, with
    # the triple still read across the break the prose wraps it at
    #
    # version_weights_named() allows the triple inside one string, which
    # is the denial sentence the scheme documents are written around.
    # Reading a line at a time voids that allowance rather than
    # narrowing it: this repository wraps prose near the eightieth
    # column, so a denial written into a road map section arrives as
    # "no patch, minor or" and "major to move", and neither line holds
    # the run the pattern looks for. So the triple comes off the joined
    # block first, a space to a character so that the line structure and
    # the numbering both survive it, and each line is then read the way
    # version_weights_named() reads one
    #
    # Args:
    #     prose: The (line number, line) pairs road_map_prose() returns
    #
    # Returns:
    #     list: One (line number, weight) pair per weight named on its
    #     own, in the order the lines are given

    blanked = VERSION_WEIGHT_GROUP.sub(
        lambda found: re.sub(r'[^\n]', ' ', found.group(0)),
        '\n'.join(line for _, line in prose))

    return [(number, weight)
            for (number, _), line in zip(prose, blanked.splitlines())
            for weight in version_weights_named(line)]


def road_map_sections():
    # TODO.md's road map, section by section: every heading below the
    # file title that is not the queue or the archive, with the prose
    # written under it
    #
    # A subsection is a section here, and counted apart from the one
    # above it. Holding only the level 2 headings to carrying prose let
    # a section borrow its subsection's: `## Gameplay Enhancements`
    # keeps `### New Game Modes` under it, so deleting the paragraph
    # that opens the section left the subsection's intro answering for
    # both and the check below stayed green on exactly the edit it is
    # named for. A subsection heads a group of work and says what
    # finishing one of its items does to the counter, the same as a
    # section does, so it owes the same paragraph
    #
    # A line is prose here when it starts at the left margin and is not a
    # heading, a list item, a blockquote, a table row or inside a fenced
    # block. Everything an item carries is indented under it, so that one
    # rule leaves out the items and their nested properties - which is
    # what makes this safe to run over a file whose `## Current` items
    # quote the drift in order to describe it. `## Current` and
    # `## Complete` are left out by name as well, the second because an
    # archived item is never rewritten, and so is everything nested
    # under either - an override header the automation writes inside
    # `## Current` is not a road map section and owes no paragraph
    #
    # Reading the sections rather than the file is what lets a section
    # whose intro went missing be named. A heading that carries no prose
    # is reported as itself, where the joined block below says only that
    # there is less of it than there was - and nothing at all is what it
    # says once the last intro goes
    #
    # Returns:
    #     list: One (title, prose) pair per road map section, in the
    #     order TODO.md writes them, where prose is a list of (line
    #     number, line) pairs and is empty for a section carrying none

    lines = read_project_file(TODO_PATH).splitlines()
    inside, _ = fenced_lines(lines)

    sections = []
    prose = None
    working = False
    for number, line in enumerate(lines, start=1):
        if number in inside:
            continue

        heading = re.match(r'(#{1,6})\s+(.*)$', line)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()
            if level == 2:
                working = title in WORKING_SECTIONS
            elif level < 2:
                working = False

            prose = None
            if level >= 2 and not working:
                prose = []
                sections.append((title, prose))
            continue

        if prose is None:
            continue
        if not line.strip() or line[:1].isspace():
            continue
        if re.match(r'[-*+>|<]|\d+\.', line):
            continue

        prose.append((number, line))

    return sections


def road_map_prose():
    # the prose of TODO.md's road map: the paragraph that opens each
    # section, and anything else written as prose beside the items, every
    # section's run together as the weight check reads it
    #
    # Returns:
    #     list: One (line number, line) pair per prose line, counting
    #     from 1 as the file is read

    return [pair for _, prose in road_map_sections() for pair in prose]


# the shape a claim about a constant's length takes in this file's own
# comments: the constant named, the characters it runs to, and the
# version that length was settled in. A version is read with
# CHANGELOG_VERSION, so both sides of a claim recognise one the same way
#
# The name pattern is any run of capitals, and deliberately loose: what
# makes a word one of py_maze's constants is the package carrying it as
# a string, which credited_claim() asks the package rather than keeping
# a list here that a rename would quietly empty
CREDITED_VERSION = re.compile(r'\b(%s)\b' % CHANGELOG_VERSION)
CHARACTER_COUNT = re.compile(r'\b(\d+) characters\b')
CONSTANT_NAME = re.compile(r'\b[A-Z][A-Z0-9_]{3,}\b')

# where one sentence of a comment paragraph ends and the next begins
SENTENCE_BREAK = re.compile(r'(?<=[.!?])\s+')

# how far apart a constant and a count may stand inside one statement of
# an entry and still read as the same claim. A bullet runs several lines
# once its wrap is joined, and the two ends of one say nothing about
# each other
CLAIM_SPREAD = 120

# one claim a comment makes, and the first line of the paragraph making
# it. The number is the paragraph's rather than the sentence's, which is
# what a reader of a failure is sent to
CreditedClaim = collections.namedtuple('CreditedClaim',
                                       'number name count versions')


def comment_paragraphs(path):
    # every paragraph of every `#` comment in a Python file, its lines
    # joined back into one string
    #
    # The comments come from the tokenizer rather than from lines whose
    # first character is a `#`, which is the same answer on this file
    # today and stops being it the moment a line inside a string starts
    # with one
    #
    # A line of nothing but `#` ends a paragraph rather than joining the
    # two either side of it, and so does a line of code between two
    # comments. This file ends most of its paragraphs without a full
    # stop, so a reader that ran them together would hand a sentence
    # check two paragraphs as one sentence
    #
    # A comment with code in front of it is a paragraph of its own and
    # joins nothing. It is written about the line it sits on, so it
    # continues neither the block above it nor the block below - and the
    # four of them that label the tree-drawing constants would otherwise
    # be read as the closing lines of the block above them, which
    # introduces the constants rather than labelling any one of them.
    # Nothing follows those four: two blank lines and a `def` stand
    # below them, so the block they would have joined is the one over
    # their heads
    #
    # Args:
    #     path: Absolute path to the file
    #
    # Returns:
    #     list: One (line number, paragraph) pair per paragraph, in file
    #     order, the number being the paragraph's first line

    with open(path, encoding='utf-8') as handle:
        tokens = list(tokenize.generate_tokens(handle.readline))

    paragraphs, row, running = [], None, False
    for token in tokens:
        if token.type != tokenize.COMMENT:
            continue

        text = token.string.lstrip('#').strip()
        number = token.start[0]
        alone = not token.line[:token.start[1]].strip()
        if text and alone and running and number == row + 1:
            paragraphs[-1][1].append(text)
        elif text:
            paragraphs.append((number, [text]))

        row, running = number, bool(text) and alone

    return [(number, ' '.join(lines)) for number, lines in paragraphs]


def comment_sentences(path):
    # every sentence of every comment paragraph in a Python file
    #
    # The sentence is the span a claim is read in rather than the
    # paragraph. A paragraph names a version beside a count as readily
    # as about it - the one at TestPlayScreenOnANarrowTerminal counts
    # CONTROLS_LINE in its first sentence and dates a different change
    # in its last - and a reader given the paragraph would pair the two
    #
    # Args:
    #     path: Absolute path to the file
    #
    # Returns:
    #     list: One (line number, sentence) pair per sentence, the
    #     number being its paragraph's first line

    sentences = []
    for number, paragraph in comment_paragraphs(path):
        sentences += [(number, sentence.strip())
                      for sentence in SENTENCE_BREAK.split(paragraph)
                      if sentence.strip()]

    return sentences


def credited_claim(sentence):
    # the claim one sentence makes about how long a py_maze string
    # constant is, and the versions it credits for that length
    #
    # One count and one constant to a sentence is the shape. A sentence
    # naming two of either is not read at all: a count that cannot be
    # tied to one name is a claim nothing can check, and the answer to
    # one is to write it as two sentences rather than to have a reader
    # guess which number belongs to which constant
    #
    # Several versions are allowed and one of them carrying the claim is
    # enough, because a sentence dating a shortening often names the
    # version it replaced beside the one that made it, and only the
    # second owes an entry
    #
    # Args:
    #     sentence: One sentence of a comment
    #
    # Returns:
    #     tuple: (name, count, versions), the count as the sentence
    #     writes it, or None where the sentence is not that shape

    versions = sorted(set(CREDITED_VERSION.findall(sentence)))
    counts = set(CHARACTER_COUNT.findall(sentence))
    names = {name for name in CONSTANT_NAME.findall(sentence)
             if isinstance(getattr(py_maze, name, None), str)}

    if not versions or len(counts) != 1 or len(names) != 1:
        return None

    return names.pop(), counts.pop(), tuple(versions)


def credited_claims(path):
    # every claim the comments of a Python file make about how long one
    # of py_maze's string constants is
    #
    # Args:
    #     path: Absolute path to the file
    #
    # Returns:
    #     list: One CreditedClaim per sentence of that shape

    claims = []
    for number, sentence in comment_sentences(path):
        read = credited_claim(sentence)
        if read:
            claims.append(CreditedClaim(number, *read))

    return claims


def states_the_count(statements, name, count):
    # whether any one statement of an entry says that constant runs to
    # that many characters
    #
    # The two stand in either order and within CLAIM_SPREAD characters
    # of each other, which is what keeps them one clause of a statement
    # rather than the two ends of a long bullet
    #
    # Args:
    #     statements: An entry's statements, as changelog_statements()
    #         writes them
    #     name: The constant's name
    #     count: The character count, as the claim writes it
    #
    # Returns:
    #     bool: True where one statement pairs the two

    pair = re.compile(r'\b%s\b.{0,%d}?\b%s characters'
                      r'|\b%s characters.{0,%d}?\b%s\b'
                      % (re.escape(name), CLAIM_SPREAD, count,
                         count, CLAIM_SPREAD, re.escape(name)))

    return any(pair.search(statement) for statement in statements)


def entries_stating(statements, name, count):
    # the versions whose entries pair that constant with that count, in
    # the order the changelog writes them
    #
    # The order is the dict's, which changelog_statements() fills a line
    # at a time, so these come back newest first the way the file is
    # written - which is the order settling_entry() below reads the
    # earliest of them off. Sorting them as text instead put 1.0.0a12 and
    # 1.0.0a13 above 1.0.0a6, so the entry that records a change was
    # listed below the two that only restate it, in a message whose one
    # job is to send a reader to the right entry
    #
    # Args:
    #     statements: Every entry's statements, keyed by version
    #     name: The constant's name
    #     count: The character count, as the claim writes it
    #
    # Returns:
    #     list: Their versions, newest first

    return [version for version, lines in statements.items()
            if version and states_the_count(lines, name, count)]


def settling_entry(statements, name, count):
    # the one entry that settles a claim about how long a constant is:
    # the earliest whose prose pairs the two
    #
    # An entry that mentions a pairing is not the entry that settles it,
    # and reading every mention as an answer is how a comment credited to
    # the wrong version passes. Three entries pair QUEST_CONTROLS_LINE
    # with the count the suite credits it for: 1.0.0a6 records the
    # shortening that made it so, while 1.0.0a12 writes the guide's
    # answer to fit inside the line and 1.0.0a13 quotes the pair in order
    # to correct the version credited for it. Only the first is the
    # change, and the other two exist because of it
    #
    # The figure is deliberately not written above. credited_claims()
    # reads this file, so a sentence here naming the constant, a count
    # and a version is a claim like any other - and prose explaining the
    # reader would be read by it as a fourth thing to check
    #
    # Earliest is read off the changelog's own order rather than by
    # comparing the version strings. entries_stating() hands them over
    # newest first, the order the file is written in and the order
    # test_the_changelog_writes_its_dated_entries_newest_first holds it
    # to, so the last of them is the earliest to state the pair. A text
    # sort of `1.0.0aN` puts a12 and a13 below a6 and would name the
    # wrong entry; version_order() sorts them right and is still not
    # what is read here, because the file's own order is the record of
    # when the entries were written and a version string is only ever an
    # inference about that
    #
    # Args:
    #     statements: Every entry's statements, keyed by version
    #     name: The constant's name
    #     count: The character count, as the claim writes it
    #
    # Returns:
    #     str: That entry's version, or None where no entry states the
    #     pair at all

    stating = entries_stating(statements, name, count)

    return stating[-1] if stating else None


def version_pair(text):
    # read a Python version such as "3.10" as numbers, so versions compare
    # by number rather than as text, where "3.9" sorts above "3.10"
    #
    # Args:
    #     text: Version as it is written in the manifest or the workflow
    #
    # Returns:
    #     tuple: (major, minor)

    major, minor = text.split('.')[:2]
    return int(major), int(minor)


def manifest_python_floor():
    # the oldest Python the manifest supports, from requires-python
    #
    # Returns:
    #     tuple: (major, minor)

    floor = re.search(r'requires-python\s*=\s*">=\s*(\d+\.\d+)"',
                      read_project_file(MANIFEST_PATH))
    return version_pair(floor.group(1))


def manifest_python_versions():
    # every Python version the manifest claims, from its classifiers. The
    # bare "Python :: 3" classifier names no release, so it is not one
    #
    # Returns:
    #     list: (major, minor) pairs, in the order they are listed

    listed = re.findall(r'Programming Language :: Python :: (\d+\.\d+)',
                        read_project_file(MANIFEST_PATH))
    return [version_pair(version) for version in listed]


def workflow_matrix(name):
    # read one inline list out of the workflow's build matrix
    #
    # Args:
    #     name: Key of the matrix entry, such as 'os'
    #
    # Returns:
    #     list: The values, with any surrounding quotes taken off

    entry = re.search(r'^\s*%s:\s*\[([^\]]*)\]' % re.escape(name),
                      read_project_file(WORKFLOW_PATH), re.MULTILINE)
    return [value.strip().strip('\'"') for value in entry.group(1).split(',')]


# A clock that only moves when a test moves it, so timings are exact.
class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds
        return self.now


def terminal_size(columns, lines):
    # build a terminal size for fit_to_terminal to measure against
    #
    # Args:
    #     columns: Characters across
    #     lines: Rows down
    #
    # Returns:
    #     os.terminal_size: The same type shutil.get_terminal_size returns

    return os.terminal_size((columns, lines))


@contextlib.contextmanager
def measuring(size):
    # tell every module that measures the terminal what the screen looks like
    #
    # main() measures it to decide whether there is anything to animate
    # over, fit_to_terminal measures it again to cap the maze, and the
    # game measures it once a frame to find a resize, so a run driven
    # end to end has to answer all three.
    #
    # Args:
    #     size: The terminal size all of them should see, or None for
    #         output that has been piped or redirected

    with mock.patch.object(py_maze.cli, 'terminal_size',
                           return_value=size), \
            mock.patch.object(py_maze.game, 'terminal_size',
                              return_value=size), \
            mock.patch.object(py_maze.rendering, 'terminal_size',
                              return_value=size):
        yield


def guide_answers(item=1):
    # every answer the guide can give, as the frame writes it over the
    # controls line
    #
    # They are read off a quest walked through its three states rather
    # than copied out of Quest.task, so a reworded answer is measured
    # here as the game will draw it. Copies were how the tables below
    # came to describe a 104 character sentence the game had stopped
    # saying
    #
    # Args:
    #     item: The item number the errand is about, which is what
    #         lengthens an answer: a two-digit number is a character
    #         more of it
    #
    # Returns:
    #     tuple: The answer about the box the item is in, the answer
    #     about the door that item opens, and the answer once every
    #     door is open

    quest = py_maze.Quest(boxes={(2, 1): item}, doors={(3, 2): item},
                          guide=(1, 1))
    box = py_maze.GUIDE_LINE % quest.task()

    quest.open_box((2, 1))
    door = py_maze.GUIDE_LINE % quest.task()

    quest.unlock((3, 2))

    return box, door, py_maze.GUIDE_LINE % quest.task()


def grid_from_strings(rows):
    # build a maze grid from a picture of the maze
    #
    # Args:
    #     rows: Sequence of equal-length strings, '*' for wall, ' ' for path
    #
    # Returns:
    #     2D list of booleans (True = wall, False = path)

    return [[char == '*' for char in row] for row in rows]


def find_open_cells(grid, x, y):
    # breadth-first flood fill from a starting position
    #
    # Args:
    #     grid: 2D list of booleans (True = wall, False = path)
    #     x: Starting column
    #     y: Starting row
    #
    # Returns:
    #     set: Every (x, y) reachable from the start without crossing a wall

    height = len(grid)
    width = len(grid[0])
    seen = {(x, y)}
    queue = collections.deque([(x, y)])

    while queue:
        current_x, current_y = queue.popleft()
        for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
            nx, ny = current_x + dx, current_y + dy
            if (0 <= nx < width and 0 <= ny < height and
                    not grid[ny][nx] and (nx, ny) not in seen):
                seen.add((nx, ny))
                queue.append((nx, ny))

    return seen


# the escape sequence a terminal sends for the up arrow, and the byte a
# Windows console sends ahead of an extended key, written once here
# rather than as an escape in every test that needs one
UP_ARROW = '\x1b[A'
ARROW_PREFIX = b'\xe0'


# Fake stdin used to drive the POSIX keyboard branch on any platform,
# modelling the whole stack a read goes through rather than the top of
# it. The real sys.stdin is a text wrapper over a buffered reader over a
# file descriptor, and asked for one character it does not read one: it
# reads a chunk, decodes the whole of it and keeps everything it was not
# asked for in userspace, where select() - which polls the descriptor -
# cannot see it. read() does that here and read_descriptor() is what
# os.read makes of the same input, so a reader that goes through the
# wrapper can be told from one that goes to the descriptor.
class FakeStdin:
    def __init__(self, keys, delivered=None):
        # Args:
        #     keys: The characters the terminal delivers, in order
        #     delivered: Characters one read of the descriptor answers
        #         with, defaulting to as many as were asked for. A
        #         terminal in raw mode hands over everything queued

        self.queued = keys
        self.buffered = ''
        self.delivered = delivered
        self.position = 0

    def fileno(self):
        return 0

    def waiting(self):
        # what select() is able to answer: the descriptor still holds
        # something. Whatever the wrapper read ahead is invisible to it
        return bool(self.queued)

    def take(self, count):
        chunk = self.queued[:count]
        self.queued = self.queued[count:]
        return chunk

    def read(self, count):
        # the text wrapper: a read the buffer cannot answer takes a
        # whole chunk off the descriptor and keeps the rest of it
        if not self.buffered:
            self.buffered = self.take(len(self.queued))

        chunk, self.buffered = self.buffered[:count], self.buffered[count:]
        self.position += len(chunk)
        return chunk

    def read_descriptor(self, count):
        # one os.read of the descriptor behind it, which answers with
        # what is there rather than with everything that was asked for
        if self.delivered is not None:
            count = min(count, self.delivered)

        chunk = self.take(count)
        self.position += len(chunk)
        return chunk.encode('utf-8')


# The os module py_maze.keys reads a descriptor through, answering out
# of a fake standard input rather than out of the process's own. Only
# the one call the key readers make is stood in for.
class FakeOs:
    def __init__(self, stdin):
        self.stdin = stdin

    def read(self, fd, count):
        return self.stdin.read_descriptor(count)


@contextlib.contextmanager
def standard_input(stdin):
    # put a fake standard input in place, descriptor and all
    #
    # Args:
    #     stdin: The FakeStdin the readers should see

    with mock.patch.object(sys, 'stdin', stdin), \
            mock.patch.object(py_maze.keys, 'os', FakeOs(stdin)):
        yield


# Fake termios module recording every terminal setting written back.
class FakeTermios:
    TCSADRAIN = 'tcsadrain'
    SETTINGS = 'saved-terminal-settings'

    # the real termios raises this when asked about a standard input
    # that is not a terminal
    class error(Exception):
        pass

    def __init__(self, terminal=True):
        # Args:
        #     terminal: False to stand in for a standard input that is
        #     a pipe or a file, which has no mode to read or set

        self.restored = []
        self.terminal = terminal

    def tcgetattr(self, fd):
        if not self.terminal:
            raise self.error("not a terminal")
        return self.SETTINGS

    def tcsetattr(self, fd, when, settings):
        self.restored.append((fd, when, settings))


# Stream recording each write on its own, for counting them.
class RecordingStream:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)
        return len(text)

    def flush(self):
        pass

    def getvalue(self):
        return ''.join(self.writes)


# A console on a code page that cannot carry every character, which
# raises rather than writing what it cannot encode.
class LegacyConsole(io.StringIO):
    encoding = 'cp437'

    def write(self, text):
        text.encode(self.encoding)
        return io.StringIO.write(self, text)


# Fake msvcrt module used to drive the Windows keyboard branch on any platform.
class FakeMsvcrt:
    def __init__(self, keys, idle_polls=0):
        # Args:
        #     keys: Bytes objects getch() hands back, in order
        #     idle_polls: How many times kbhit() reports "no key waiting"
        #     before the first key arrives

        self.keys = list(keys)
        self.idle_polls = idle_polls
        self.kbhit_calls = 0

    def kbhit(self):
        self.kbhit_calls += 1
        if self.idle_polls > 0:
            self.idle_polls -= 1
            return False
        return True

    def getch(self):
        return self.keys.pop(0)


# A stand-in for the time module the key readers poll against, so a
# deadline is reached by the test moving the clock rather than by the
# test waiting for it. Sleeping is what moves it, which is what a reader
# waiting for a key does between polls.
#
# A nap costs what the platform rounds it up to rather than what it asked
# for, so the clock it moves and the total it was asked for are two
# different numbers. A fake whose sleep is always exact cannot tell them
# apart, and a reader counting its deadline down by the request passes
# against one of them while overrunning the other.
class FakeTime:
    def __init__(self, granularity=1.0):
        # Args:
        #     granularity: What a nap really costs, as a multiple of what
        #         it was asked for. A timer rounds a sleep up to the
        #         resolution it keeps: a hundredth of a second measured
        #         0.0157 on Windows under Python 3.10, which is where
        #         1.6 comes from

        self.now = 0.0
        self.slept = []
        self.granularity = granularity

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += seconds * self.granularity


class TestMazeGenerator(unittest.TestCase):
    def test_grid_dimensions_include_walls(self):
        # a maze of W by H cells renders as W*2+1 by H*2+1 characters
        grid = py_maze.MazeGenerator(width=6, height=4).generate()

        self.assertEqual(len(grid), 4 * 2 + 1)
        for row in grid:
            self.assertEqual(len(row), 6 * 2 + 1)

    def test_default_dimensions(self):
        grid = py_maze.MazeGenerator().generate()

        self.assertEqual(len(grid), 11 * 2 + 1)
        self.assertEqual(len(grid[0]), 9 * 2 + 1)

    def test_entrance_and_exit_are_open(self):
        grid = py_maze.MazeGenerator(width=5, height=5).generate()

        self.assertFalse(grid[0][1], "entrance should be open at the top")
        self.assertFalse(grid[-1][-2], "exit should be open at the bottom")

    def test_border_is_sealed_apart_from_entrance_and_exit(self):
        grid = py_maze.MazeGenerator(width=5, height=5).generate()
        top, bottom = grid[0], grid[-1]

        self.assertTrue(all(cell for x, cell in enumerate(top) if x != 1))
        self.assertTrue(
            all(cell for x, cell in enumerate(bottom) if x != len(bottom) - 2))
        for row in grid:
            self.assertTrue(row[0], "left border should be walled")
            self.assertTrue(row[-1], "right border should be walled")

    def test_every_maze_is_solvable(self):
        # the entrance must reach the exit, for a spread of sizes and seeds
        for width, height in [(2, 2), (3, 7), (9, 11), (12, 4)]:
            for seed in range(5):
                random.seed(seed)
                grid = py_maze.MazeGenerator(width, height).generate()
                reachable = find_open_cells(grid, 1, 0)

                self.assertIn(
                    (width * 2 - 1, height * 2), reachable,
                    "no path from entrance to exit for %dx%d seed %d"
                    % (width, height, seed))

    def test_every_cell_is_carved(self):
        # recursive backtracking visits every cell, so no cell stays walled
        width, height = 6, 5
        grid = py_maze.MazeGenerator(width, height).generate()
        reachable = find_open_cells(grid, 1, 0)

        for cell_y in range(1, height * 2, 2):
            for cell_x in range(1, width * 2, 2):
                self.assertFalse(grid[cell_y][cell_x])
                self.assertIn((cell_x, cell_y), reachable)

    def test_to_string_matches_grid(self):
        generator = py_maze.MazeGenerator(width=2, height=2)
        generator.grid = grid_from_strings([
            "* ***",
            "*   *",
            "*** *",
            "*   *",
            "*** *",
        ])

        self.assertEqual(
            generator.to_string(),
            "* ***\n*   *\n*** *\n*   *\n*** *")


class TestMazeGame(unittest.TestCase):
    # a hand-built 2x2 cell maze with a single winding path
    MAZE = [
        "* ***",
        "*   *",
        "*** *",
        "*   *",
        "*** *",
    ]

    # the same single path walked as keypresses, for the tests that play
    # the maze through rather than moving the player themselves
    ROUTE = ['s', 'd', 'd', 's', 's', 's']

    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(self.MAZE))

    def test_start_position_is_the_entrance(self):
        self.assertEqual((self.game.player_x, self.game.player_y), (1, 0))

    def test_end_position_is_the_exit(self):
        self.assertEqual((self.game.end_x, self.game.end_y), (3, 4))

    def test_game_copies_the_grid(self):
        source = grid_from_strings(self.MAZE)
        game = py_maze.MazeGame(source)
        game.maze[1][1] = True

        self.assertFalse(source[1][1], "original grid should not be mutated")

    def test_move_into_open_space_succeeds(self):
        self.assertTrue(self.game.move_player(0, 1))
        self.assertEqual((self.game.player_x, self.game.player_y), (1, 1))

    def test_move_into_wall_is_blocked(self):
        self.game.move_player(0, 1)

        self.assertFalse(self.game.move_player(-1, 0))
        self.assertEqual((self.game.player_x, self.game.player_y), (1, 1))

    def test_move_outside_the_grid_is_blocked(self):
        self.assertFalse(self.game.move_player(0, -1))
        self.assertEqual((self.game.player_x, self.game.player_y), (1, 0))

    def test_win_requires_reaching_the_exit(self):
        self.assertFalse(self.game.check_win())

        # walk the only path from entrance to exit
        for dx, dy in [(0, 1), (1, 0), (1, 0), (0, 1), (0, 1), (0, 1)]:
            self.assertTrue(self.game.move_player(dx, dy))
            self.assertEqual(
                self.game.check_win(),
                (self.game.player_x, self.game.player_y) == (3, 4))

        self.assertTrue(self.game.check_win())

    def test_generated_maze_is_walkable_end_to_end(self):
        random.seed(7)
        grid = py_maze.MazeGenerator(4, 4).generate()
        game = py_maze.MazeGame(grid)
        reachable = find_open_cells(grid, game.player_x, game.player_y)

        self.assertIn((game.end_x, game.end_y), reachable)


class TestWindowsInput(unittest.TestCase):
    # the Windows branch is exercised directly so these tests run anywhere

    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def read_key(self, keys, idle_polls=0):
        # Returns:
        #     tuple: (key returned by the game, fake msvcrt, sleep mock)

        fake = FakeMsvcrt(keys, idle_polls)
        with mock.patch.object(py_maze.keys, 'msvcrt', fake, create=True), \
                mock.patch.object(time, 'sleep') as sleep:
            return self.game.get_key_windows(), fake, sleep

    def test_plain_key_is_lowercased(self):
        key, _, _ = self.read_key([b'W'])

        self.assertEqual(key, 'w')

    def test_extended_prefix_e0_maps_arrow_keys(self):
        for code, expected in [(b'H', 'up'), (b'P', 'down'),
                               (b'K', 'left'), (b'M', 'right')]:
            key, _, _ = self.read_key([b'\xe0', code])

            self.assertEqual(key, expected)

    def test_extended_prefix_00_maps_arrow_keys(self):
        # some keyboards and remote consoles send b'\x00' instead of b'\xe0'
        for code, expected in [(b'H', 'up'), (b'P', 'down'),
                               (b'K', 'left'), (b'M', 'right')]:
            key, _, _ = self.read_key([b'\x00', code])

            self.assertEqual(key, expected)

    def test_unmapped_extended_key_falls_back_to_its_character(self):
        key, _, _ = self.read_key([b'\xe0', b'S'])

        self.assertEqual(key, 's')

    def test_idle_polling_sleeps_instead_of_spinning(self):
        key, fake, sleep = self.read_key([b'q'], idle_polls=3)

        self.assertEqual(key, 'q')
        self.assertEqual(sleep.call_count, 3)
        self.assertEqual(fake.kbhit_calls, 4)
        sleep.assert_called_with(py_maze.KEY_POLL_INTERVAL)

    def test_ready_key_does_not_sleep(self):
        _, _, sleep = self.read_key([b'a'])

        self.assertEqual(sleep.call_count, 0)

    def test_ctrl_c_raises_a_keyboard_interrupt(self):
        # getch() swallows Ctrl+C instead of signalling, so the game has
        # to turn the byte back into an interrupt
        with self.assertRaises(KeyboardInterrupt):
            self.read_key([py_maze.WINDOWS_INTERRUPT_KEY])


class TestPosixInput(unittest.TestCase):
    # the POSIX branch is exercised directly so these tests run anywhere

    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))
        self.termios = FakeTermios()

    def read_key(self, keys):
        # Args:
        #     keys: The characters the fake terminal delivers
        #
        # Returns:
        #     tuple: (key returned by the game, fake tty module)

        tty = mock.Mock()
        with mock.patch.object(py_maze.keys, 'termios', self.termios, create=True), \
                mock.patch.object(py_maze.keys, 'tty', tty, create=True), \
                standard_input(FakeStdin(keys)):
            return self.game.get_key_posix(), tty

    def test_plain_key_is_lowercased(self):
        key, _ = self.read_key('W')

        self.assertEqual(key, 'w')

    def test_escape_sequences_map_arrow_keys(self):
        for sequence, expected in [('\x1b[A', 'up'), ('\x1b[B', 'down'),
                                   ('\x1b[D', 'left'), ('\x1b[C', 'right')]:
            key, _ = self.read_key(sequence)

            self.assertEqual(key, expected)

    def test_raw_mode_is_entered_and_left(self):
        _, tty = self.read_key('a')

        tty.setraw.assert_called_once()
        self.assertEqual(
            self.termios.restored,
            [(0, FakeTermios.TCSADRAIN, FakeTermios.SETTINGS)])

    def test_ctrl_c_raises_a_keyboard_interrupt(self):
        # raw mode disables the interrupt signal, so Ctrl+C arrives as a
        # byte that the game has to raise on itself
        with self.assertRaises(KeyboardInterrupt):
            self.read_key(py_maze.INTERRUPT_KEY)

    def test_terminal_is_restored_before_the_interrupt_escapes(self):
        # a traceback over a terminal still in raw mode is what this fixes
        with self.assertRaises(KeyboardInterrupt):
            self.read_key(py_maze.INTERRUPT_KEY)

        self.assertEqual(
            self.termios.restored,
            [(0, FakeTermios.TCSADRAIN, FakeTermios.SETTINGS)])


class TestTimedKeyReader(unittest.TestCase):
    def test_the_platform_decides_which_reader_the_wait_goes_to(self):
        for platform, name in (('win32', 'read_key_timed_windows'),
                               ('linux', 'read_key_timed_posix'),
                               ('darwin', 'read_key_timed_posix')):
            with mock.patch.object(sys, 'platform', platform), \
                    mock.patch.object(py_maze.keys, name,
                                      return_value='w') as reader:
                self.assertEqual(py_maze.read_key_timed(0.25), 'w')

            reader.assert_called_once_with(0.25)

    def test_no_deadline_reaches_the_same_two_readers(self):
        # None is public: read_key_timed is exported and named on the
        # library page, and the game passes None to mean "however long
        # it takes" everywhere else
        for platform, name in (('win32', 'read_key_timed_windows'),
                               ('linux', 'read_key_timed_posix')):
            with mock.patch.object(sys, 'platform', platform), \
                    mock.patch.object(py_maze.keys, name,
                                      return_value='w') as reader:
                self.assertEqual(py_maze.read_key_timed(None), 'w')

            reader.assert_called_once_with(None)


class TestWindowsTimedInput(unittest.TestCase):
    # the Windows branch is exercised directly so these tests run
    # anywhere, and the clock is a fake so the deadline is reached by
    # the test moving it rather than by the test waiting for it

    # what a nap really costs on Windows, as a multiple of what it was
    # asked for, so the reader is driven against a clock that behaves
    # the way the platform's does
    GRANULARITY = 1.6

    def read_key(self, keys, idle_polls=0, timeout=0.05, granularity=1.0):
        # Returns:
        #     tuple: (key returned, the clock the wait was slept away on)

        fake = FakeMsvcrt(keys, idle_polls)
        clock = FakeTime(granularity)
        with mock.patch.object(py_maze.keys, 'msvcrt', fake, create=True), \
                mock.patch.object(py_maze.keys, 'time', clock):
            return py_maze.read_key_timed_windows(timeout), clock

    def test_a_key_already_waiting_is_read_without_a_wait(self):
        key, clock = self.read_key([b'W'])

        self.assertEqual(key, 'w')
        self.assertEqual(clock.slept, [])

    def test_a_key_that_arrives_during_the_wait_is_read(self):
        key, clock = self.read_key([b'q'], idle_polls=2)

        self.assertEqual(key, 'q')
        self.assertEqual(clock.slept, [py_maze.KEY_POLL_INTERVAL] * 2)

    def test_an_arrow_key_still_arrives_as_the_two_bytes_it_is(self):
        key, _ = self.read_key([b'\xe0', b'H'], idle_polls=1)

        self.assertEqual(key, 'up')

    def test_a_wait_that_runs_out_reads_no_key_at_all(self):
        # None is what tells the game loop nobody pressed anything, and
        # it is not something the loop can mistake for a key
        key, _ = self.read_key([b'q'], idle_polls=100)

        self.assertIsNone(key)

    def test_no_poll_of_the_wait_overruns_the_deadline(self):
        # a whole poll interval past the deadline is an interval the
        # clock on the status line is late by
        for timeout in (0.05, 0.025, 0.003):
            _, clock = self.read_key([b'q'], idle_polls=100, timeout=timeout)

            self.assertAlmostEqual(sum(clock.slept), timeout)
            self.assertLessEqual(max(clock.slept), py_maze.KEY_POLL_INTERVAL)

    def test_a_wait_ends_on_its_deadline_when_a_nap_costs_more(self):
        # the deadline is measured against the clock rather than counted
        # down by what each nap asked for, so a nap that costs half as
        # long again as it was charged does not make the wait half as
        # long again. Counted down, a twentieth of a second ran to 0.08
        for timeout in (0.05, 0.025, 0.003):
            _, clock = self.read_key([b'q'], idle_polls=100, timeout=timeout,
                                     granularity=self.GRANULARITY)

            self.assertGreaterEqual(clock.now, timeout)
            self.assertLess(clock.now - timeout, py_maze.KEY_POLL_INTERVAL,
                            'a wait of %s overran its deadline' % timeout)

    def test_the_chase_interval_is_waited_for_what_it_says_it_is(self):
        # the fastest preset moves six cells a second, so the loop asks
        # for a sixth of one and draws on it. Counted down by what it
        # asked for, that wait cost 0.265 on a real console and the
        # chaser covered two cells a redraw for most of its moves
        interval = 1.0 / py_maze.CHASE_SPEEDS[py_maze.MAX_CHASE_SPEED]
        _, clock = self.read_key([b'q'], idle_polls=100, timeout=interval,
                                 granularity=self.GRANULARITY)

        self.assertLess(clock.now - interval, py_maze.KEY_POLL_INTERVAL)

    def test_a_nap_that_costs_what_it_asked_for_waits_what_it_always_did(self):
        # a platform whose sleep is exact is not made to wait any longer
        # for the deadline being measured rather than counted
        _, clock = self.read_key([b'q'], idle_polls=100, timeout=0.05)

        self.assertAlmostEqual(clock.now, 0.05)
        self.assertAlmostEqual(sum(clock.slept), 0.05)

    def test_a_deadline_shorter_than_a_poll_sleeps_only_that_long(self):
        _, clock = self.read_key([b'q'], idle_polls=100, timeout=0.003)

        self.assertEqual(clock.slept, [0.003])

    def test_ctrl_c_pressed_during_the_wait_still_raises(self):
        with self.assertRaises(KeyboardInterrupt):
            self.read_key([py_maze.WINDOWS_INTERRUPT_KEY], idle_polls=1)

    def test_no_deadline_waits_however_long_it_takes(self):
        # counting down from None raised a TypeError comparing it
        # against 0, so the one call the POSIX branch answered was the
        # one this branch could not be given at all
        key, clock = self.read_key([b'q'], idle_polls=3, timeout=None)

        self.assertEqual(key, 'q')
        self.assertEqual(clock.slept, [py_maze.KEY_POLL_INTERVAL] * 3)

    def test_no_deadline_still_reads_an_arrow_key_whole(self):
        key, _ = self.read_key([ARROW_PREFIX, b'H'], idle_polls=1,
                               timeout=None)

        self.assertEqual(key, 'up')


class TestPosixTimedInput(unittest.TestCase):
    # the POSIX branch is exercised directly so these tests run anywhere

    def setUp(self):
        self.termios = FakeTermios()

    def read_key(self, keys, ready=True, timeout=0.05, failing=None):
        # Args:
        #     keys: The characters the fake terminal delivers
        #     ready: Whether the wait reports something to read
        #     timeout: What the caller is willing to wait
        #     failing: An exception the wait raises rather than answering
        #
        # Returns:
        #     tuple: (key returned, what the wait was asked for, the fake
        #     tty module, whether raw mode was on while it waited)

        waits = []
        raw = []
        tty = mock.Mock()

        def wait(readers, writers, errors, seconds):
            waits.append(seconds)
            raw.append(bool(tty.setraw.called))
            if failing is not None:
                raise failing
            return ([readers[0]] if ready else [], [], [])

        select = mock.Mock()
        select.select = wait
        with mock.patch.object(py_maze.keys, 'termios', self.termios,
                               create=True), \
                mock.patch.object(py_maze.keys, 'tty', tty, create=True), \
                mock.patch.object(py_maze.keys, 'select', select,
                                  create=True), \
                standard_input(FakeStdin(keys)):
            return py_maze.read_key_timed_posix(timeout), waits, tty, raw

    def test_a_key_waiting_is_read_and_lowercased(self):
        key, waits, _, _ = self.read_key('W')

        self.assertEqual(key, 'w')
        self.assertEqual(waits, [0.05])

    def test_escape_sequences_still_map_arrow_keys(self):
        for sequence, expected in (('\x1b[A', 'up'), ('\x1b[B', 'down'),
                                   ('\x1b[D', 'left'), ('\x1b[C', 'right')):
            key, _, _, _ = self.read_key(sequence)

            self.assertEqual(key, expected)

    def test_a_wait_that_runs_out_reads_no_key_at_all(self):
        key, _, _, _ = self.read_key('W', ready=False)

        self.assertIsNone(key)

    def test_the_wait_happens_with_the_terminal_already_in_raw_mode(self):
        # a terminal in its usual mode holds the line back until Enter is
        # pressed, so waiting on standard input before raw mode was
        # entered would report nothing waiting until Enter was pressed too
        _, _, _, raw = self.read_key('W')

        self.assertEqual(raw, [True])

    def test_raw_mode_is_left_even_when_nothing_was_pressed(self):
        # a terminal left raw is a terminal the shell inherits raw
        self.read_key('W', ready=False)

        self.assertEqual(
            self.termios.restored,
            [(0, FakeTermios.TCSADRAIN, FakeTermios.SETTINGS)])

    def test_ctrl_c_pressed_during_the_wait_still_raises(self):
        with self.assertRaises(KeyboardInterrupt):
            self.read_key(py_maze.INTERRUPT_KEY)

    def test_standard_input_that_cannot_be_waited_on_is_read_anyway(self):
        # a pipe or a file behind standard input has nothing to wait on,
        # and answering "nothing pressed" for one would spin the loop
        key, _, _, _ = self.read_key('W', failing=OSError('not selectable'))

        self.assertEqual(key, 'w')

    def test_no_deadline_is_handed_on_as_no_deadline(self):
        # select() given None waits however long it takes, which is what
        # the Windows branch was taught to mean by it as well
        key, waits, _, _ = self.read_key('W', timeout=None)

        self.assertEqual(key, 'w')
        self.assertEqual(waits, [None])


class TestStdinReader(unittest.TestCase):
    # what the POSIX readers take their characters off, which decides
    # whether anything can be left where a wait would never find it

    def test_standard_input_with_a_descriptor_is_read_through_it(self):
        stdin = FakeStdin('ab')
        with standard_input(stdin):
            read = py_maze.keys.stdin_reader()

            self.assertEqual(read(1), 'a')

        # nothing was buffered anywhere, so the rest is still on the
        # descriptor, which is the thing a timed read waits on
        self.assertEqual(stdin.queued, 'b')

    def test_standard_input_with_no_descriptor_is_read_as_it_was(self):
        # a StringIO standing in for standard input buffers nothing of
        # its own and has no descriptor to go to instead
        with mock.patch.object(sys, 'stdin', io.StringIO('ab')):
            read = py_maze.keys.stdin_reader()

            self.assertEqual(read(1), 'a')

    def test_a_read_is_filled_from_more_than_one_go_at_the_descriptor(self):
        # os.read answers with what is there rather than with what was
        # asked for, and an arrow key is three characters
        stdin = FakeStdin(UP_ARROW[1:], delivered=1)
        with standard_input(stdin):
            self.assertEqual(py_maze.keys.stdin_reader()(2), UP_ARROW[1:])

    def test_a_read_that_runs_out_of_input_answers_short(self):
        # end of input rather than a read that never returns
        stdin = FakeStdin('a')
        with standard_input(stdin):
            self.assertEqual(py_maze.keys.stdin_reader()(2), 'a')


class TestPosixKeysTypedInsideOneTick(unittest.TestCase):
    # a terminal in raw mode hands over every byte queued in a single
    # read, so two keys typed inside a quarter of a second arrive
    # together. The wait is select() on the descriptor and the read used
    # to go through the text wrapper over it, which keeps what it was
    # not asked for where select() cannot see it: the second key was
    # held, the loop ticked on drawing a clock over it, and every press
    # after it played the key before it for the rest of the run

    def read_keys(self, typed, reads):
        # Args:
        #     typed: The characters the terminal delivers at once
        #     reads: How many timed reads the loop makes
        #
        # Returns:
        #     list: What each of those reads answered, in order

        stdin = FakeStdin(typed)

        def wait(readers, writers, errors, seconds):
            # select() polls the descriptor, and knows nothing about
            # anything a wrapper above it has already taken off
            return ([readers[0]] if stdin.waiting() else [], [], [])

        select = mock.Mock()
        select.select = wait
        with mock.patch.object(py_maze.keys, 'termios', FakeTermios(),
                               create=True), \
                mock.patch.object(py_maze.keys, 'tty', mock.Mock(),
                                  create=True), \
                mock.patch.object(py_maze.keys, 'select', select,
                                  create=True), \
                standard_input(stdin):
            return [py_maze.read_key_timed_posix(0.25) for _ in range(reads)]

    def test_two_keys_typed_inside_one_tick_are_both_read(self):
        self.assertEqual(self.read_keys('ds', 2), ['d', 's'])

    def test_a_held_key_repeating_is_read_press_by_press(self):
        self.assertEqual(self.read_keys('ssss', 4), ['s', 's', 's', 's'])

    def test_the_tick_after_the_last_key_reads_nothing_at_all(self):
        self.assertEqual(self.read_keys('d', 2), ['d', None])

    def test_an_arrow_key_arriving_beside_another_is_still_an_arrow(self):
        self.assertEqual(self.read_keys(UP_ARROW + 'w', 2), ['up', 'w'])

    def test_a_whole_route_typed_at_once_is_read_in_order(self):
        self.assertEqual(self.read_keys('dsad', 4), ['d', 's', 'a', 'd'])


class TestPromptResponse(unittest.TestCase):
    # the "would you like to play" prompt takes one keypress, and the
    # POSIX branch is exercised directly so these tests run anywhere

    def respond(self, keys, terminal=True):
        # Args:
        #     keys: The characters the fake terminal delivers
        #     terminal: False to stand in for an answer piped in
        #
        # Returns:
        #     tuple: (the answer, fake tty, fake termios, fake stdin)

        tty = mock.Mock()
        termios = FakeTermios(terminal=terminal)
        stdin = FakeStdin(keys)
        with mock.patch.object(sys, 'platform', 'linux'), \
                mock.patch.object(py_maze.keys, 'termios', termios,
                                  create=True), \
                mock.patch.object(py_maze.keys, 'tty', tty, create=True), \
                standard_input(stdin):
            return py_maze.read_response(), tty, termios, stdin

    def respond_on_windows(self, keys):
        # Returns:
        #     str: The answer read from the console

        with mock.patch.object(sys, 'platform', 'win32'), \
                mock.patch.object(py_maze.keys, 'msvcrt', FakeMsvcrt(keys),
                                  create=True):
            return py_maze.read_response()

    def test_the_answer_is_a_single_keypress(self):
        # the fault: without raw mode the read waited for Enter and left
        # the rest of the line in the buffer for whatever read next
        answer, _, _, stdin = self.respond('yes\n')

        self.assertEqual(answer, 'y')
        self.assertEqual(stdin.position, 1,
                         "only the one keypress should be taken")

    def test_the_terminal_is_put_in_raw_mode_and_put_back(self):
        _, tty, termios, _ = self.respond('y')

        tty.setraw.assert_called_once()
        self.assertEqual(termios.restored,
                         [(0, FakeTermios.TCSADRAIN, FakeTermios.SETTINGS)])

    def test_an_uppercase_answer_is_lowercased(self):
        answer, _, _, _ = self.respond('Y')

        self.assertEqual(answer, 'y')

    def test_ctrl_c_at_the_prompt_raises_a_keyboard_interrupt(self):
        # raw mode disables the interrupt signal, so Ctrl+C arrives as a
        # character and has to be raised on its own
        with self.assertRaises(KeyboardInterrupt):
            self.respond(py_maze.INTERRUPT_KEY)

    def test_the_terminal_is_restored_before_the_interrupt_escapes(self):
        termios = FakeTermios()
        tty = mock.Mock()
        with mock.patch.object(sys, 'platform', 'linux'), \
                mock.patch.object(py_maze.keys, 'termios', termios,
                                  create=True), \
                mock.patch.object(py_maze.keys, 'tty', tty, create=True), \
                standard_input(FakeStdin(py_maze.INTERRUPT_KEY)):
            with self.assertRaises(KeyboardInterrupt):
                py_maze.read_response()

        self.assertEqual(termios.restored,
                         [(0, FakeTermios.TCSADRAIN, FakeTermios.SETTINGS)])

    def test_an_answer_piped_in_needs_no_raw_mode(self):
        # a pipe has no terminal mode to read, which must not be an error
        answer, tty, termios, _ = self.respond('y\n', terminal=False)

        self.assertEqual(answer, 'y')
        self.assertEqual(tty.setraw.call_count, 0)
        self.assertEqual(termios.restored, [])

    def test_windows_reads_the_answer_from_the_console(self):
        self.assertEqual(self.respond_on_windows([b'Y']), 'y')

    def test_ctrl_c_on_windows_raises_a_keyboard_interrupt(self):
        # getch() hands Ctrl+C over as a byte rather than raising
        with self.assertRaises(KeyboardInterrupt):
            self.respond_on_windows([py_maze.WINDOWS_INTERRUPT_KEY])


class TestInterruptedGame(unittest.TestCase):
    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def play(self, keys):
        # run the game loop against a scripted sequence of keypresses
        #
        # Args:
        #     keys: Values get_key() returns, or exceptions it raises
        #
        # Returns:
        #     str: Everything the game printed

        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(self.game, 'get_key', side_effect=keys), \
                contextlib.redirect_stdout(stdout):
            self.game.play()

        return stdout.getvalue()

    def test_interrupt_ends_the_game_with_a_goodbye(self):
        output = self.play([KeyboardInterrupt])

        self.assertIn(py_maze.GOODBYE_MESSAGE, output)

    def test_interrupt_mid_game_is_not_a_traceback(self):
        # walk a step first, so the interrupt lands after a real move
        output = self.play(['s', KeyboardInterrupt])

        self.assertIn(py_maze.GOODBYE_MESSAGE, output)
        self.assertEqual((self.game.player_x, self.game.player_y), (1, 1))

    def test_interrupt_on_the_win_screen_is_handled(self):
        # the last get_key() waits for a keypress after the win banner
        moves = ['s', 'd', 'd', 's', 's', 's', KeyboardInterrupt]
        output = self.play(moves)

        self.assertIn('Congratulations', output)
        self.assertIn(py_maze.GOODBYE_MESSAGE, output)

    def test_a_redirected_run_prints_the_win_screen_once(self):
        # a run with nothing to draw on by row has no frame to cut, so
        # the summary the win screen printed is already on the screen
        # and is left where it is: only the goodbye goes out under it.
        #
        # The lines are counted rather than merely found. Writing the
        # summary back as well - which is what an ending printed under a
        # cut frame does, and the one line of `print_ending` that tells
        # the two apart - would read as the maze having been won twice,
        # and a `py_maze > run.log` is where a player meets it
        output = self.play(TestMazeGame.ROUTE + [KeyboardInterrupt])
        lines = output.split('\n')

        # the banner is chosen against the stream it is printed to, and
        # a redirected one takes the glyphs wherever its encoding does,
        # so it is asked the same question the run asked
        ending = self.game.ending(py_maze.win_banner(io.StringIO()),
                                  py_maze.EXIT_PROMPT)

        for line in filter(None, ending):
            self.assertEqual(lines.count(line), 1,
                             '%r printed %d times' % (line,
                                                      lines.count(line)))

        self.assertEqual(lines.count(py_maze.GOODBYE_MESSAGE), 1)
        self.assertGreater(lines.index(py_maze.GOODBYE_MESSAGE),
                           lines.index(ending[-1]))

    def test_quitting_still_thanks_the_player(self):
        output = self.play(['q'])

        self.assertIn('Thanks for playing', output)
        self.assertNotIn(py_maze.GOODBYE_MESSAGE, output)


class TestFitDimension(unittest.TestCase):
    def test_a_size_that_fits_is_left_alone(self):
        # 9 cells draw as 19 characters, so 80 is plenty
        self.assertEqual(
            py_maze.fit_dimension(9, 80, 'width', 'columns'), (9, None))

    def test_the_exact_fit_is_not_capped(self):
        # 9 cells need exactly 19 characters
        self.assertEqual(
            py_maze.fit_dimension(9, 19, 'width', 'columns'), (9, None))

    def test_an_oversized_maze_is_capped(self):
        cells, warning = py_maze.fit_dimension(40, 41, 'width', 'columns')

        self.assertEqual(cells, 20)
        self.assertIn('--width 40', warning)
        self.assertIn('needs 81 columns', warning)
        self.assertIn('using 20', warning)

    def test_capping_never_goes_below_the_minimum(self):
        # a terminal this narrow cannot hold even a 2 cell maze, so the
        # request is kept as asked and the warning says it will not fit
        cells, warning = py_maze.fit_dimension(6, 3, 'width', 'columns')

        self.assertEqual(cells, 6)
        self.assertIn('will not fit', warning)

    def test_a_negative_allowance_warns_instead_of_capping(self):
        # a terminal shorter than the lines drawn around the maze
        cells, warning = py_maze.fit_dimension(5, -1, 'height', 'rows')

        self.assertEqual(cells, 5)
        self.assertIn('will not fit', warning)


class TestFitToTerminal(unittest.TestCase):
    def fit(self, width, height, columns, lines, controls=None, status=None):
        # Returns:
        #     tuple: (fitted width, fitted height, warning text)

        stream = io.StringIO()
        fitted = py_maze.fit_to_terminal(
            width, height, size=terminal_size(columns, lines), stream=stream,
            controls=controls, status=status)

        return fitted[0], fitted[1], stream.getvalue()

    def test_a_maze_that_fits_is_untouched_and_silent(self):
        width, height, warnings = self.fit(9, 11, 120, 40)

        self.assertEqual((width, height), (9, 11))
        self.assertEqual(warnings, '')

    def test_width_is_capped_to_the_columns(self):
        width, height, warnings = self.fit(60, 4, 41, 40)

        self.assertEqual((width, height), (20, 4))
        self.assertIn('--width 60', warnings)
        self.assertNotIn('--height', warnings)

    def test_height_allows_for_the_lines_around_the_maze(self):
        # 40 rows less the 5 the render spends on markers, the status
        # line and the controls leaves 35, which holds 17 cells
        width, height, warnings = self.fit(5, 30, 120, 40)

        self.assertEqual((width, height), (5, 17))
        self.assertIn('--height 30', warnings)
        self.assertIn('only 35 are available', warnings)

    def test_the_overhead_matches_the_lines_the_render_prints(self):
        # the cap is only right while it counts every line render() puts
        # around the maze itself
        game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))
        stdout = io.StringIO()
        with mock.patch.object(game, 'clear_screen'), \
                contextlib.redirect_stdout(stdout):
            game.render()

        printed = len(stdout.getvalue().splitlines())
        self.assertEqual(printed - len(TestMazeGame.MAZE),
                         py_maze.RENDER_ROW_OVERHEAD)

    def test_both_dimensions_can_be_capped_at_once(self):
        width, height, warnings = self.fit(60, 60, 41, 40)

        self.assertEqual((width, height), (20, 17))
        self.assertIn('--width 60', warnings)
        self.assertIn('--height 60', warnings)

    def test_a_redirected_stream_is_not_measured(self):
        # piping the maze to a file means there is no terminal to fit
        with mock.patch.object(py_maze.rendering, 'terminal_size',
                               return_value=None):
            self.assertEqual(py_maze.fit_to_terminal(500, 500), (500, 500))

    def test_a_wrapped_controls_line_is_a_row_the_maze_does_not_get(self):
        # the whole point of handing the line over. The reserve is five
        # lines, and on a console narrower than the controls line those
        # five lines stand six rows tall: a maze carved against the
        # line count is a row too tall for the console it was carved
        # for, with no resize anywhere in it
        narrow = len(py_maze.CONTROLS_LINE) - 1
        counted = self.fit(5, 30, narrow, 40, py_maze.CONTROLS_LINE)
        assumed = self.fit(5, 30, narrow, 40)

        self.assertEqual(counted[1], assumed[1] - 1)
        self.assertIn('only 34 are available', counted[2])

    def test_a_controls_line_that_fits_reserves_what_it_always_did(self):
        # the line is one row where it fits a row, so every console the
        # maze was carved for before is carved for exactly as it was
        wide = len(py_maze.QUEST_CONTROLS_LINE)

        self.assertEqual(self.fit(5, 30, wide, 40, py_maze.CONTROLS_LINE),
                         self.fit(5, 30, wide, 40))
        self.assertEqual(
            self.fit(5, 30, wide, 40, py_maze.QUEST_CONTROLS_LINE),
            self.fit(5, 30, wide, 40))

    def test_the_mode_decides_how_much_is_reserved(self):
        # the quest line is the longer of the two, so there are widths
        # where a quest gives up a row of maze and a plain game does
        # not. fit_to_terminal takes no mode, so the line is what the
        # caller hands it and py_maze.mode_controls is what answers for
        # the mode
        between = len(py_maze.QUEST_CONTROLS_LINE) - 1
        self.assertGreater(between, len(py_maze.CONTROLS_LINE))

        plain = self.fit(5, 30, between, 40,
                         py_maze.mode_controls(py_maze.PLAIN_MODE))
        quest = self.fit(5, 30, between, 40,
                         py_maze.mode_controls(py_maze.QUEST_MODE))

        self.assertEqual(quest[1], plain[1] - 1)

    def test_a_wrapped_status_line_is_a_row_the_maze_does_not_get(self):
        # the defect Wrapped Foot 3 names. The status line was ruled
        # out of the reserve on a figure for the quest tally alone, and
        # status_line puts a collectible tally beside it, so a quest
        # with pickups in it draws 47 characters and wraps every
        # console under 48 columns
        status = py_maze.mode_status(py_maze.QUEST_MODE, collectibles=9,
                                     quest_stages=3)
        self.assertEqual(len(status), 47)

        counted = self.fit(5, 30, 40, 40, status=status)
        assumed = self.fit(5, 30, 40, 40)

        self.assertEqual(counted[1], assumed[1] - 1)
        self.assertIn('only 34 are available', counted[2])
        self.assertIn('only 35 are available', assumed[2])

    def test_a_status_line_that_fits_reserves_what_it_always_did(self):
        # every console the maze was carved for before is carved for
        # exactly as it was
        status = py_maze.mode_status(py_maze.QUEST_MODE, collectibles=9,
                                     quest_stages=3)

        self.assertEqual(self.fit(5, 30, len(status), 40, status=status),
                         self.fit(5, 30, len(status), 40))

    def test_both_lines_of_the_foot_are_counted_rather_than_one(self):
        # a console too narrow for each of them gives up a row for
        # each. The rows are what this asserts rather than the cells:
        # fit_dimension halves the rows it is left, so two rows fewer
        # is not always two cells fewer
        status = py_maze.mode_status(py_maze.QUEST_MODE, collectibles=9,
                                     quest_stages=3)
        narrow = min(len(py_maze.CONTROLS_LINE), len(status)) - 1

        for reserved, lines in (('35', ()),
                                ('34', (py_maze.CONTROLS_LINE, None)),
                                ('34', (None, status)),
                                ('33', (py_maze.CONTROLS_LINE, status))):
            with self.subTest(lines=lines):
                self.assertIn(
                    'only %s are available' % reserved,
                    self.fit(5, 30, narrow, 40, *lines)[2])

    def test_a_maze_carved_for_a_console_is_one_it_can_show_whole(self):
        # the defect Wrapped Foot 2 names and Wrapped Foot 3 reopened,
        # asserted end to end: carve a maze for a console, build the
        # frame a play screen would draw on it, and the frame has to
        # stand no taller than the console - so fit_frame has nothing
        # to cut and the player sees the whole maze without resizing
        # anything.
        #
        # The tally carries both of its counts, which is the shape
        # Wrapped Foot 3 came back on: a status line holding the quest
        # tally alone is 31 characters and never reached a console the
        # maze was carved for. The widths run down to 20, which is
        # where the overflow was two rows rather than one
        for columns in range(20, 101):
            for mode in sorted(py_maze.MODES):
                for rows in (18, 24, 40):
                    size = terminal_size(columns, rows)
                    controls = py_maze.mode_controls(mode)
                    status = py_maze.mode_status(mode, collectibles=9,
                                                 quest_stages=3)
                    stream = io.StringIO()
                    width, height = py_maze.fit_to_terminal(
                        9, 11, size=size, stream=stream, controls=controls,
                        status=status)

                    frame = (['start'] +
                             py_maze.maze_lines(py_maze.MazeGenerator(
                                 width, height, seed=2024).generate()) +
                             ['end', status, '', controls])

                    with self.subTest(columns=columns, mode=mode, rows=rows):
                        self.assertLessEqual(
                            py_maze.frame_height(frame, size), rows,
                            'the frame is taller than the console it was '
                            'carved for')

    def test_the_tally_the_maze_is_carved_against_holds_both_counts(self):
        # the figure the status line was ruled out on was the quest
        # tally alone, so the line this reserves for has to be the one
        # a play screen will actually draw
        status = py_maze.mode_status(py_maze.QUEST_MODE, collectibles=9,
                                     quest_stages=3)

        self.assertIn('collected 0/9', status)
        self.assertIn('items 0/3', status)


class TestTerminalSize(unittest.TestCase):
    def stdout_with_descriptor(self):
        # a stand-in for sys.stdout that os.isatty can be asked about,
        # whatever the test runner has done with the real one
        stdout = mock.Mock()
        stdout.fileno.return_value = 1
        return mock.patch.object(sys, 'stdout', stdout)

    def test_a_terminal_is_measured(self):
        size = terminal_size(100, 30)
        with self.stdout_with_descriptor(), \
                mock.patch.object(os, 'isatty', return_value=True), \
                mock.patch.object(shutil, 'get_terminal_size',
                                  return_value=size):
            self.assertEqual(py_maze.terminal_size(), size)

    def test_a_redirected_stream_has_no_size(self):
        with self.stdout_with_descriptor(), \
                mock.patch.object(os, 'isatty', return_value=False):
            self.assertIsNone(py_maze.terminal_size())

    def test_a_stream_without_a_descriptor_has_no_size(self):
        # io.StringIO raises when asked for a file descriptor
        with mock.patch.object(sys, 'stdout', io.StringIO()):
            self.assertIsNone(py_maze.terminal_size())


class TestAnsiEnabled(unittest.TestCase):
    def ask(self, stream, isatty=True, platform='linux', term=None):
        # Returns:
        #     bool: Whether escapes written to the stream are honoured

        environment = {} if term is None else {'TERM': term}
        with mock.patch.object(os, 'isatty', return_value=isatty), \
                mock.patch.object(sys, 'platform', platform), \
                mock.patch.dict(os.environ, environment, clear=True):
            return py_maze.ansi_enabled(stream)

    def a_stream(self):
        # a stand-in for a stream os.isatty can be asked about
        stream = mock.Mock()
        stream.fileno.return_value = 1
        return stream

    def test_a_terminal_honours_escape_sequences(self):
        self.assertTrue(self.ask(self.a_stream()))

    def test_a_redirected_stream_does_not(self):
        # an escape written to a file is a character in the file
        self.assertFalse(self.ask(self.a_stream(), isatty=False))

    def test_a_stream_without_a_descriptor_does_not(self):
        self.assertFalse(self.ask(io.StringIO()))

    def test_a_terminal_that_calls_itself_dumb_is_believed(self):
        self.assertFalse(self.ask(self.a_stream(), term='dumb'))

    def test_a_named_terminal_is_taken_at_its_word(self):
        self.assertTrue(self.ask(self.a_stream(), term='xterm-256color'))

    def test_a_windows_console_is_asked_for_its_mode(self):
        for enabled in (True, False):
            with mock.patch.object(py_maze.rendering, 'enable_windows_ansi',
                                   return_value=enabled):
                self.assertEqual(
                    self.ask(self.a_stream(), platform='win32'), enabled)

    def test_standard_output_is_the_default_stream(self):
        with mock.patch.object(sys, 'stdout', io.StringIO()):
            self.assertFalse(py_maze.ansi_enabled())


class TestWindowsConsoleMode(unittest.TestCase):
    def test_a_console_mode_that_cannot_be_read_is_not_honoured(self):
        # no ctypes means no way to switch virtual terminal processing
        # on, so the escapes would be printed rather than read
        with mock.patch.object(py_maze.rendering, '_windows_ansi', None), \
                mock.patch.dict(sys.modules, {'ctypes': None}):
            self.assertFalse(py_maze.rendering.enable_windows_ansi())

    def test_the_console_mode_is_only_asked_for_once(self):
        # the mode is set for the whole process, so a frame does not pay
        # for the question every time it is drawn
        with mock.patch.object(py_maze.rendering, '_windows_ansi', True), \
                mock.patch.dict(sys.modules, {'ctypes': None}):
            self.assertTrue(py_maze.rendering.enable_windows_ansi())


class TestClearScreen(unittest.TestCase):
    def clear(self, honoured):
        # Returns:
        #     tuple: (what was written to the stream, the patched
        #     os.system the shell would have been spawned through)

        stream = io.StringIO()
        with mock.patch.object(py_maze.rendering, 'ansi_enabled',
                               return_value=honoured), \
                mock.patch.object(os, 'system') as system:
            py_maze.clear_screen(stream)

        return stream.getvalue(), system

    def test_a_terminal_is_cleared_with_an_escape_sequence(self):
        written, system = self.clear(honoured=True)

        self.assertEqual(written, py_maze.ANSI_CLEAR)
        self.assertEqual(system.call_count, 0, "no shell should be spawned")

    def test_a_terminal_that_prints_escapes_is_cleared_by_the_shell(self):
        written, system = self.clear(honoured=False)

        self.assertEqual(written, '')
        self.assertEqual(system.call_count, 1)

    def test_the_shell_command_matches_the_platform(self):
        for platform, command in [('win32', 'cls'), ('linux', 'clear'),
                                  ('darwin', 'clear')]:
            with mock.patch.object(sys, 'platform', platform):
                _, system = self.clear(honoured=False)

            system.assert_called_once_with(command)

    def test_animating_spawns_no_shell_for_any_of_its_frames(self):
        # the fault this fixes: --animate ran cls or clear once a frame
        stream = io.StringIO()
        with mock.patch.object(py_maze.rendering, 'ansi_enabled',
                               return_value=True), \
                mock.patch.object(os, 'system') as system:
            py_maze.animate_search(grid_from_strings(TestMazeGame.MAZE),
                                   stream=stream, pause=lambda delay: None)

        self.assertEqual(system.call_count, 0)
        self.assertIn(py_maze.ANSI_CLEAR, stream.getvalue())


class TestFrameText(unittest.TestCase):
    LINES = ['first', 'second', 'third']

    def test_a_frame_that_cannot_home_is_plain_lines(self):
        self.assertEqual(py_maze.frame_text(self.LINES, home=False),
                         'first\nsecond\nthird\n')

    def test_a_homed_frame_starts_at_the_top_left(self):
        self.assertTrue(
            py_maze.frame_text(self.LINES, home=True).startswith(
                py_maze.ANSI_HOME))

    def test_every_line_wipes_what_it_lands_on(self):
        frame = py_maze.frame_text(self.LINES, home=True)

        for line in self.LINES:
            self.assertIn(line + py_maze.ANSI_CLEAR_LINE, frame)

    def test_the_lines_are_all_there_whichever_way_it_is_drawn(self):
        for home in (True, False):
            frame = py_maze.frame_text(self.LINES, home=home)

            self.assertEqual(len(frame.splitlines()), len(self.LINES))

    def test_the_stream_decides_when_home_is_not_given(self):
        # a frame headed for a file carries no escapes to be read as text
        self.assertEqual(py_maze.frame_text(self.LINES, stream=io.StringIO()),
                         'first\nsecond\nthird\n')

    def test_a_homed_frame_ends_no_line_with_a_newline(self):
        # the newline after the last line landed on the bottom row of a
        # screen the frame filled and scrolled it, leaving every line of
        # the frame a row above the row a redraw would address it by
        frame = py_maze.frame_text(self.LINES, home=True)

        self.assertFalse(frame.endswith('\n'))
        self.assertEqual(frame.count('\n'), len(self.LINES) - 1)

    def test_a_homed_frame_leaves_the_cursor_below_itself(self):
        # frame_diff parks it there, so whatever is printed once the
        # game ends lands under the maze whichever drew the last frame
        frame = py_maze.frame_text(self.LINES, home=True)

        self.assertTrue(frame.endswith(py_maze.ANSI_ROW % 4))

    def test_a_homed_frame_of_no_lines_is_the_home_and_nothing_else(self):
        self.assertEqual(py_maze.frame_text([], home=True), py_maze.ANSI_HOME)

    def test_a_homed_frame_does_not_scroll_a_screen_it_fills(self):
        screen = TerminalScreen(height=len(self.LINES)).feed(
            py_maze.frame_text(self.LINES, home=True))

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(screen.lines(), self.LINES)

    def test_a_frame_that_cannot_home_still_ends_every_line(self):
        # nothing addresses a row on that terminal, so the newline that
        # separates the lines is also what ends the last of them
        self.assertTrue(
            py_maze.frame_text(self.LINES, home=False).endswith('third\n'))


class TestFrameDiff(unittest.TestCase):
    BEFORE = ['first', 'second', 'third']

    def test_a_frame_that_changed_nothing_is_nothing_to_write(self):
        # drawing nothing is what keeps a still screen still
        self.assertEqual(py_maze.frame_diff(self.BEFORE, list(self.BEFORE)),
                         '')

    def test_only_the_line_that_changed_is_written(self):
        diff = py_maze.frame_diff(self.BEFORE, ['first', 'SECOND', 'third'])

        self.assertIn('SECOND', diff)
        self.assertNotIn('first', diff)
        self.assertNotIn('third', diff)

    def test_a_changed_line_is_addressed_by_its_row(self):
        # rows count from 1 at the top of the screen, so the second line
        # of a frame is row 2
        diff = py_maze.frame_diff(self.BEFORE, ['first', 'SECOND', 'third'])

        self.assertTrue(diff.startswith(py_maze.ANSI_ROW % 2))

    def test_a_changed_line_wipes_what_it_lands_on(self):
        # a line shorter than the one it replaces would otherwise leave
        # the tail of the longer one behind it
        diff = py_maze.frame_diff(self.BEFORE, ['first', 'two', 'third'])

        self.assertIn('two' + py_maze.ANSI_CLEAR_LINE, diff)

    def test_the_cursor_is_left_below_the_frame(self):
        # whatever is printed once the game ends has to land under the
        # maze rather than over the row that happened to change last
        diff = py_maze.frame_diff(self.BEFORE, ['first', 'SECOND', 'third'])

        self.assertTrue(diff.endswith(py_maze.ANSI_ROW % 4))

    def test_a_longer_frame_draws_the_rows_it_gained(self):
        diff = py_maze.frame_diff(self.BEFORE, self.BEFORE + ['fourth'])

        self.assertIn(py_maze.ANSI_ROW % 4 + 'fourth', diff)
        self.assertTrue(diff.endswith(py_maze.ANSI_ROW % 5))

    def test_a_shorter_frame_wipes_the_rows_it_gave_up(self):
        # the tail of the older frame would otherwise stay on screen
        diff = py_maze.frame_diff(self.BEFORE, ['first'])

        self.assertIn(py_maze.ANSI_ROW % 2 + py_maze.ANSI_CLEAR_LINE, diff)
        self.assertIn(py_maze.ANSI_ROW % 3 + py_maze.ANSI_CLEAR_LINE, diff)

    def test_a_frame_with_nothing_on_screen_to_beat_is_drawn_whole(self):
        diff = py_maze.frame_diff([], self.BEFORE)

        for row, line in enumerate(self.BEFORE, start=1):
            self.assertIn(py_maze.ANSI_ROW % row + line, diff)


class TestFrameDiffWhole(unittest.TestCase):
    # what is on screen is only known while nothing has moved it, so a
    # caller with reason to doubt that draws every row rather than the
    # rows it can find a reason for

    BEFORE = ['first', 'second', 'third']

    def test_the_whole_frame_is_written_when_it_is_asked_for(self):
        diff = py_maze.frame_diff(self.BEFORE, list(self.BEFORE), whole=True)

        self.assertEqual(cursor_rows(diff), [1, 2, 3, 4])
        for row, line in enumerate(self.BEFORE, start=1):
            self.assertIn(py_maze.ANSI_ROW % row + line, diff)

    def test_every_line_it_writes_still_wipes_what_it_lands_on(self):
        diff = py_maze.frame_diff(self.BEFORE, list(self.BEFORE), whole=True)

        for line in self.BEFORE:
            self.assertIn(line + py_maze.ANSI_CLEAR_LINE, diff)

    def test_the_whole_frame_still_wipes_the_rows_it_gave_up(self):
        diff = py_maze.frame_diff(self.BEFORE, ['only'], whole=True)

        self.assertEqual(cursor_rows(diff), [1, 2, 3, 2])
        self.assertIn(py_maze.ANSI_ROW % 1 + 'only', diff)

    def test_it_leaves_the_cursor_below_the_frame_as_a_difference_does(self):
        diff = py_maze.frame_diff(self.BEFORE, list(self.BEFORE), whole=True)

        self.assertTrue(diff.endswith(py_maze.ANSI_ROW % 4))

    def test_drawing_what_changed_is_still_what_it_does_by_default(self):
        self.assertEqual(py_maze.frame_diff(self.BEFORE, list(self.BEFORE)),
                         '')


class TestFrameWraps(unittest.TestCase):
    # the play screen is addressed by absolute rows, which holds only
    # while frame line 1 sits on screen row 1. A line wider than the
    # terminal is carried onto the row below it, and on the bottom row
    # that carry takes the screen up exactly as a newline would, so a
    # frame that wraps is a frame whose rows can no longer be trusted

    LINES = ['start', '*** *', 'end']

    def test_a_frame_inside_the_last_column_does_not_wrap(self):
        self.assertFalse(
            py_maze.frame_wraps(self.LINES, terminal_size(80, 24)))

    def test_a_line_as_wide_as_the_screen_exactly_does_not_wrap(self):
        # it fills the row and stops there; the row below is reached by
        # writing one character more, not by writing the last one
        self.assertFalse(py_maze.frame_wraps(['abcde'], terminal_size(5, 24)))

    def test_a_line_past_the_last_column_wraps(self):
        self.assertTrue(py_maze.frame_wraps(['abcdef'], terminal_size(5, 24)))

    def test_one_wrapped_line_is_enough_to_wrap_the_frame(self):
        self.assertTrue(
            py_maze.frame_wraps(['ab', 'abcdef', 'ab'], terminal_size(5, 24)))

    def test_a_frame_with_no_terminal_to_measure_never_wraps(self):
        # output that is piped or redirected has no last column to run
        # past, and nothing addressing a row to put out of step either
        self.assertFalse(py_maze.frame_wraps(['abcdef'], None))

    def test_the_controls_line_wraps_on_any_terminal_narrower_than_it(self):
        # the reachable trigger, and no option makes the line shorter
        self.assertTrue(py_maze.frame_wraps(
            [py_maze.CONTROLS_LINE],
            terminal_size(len(py_maze.CONTROLS_LINE) - 1, 24)))
        self.assertFalse(py_maze.frame_wraps(
            [py_maze.CONTROLS_LINE],
            terminal_size(len(py_maze.CONTROLS_LINE), 24)))


class TestFrameHeight(unittest.TestCase):
    # a frame is a list of lines and a screen is a grid of rows, and the
    # two are the same count only while every line fits on one row.
    # frame_height is what fit_frame measures against, so a frame
    # carrying a wrapped line gives up a maze row for the row it wraps
    # onto rather than being handed a screen it is too tall for

    def test_a_frame_inside_the_last_column_is_as_tall_as_it_is_long(self):
        lines = ['start', '*** *', 'end']

        self.assertEqual(py_maze.frame_height(lines, terminal_size(80, 24)),
                         len(lines))

    def test_a_blank_line_still_occupies_the_row_it_is_on(self):
        # the spacer between the tally and the controls line is empty
        # and is still a row of the screen
        self.assertEqual(py_maze.frame_height([''], terminal_size(80, 24)), 1)

    def test_a_line_as_wide_as_the_screen_exactly_occupies_one_row(self):
        # the same boundary frame_wraps reads: a row is filled by the
        # character that reaches its last column, and carried on by the
        # one after it
        self.assertEqual(py_maze.frame_height(['abcde'], terminal_size(5, 2)),
                         1)

    def test_a_line_past_the_last_column_occupies_the_row_below_too(self):
        self.assertEqual(py_maze.frame_height(['abcdef'], terminal_size(5, 2)),
                         2)

    def test_a_line_several_times_the_width_occupies_every_row_it_fills(self):
        self.assertEqual(py_maze.frame_height(['a' * 11], terminal_size(5, 9)),
                         3)

    def test_a_frame_with_no_terminal_is_measured_by_its_lines(self):
        # output that is piped or redirected has no last column to be
        # carried past, so nothing wraps and nothing costs a row
        self.assertEqual(py_maze.frame_height(['abcdef', 'gh'], None), 2)

    def test_a_terminal_with_no_columns_is_measured_by_its_lines(self):
        # a width of zero divides into nothing, and a screen that can
        # hold no characters is not a screen to cut a frame for
        self.assertEqual(py_maze.frame_height(['abcdef'],
                                              terminal_size(0, 24)), 1)

    def test_an_empty_frame_occupies_no_rows(self):
        self.assertEqual(py_maze.frame_height([], terminal_size(80, 24)), 0)

    # the two lines that take the controls line's row in quest mode,
    # measured across the widths a console is usually set to. The
    # controls line is the one on screen between questions and the
    # answer replaces it while the guide is speaking, so the rows they
    # occupy are the same rows and a width where one needs more of them
    # than the other is a width where the frame changes height without
    # changing its line count.
    #
    # One table serves both because the answer is written to fit inside
    # the controls line's length. It did not always: the answer about a
    # box ran to 104 characters against the controls line's 79 and had
    # a table of its own reading 2 rows at 80, 88 and 100 columns where
    # this one reads 1
    WIDTHS = (60, 80, 88, 100, 120)
    CONTROLS_ROWS = {60: 2, 80: 1, 88: 1, 100: 1, 120: 1}

    def answer(self):
        # the longest thing the guide says, which is the answer a fresh
        # quest gets: the first item is still in a box
        return max(guide_answers(), key=len)

    def test_the_two_foot_lines_are_the_lengths_the_table_is_built_on(self):
        # the premise of the two tests below, so a reworded controls
        # line or guide answer is caught here rather than read as a
        # table that still passes
        self.assertEqual(len(py_maze.QUEST_CONTROLS_LINE), 79)
        self.assertEqual(len(self.answer()), 73)

    def test_the_quest_controls_line_across_the_usual_widths(self):
        for columns in self.WIDTHS:
            with self.subTest(columns=columns):
                self.assertEqual(
                    py_maze.frame_height([py_maze.QUEST_CONTROLS_LINE],
                                         terminal_size(columns, 24)),
                    self.CONTROLS_ROWS[columns])

    def test_the_guide_answer_across_the_usual_widths(self):
        for columns in self.WIDTHS:
            with self.subTest(columns=columns):
                self.assertEqual(
                    py_maze.frame_height([self.answer()],
                                         terminal_size(columns, 24)),
                    self.CONTROLS_ROWS[columns])

    def test_fit_frame_gives_up_a_maze_row_wherever_the_foot_wraps(self):
        # the whole point of measuring in rows: the frame is eighteen
        # lines and the console eighteen rows deep, so a foot that
        # wraps leaves room for one row of maze less. Where the foot
        # fits a row the frame is handed back whole
        for columns in self.WIDTHS:
            for name, line, table in (
                    ('controls', py_maze.QUEST_CONTROLS_LINE,
                     self.CONTROLS_ROWS),
                    ('answer', self.answer(), self.CONTROLS_ROWS)):
                frame = (['start'] + ['*' * 13 for _ in range(13)] +
                         ['end', 'time 0:03   moves 4   items 0/3', '', line])
                size = terminal_size(columns, len(frame))
                fitted = py_maze.fit_frame(frame, size, focus=0)
                given_up = table[columns] - 1

                # the window starts at the top of the maze, so the
                # rows it gives up are the ones under it and the end
                # marker is the one that says so. A foot that fits a
                # row gives up nothing and reads as it always did
                foot = frame[-4:]
                if given_up:
                    foot = [py_maze.cut_marker(foot[0], given_up,
                                               py_maze.CUT_BELOW)] + foot[1:]

                with self.subTest(columns=columns, line=name):
                    self.assertEqual(len(fitted), len(frame) - given_up)
                    self.assertEqual(py_maze.frame_height(fitted, size),
                                     len(frame))
                    self.assertEqual(fitted[0], 'start')
                    self.assertEqual(fitted[-4:], foot)


class TestCutMarker(unittest.TestCase):
    # start and end are the only labels on a play screen, and a player
    # reads them as naming the two ends of the maze. A cut window has
    # to say that it is one, and the markers are what is already being
    # printed on the two rows it would be said on

    def test_it_names_the_rows_above(self):
        self.assertEqual(py_maze.cut_marker('start', 3, py_maze.CUT_ABOVE),
                         'start 3 rows above')

    def test_it_names_the_rows_below(self):
        self.assertEqual(py_maze.cut_marker('end', 4, py_maze.CUT_BELOW),
                         'end 4 rows below')

    def test_one_row_reads_in_the_singular(self):
        self.assertEqual(py_maze.cut_marker('end', 1, py_maze.CUT_BELOW),
                         'end 1 row below')

    def test_it_is_still_the_marker_it_qualifies(self):
        # every reader of the frame finds the marker by what the row
        # opens with, so the word has to stay at the front of it
        for marker in ('start', 'end'):
            for where in (py_maze.CUT_ABOVE, py_maze.CUT_BELOW):
                with self.subTest(marker=marker, where=where):
                    self.assertTrue(
                        py_maze.cut_marker(marker, 2, where)
                        .startswith(marker + ' '))


class TestWrapOnSpaces(unittest.TestCase):
    # a console wraps on the column rather than on the word, so the
    # guide's answer read back as "...you can already r" with "each" on
    # the row below it. The line stays one line of the frame - the foot
    # is a fixed number of lines and the maze window is measured off it
    # - so what is changed is where the break lands, by padding each
    # row out to its last column
    #
    # The width this is measured at came down with the answer. That
    # reading was taken on a 100 column console, of a sentence 104
    # characters long; the answer is now written to fit inside the
    # quest controls line's 79, so there is no console wide enough for
    # the controls line and too narrow for the answer - which is the
    # whole point of shortening it, and leaves 60 columns as the width
    # that still breaks both lines of the foot

    SIZE = terminal_size(60, 24)

    def answer(self):
        # the longest thing the guide says, which is the answer a fresh
        # quest gets: the first item is still in a box
        return max(guide_answers(), key=len)

    def rows(self, text, size=None):
        # Returns:
        #     list: The rows a console carries the line on
        size = size or self.SIZE
        return [text[at:at + size.columns]
                for at in range(0, len(text), size.columns)]

    def test_a_line_that_fits_a_row_is_left_alone(self):
        self.assertEqual(py_maze.wrap_on_spaces('short enough', self.SIZE),
                         'short enough')

    def test_output_with_no_terminal_behind_it_is_left_alone(self):
        # nothing wraps what is piped to a file, so there is no break
        # to move and no width to pad against
        self.assertEqual(py_maze.wrap_on_spaces(self.answer(), None),
                         self.answer())

    def test_both_lines_of_the_foot_reach_past_this_console(self):
        # the premise: the answer is longer than the console it is
        # measured on, so there is a break to move, and it reaches no
        # further than the controls line whose row it takes - which is
        # what stops the sentence costing the frame a row it was not
        # carved for
        self.assertGreater(len(self.answer()), self.SIZE.columns)
        self.assertGreater(len(py_maze.QUEST_CONTROLS_LINE),
                           self.SIZE.columns)
        self.assertLessEqual(len(self.answer()),
                             len(py_maze.QUEST_CONTROLS_LINE))

    def test_the_break_falls_at_a_space(self):
        padded = py_maze.wrap_on_spaces(self.answer(), self.SIZE)
        carried = self.rows(padded)[1:]

        self.assertTrue(carried, 'the answer did not wrap at all')
        for row in carried:
            self.assertFalse(row.startswith(' '),
                             'the break fell inside a word: %r' % row)

    def test_no_word_is_lost_or_doubled(self):
        padded = py_maze.wrap_on_spaces(self.answer(), self.SIZE)

        self.assertEqual(padded.split(), self.answer().split())

    def test_the_rows_it_occupies_do_not_change(self):
        # the frame is measured with frame_height either way, so the
        # maze window pays nothing for a tidier break
        for columns in (40, 60, 80, 88, 100, 120):
            size = terminal_size(columns, 24)
            with self.subTest(columns=columns):
                self.assertEqual(
                    py_maze.frame_height(
                        [py_maze.wrap_on_spaces(self.answer(), size)], size),
                    py_maze.frame_height([self.answer()], size))

    def test_a_word_longer_than_the_row_is_left_to_the_console(self):
        # there is no space in it to break on, so the console's own
        # break inside it is the only one there is
        size = terminal_size(10, 24)
        word = 'a' * 24

        self.assertEqual(py_maze.wrap_on_spaces(word, size), word)

    def test_padding_that_would_cost_a_row_is_refused(self):
        # a short first word followed by a long one leaves the words
        # needing a row more than the console's own break does, and a
        # row of maze is the wrong price for a tidier break
        size = terminal_size(10, 24)
        text = 'ab ' + 'c' * 13

        self.assertEqual(py_maze.frame_height([text], size), 2)
        self.assertEqual(py_maze.wrap_on_spaces(text, size), text)


class TestFitFrame(unittest.TestCase):
    # a console shrunk under a running game is shorter than the frame
    # the maze was generated for, and a terminal has no row below its
    # last to carry the overflow onto: every address past the bottom of
    # the screen lands on the bottom of the screen

    FRAME = (['start'] + ['maze %d' % row for row in range(10)] +
             ['end', 'time 0:03   moves 4', '', 'controls'])
    FOOT = FRAME[-4:]

    def foot(self, below):
        # the foot as a cut frame carries it: every line of it, with the
        # end marker naming the maze rows left under the window
        #
        # Args:
        #     below: Maze rows off screen past the end of the window

        return [py_maze.cut_marker(self.FOOT[0], below,
                                   py_maze.CUT_BELOW)] + self.FOOT[1:]

    def fit(self, rows, focus=None, reserve=0):
        # Returns:
        #     list: The frame cut to a console that many rows deep, less
        #     any rows kept back for what is printed under it

        return py_maze.fit_frame(self.FRAME, terminal_size(80, rows),
                                 focus=focus, reserve=reserve)

    def test_a_frame_that_fits_is_left_alone(self):
        self.assertEqual(self.fit(40), self.FRAME)

    def test_a_frame_exactly_as_tall_as_the_console_is_left_alone(self):
        self.assertEqual(self.fit(len(self.FRAME)), self.FRAME)

    def test_output_with_no_terminal_behind_it_is_left_alone(self):
        self.assertEqual(py_maze.fit_frame(self.FRAME, None), self.FRAME)

    def test_no_console_is_ever_sent_more_lines_than_it_has_rows(self):
        for rows in range(1, len(self.FRAME) + 1):
            self.assertLessEqual(len(self.fit(rows)), rows,
                                 'a console of %d rows' % rows)

    def test_a_console_with_room_for_the_maze_is_filled_to_its_last_row(self):
        # every row the console has is a row of the picture, since the
        # maze is what gives way rather than the screen being left short
        for rows in range(py_maze.RENDER_ROW_OVERHEAD + 1, len(self.FRAME)):
            self.assertEqual(len(self.fit(rows)), rows,
                             'a console of %d rows' % rows)

    def test_the_foot_of_the_screen_is_what_is_kept(self):
        fitted = self.fit(9)

        self.assertEqual(fitted[0], 'start')
        self.assertEqual(fitted[-4:], self.foot(6))

    def test_the_maze_is_what_a_shrunken_console_costs(self):
        shown = self.fit(9)[1:-4]

        self.assertEqual(len(shown), 4)
        for line in shown:
            self.assertIn(line, self.FRAME)

    def test_the_window_onto_the_maze_follows_the_row_it_is_given(self):
        for focus in range(10):
            self.assertIn('maze %d' % focus, self.fit(9, focus=focus),
                          'the row being played on has to be drawn')

    def test_the_window_never_hangs_off_either_end_of_the_maze(self):
        for focus in range(10):
            fitted = self.fit(9, focus=focus)

            self.assertEqual(len(fitted), 9)
            self.assertEqual(len(set(fitted[1:-4])), 4)

    def test_a_console_with_no_room_for_the_maze_keeps_the_foot(self):
        # the start marker names the top of a maze that is not there
        self.assertEqual(self.fit(py_maze.RENDER_ROW_OVERHEAD), self.FOOT)

    def test_a_console_too_short_for_the_foot_keeps_the_tally(self):
        self.assertEqual(self.fit(3),
                         ['end', 'time 0:03   moves 4', 'controls'])

    def test_the_blank_spacer_goes_before_anything_worth_reading(self):
        self.assertEqual(self.fit(2), ['time 0:03   moves 4', 'controls'])

    def test_a_console_of_one_row_keeps_the_controls_line(self):
        self.assertEqual(self.fit(1), ['controls'])

    def test_rows_kept_back_come_off_the_console_before_the_frame(self):
        # the end of a game is printed under the frame and needs rows of
        # its own, and the maze is what gives way for them exactly as it
        # does for a console that shrank
        fitted = self.fit(len(self.FRAME), reserve=3)

        self.assertEqual(len(fitted), len(self.FRAME) - 3)
        self.assertEqual(fitted[0], 'start')
        self.assertEqual(fitted[-4:], self.foot(3))

    def test_a_console_with_rows_to_spare_keeps_the_whole_frame(self):
        self.assertEqual(self.fit(len(self.FRAME) + 3, reserve=3), self.FRAME)

    def test_a_frame_with_nothing_kept_back_is_fitted_as_it_always_was(self):
        # the rows a caller keeps back are the only thing the argument
        # changes, so every console the frame was fitted to before is
        # fitted to exactly as it was
        for rows in range(1, len(self.FRAME) + 2):
            self.assertEqual(self.fit(rows, reserve=0), self.fit(rows),
                             'a console of %d rows' % rows)

    def test_the_overhead_is_the_head_and_the_foot_counted_together(self):
        # fit_to_terminal reserves these rows when the maze is carved
        # and fit_frame gives them up last when the console shrinks, so
        # the two have to be counting the same lines
        self.assertEqual(py_maze.FRAME_HEAD_ROWS + py_maze.FRAME_FOOT_ROWS,
                         py_maze.RENDER_ROW_OVERHEAD)


class TestWipeRows(unittest.TestCase):
    # a frame drawn shorter than the one already on screen leaves the
    # rows it gave up holding lines of the old one, and a line printed
    # over a row writes across it rather than clearing it

    SIZE = terminal_size(80, 24)

    def wipe(self, row):
        return py_maze.ANSI_ROW % row + py_maze.ANSI_CLEAR_LINE

    def test_it_addresses_and_clears_every_row_between_the_two(self):
        # the rows are counted from 0, as a frame's lines are, and the
        # escape counts from 1, as a screen's rows do
        self.assertEqual(py_maze.wipe_rows(2, 4, self.SIZE),
                         self.wipe(3) + self.wipe(4))

    def test_no_row_between_the_two_is_no_writes_at_all(self):
        self.assertEqual(py_maze.wipe_rows(4, 4, self.SIZE), '')
        self.assertEqual(py_maze.wipe_rows(6, 4, self.SIZE), '')

    def test_it_stops_at_the_bottom_of_the_screen(self):
        # every address past the last row lands on the last row, so a
        # wipe of rows a shrunken console no longer has would clear the
        # controls line standing on the bottom of it
        self.assertEqual(py_maze.wipe_rows(3, 9, terminal_size(80, 4)),
                         self.wipe(4))

    def test_output_with_no_terminal_behind_it_has_no_bottom_row(self):
        self.assertEqual(py_maze.wipe_rows(0, 2, None),
                         self.wipe(1) + self.wipe(2))


class TestRenderFrame(unittest.TestCase):
    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def render(self, homed=True, times=1, stream=None):
        # Returns:
        #     tuple: (the stream drawn on, how often it was wiped)

        if stream is None:
            stream = RecordingStream()
        with mock.patch.object(py_maze.game, 'ansi_enabled',
                               return_value=homed), \
                mock.patch.object(self.game, 'clear_screen') as wipe:
            for _ in range(times):
                self.game.render(stream)

        return stream, wipe.call_count

    def drawn_rows(self, text):
        # Returns:
        #     list: The frame rows a write drew on, in the order it drew
        #     them. Every write ends by moving the cursor below the
        #     frame, and that move is not one of them

        rows = re.findall(r'\x1b\[(\d+);1H', text)
        return [int(row) for row in rows[:-1]]

    def test_the_whole_frame_goes_out_in_a_single_write(self):
        # the flicker was the screen standing empty while the maze, the
        # tally and the controls went out a line at a time
        stream, _ = self.render()

        self.assertEqual(len(stream.writes), 1)

    def test_the_screen_is_wiped_once_and_drawn_over_after_that(self):
        _, wipes = self.render(times=4)

        self.assertEqual(wipes, 1, "only the first frame wipes the screen")

    def test_the_first_frame_is_addressed_by_row_like_the_rest(self):
        # the first frame used to be written as lines and newlines,
        # which scrolls a screen it fills and leaves every row a later
        # redraw addresses one below the line it means to replace
        stream, _ = self.render(times=3)
        text = stream.getvalue()

        self.assertNotIn('\n', text)
        self.assertTrue(text.startswith(py_maze.ANSI_ROW % 1),
                        "the frame drawn whole starts at the top left")
        self.assertEqual(self.drawn_rows(text),
                         list(range(1, len(self.game.frame()) + 1)))

    def test_a_frame_that_changed_nothing_is_not_drawn_again(self):
        # the flicker left after 2.0.1 was every line going out again
        # whether or not anything on it had moved
        stream, _ = self.render(times=3)

        self.assertEqual(len(stream.writes), 1)

    def test_only_the_rows_that_moved_are_drawn_again(self):
        stream, _ = self.render()
        self.game.move_player(0, 1)
        self.render(stream=stream)

        # the maze row the player left, the row it stepped on to and the
        # tally that counted the step: rows 2, 3 and 8 of the frame
        self.assertEqual(self.drawn_rows(stream.writes[-1]), [2, 3, 8])

    def test_the_lines_that_did_not_move_are_left_alone(self):
        stream, _ = self.render()
        self.game.move_player(0, 1)
        self.render(stream=stream)

        self.assertNotIn(py_maze.CONTROLS_LINE, stream.writes[-1])

    def test_a_redraw_leaves_the_cursor_below_the_frame(self):
        # the summary and the banner are printed where the cursor stands
        stream, _ = self.render()
        self.game.move_player(0, 1)
        self.render(stream=stream)

        below = py_maze.ANSI_ROW % (len(self.game.frame()) + 1)
        self.assertTrue(stream.writes[-1].endswith(below))

    def test_a_terminal_that_prints_escapes_is_wiped_for_every_frame(self):
        stream, wipes = self.render(homed=False, times=3)

        self.assertEqual(wipes, 3)
        self.assertNotIn('\x1b', stream.getvalue())

    def test_the_frame_holds_the_maze_the_tally_and_the_controls(self):
        lines = self.game.frame()

        self.assertEqual(lines[0], 'start')
        self.assertEqual(lines[len(TestMazeGame.MAZE) + 1], 'end')
        self.assertEqual(lines[-1], py_maze.CONTROLS_LINE)
        self.assertIn('moves 0', lines[-3])
        self.assertEqual(lines[-2], '')

    def test_the_frame_draws_the_player_where_it_stands(self):
        self.game.move_player(0, 1)
        maze = self.game.frame()[1:len(TestMazeGame.MAZE) + 1]

        self.assertEqual(maze[1][1], py_maze.PLAYER_MARKER)

    def test_the_frame_is_the_same_height_every_time(self):
        # homing the cursor only draws over the last frame while the
        # frames are the same shape
        first = len(self.game.frame())
        self.game.move_player(0, 1)

        self.assertEqual(len(self.game.frame()), first)


# A terminal honouring exactly the escapes the game writes: the wipe, the
# home, the row address and the clear to end of line. Feeding it
# everything a play session wrote gives back the screen the player was
# looking at, which is the only way to tell a partial redraw that left
# the right picture from one that left a marker behind.
#
# A height gives it a bottom, which is what a redraw addressing absolute
# rows can be measured against: a newline written on the last row takes
# the whole screen up one and drops the top row, and a row addressed
# below the last one lands on the last one instead. Without a height it
# is a screen of unbounded depth that never scrolls, which is what it
# was before and what the tests that are not about the bottom of the
# screen still read it as.
#
# A width gives it a last column, which is the other way a screen is
# taken up a row: text written past that column is carried onto the row
# below, and on the bottom row that carry scrolls the screen exactly as
# a newline there would. Nothing in the frame asks for it, so it is a
# scroll no comparison of one frame against the next can find, and a
# model without a width cannot catch one. Without a width it is a screen
# of unbounded breadth that never wraps.
class TerminalScreen:
    ESCAPE = re.compile(r'\x1b\[(?:(\d+)(?:;(\d+))?)?([A-Za-z])')

    def __init__(self, height=None, width=None):
        # Args:
        #     height: Rows the screen holds, or None for a screen deep
        #         enough that nothing is ever scrolled off it
        #     width: Columns each row holds, or None for a screen wide
        #         enough that no line is carried onto the row below

        self.height = height
        self.width = width
        self.rows = {}
        self.row = 1
        self.column = 1
        self.pending = False
        self.wipes = 0
        self.scrolls = 0

    def clamp(self, row):
        # the row an address lands on, there being no row above the
        # first of the screen and none below its last
        row = max(row, 1)
        return row if self.height is None else min(row, self.height)

    def scroll(self):
        # every row moves up one and the top row falls off the screen
        self.rows = {row - 1: text
                     for row, text in self.rows.items() if row > 1}
        self.scrolls += 1

    def newline(self):
        # the cursor drops to the start of the row below, taking the
        # screen up with it when it is already on the bottom row
        if self.height is not None and self.row >= self.height:
            self.scroll()
        else:
            self.row += 1
        self.column = 1
        self.pending = False

    def put(self, text):
        # write text where the cursor stands, padding the row out to
        # it. What will not fit on the row is carried onto the one
        # below, and text that ends on the last column leaves the
        # cursor *on* that column with the wrap still pending: a
        # terminal wraps on the character after the one that filled the
        # row, so a line filling it exactly wraps nothing and the
        # cursor has not left the edge either. The next character
        # written is what finally carries the row over.
        #
        # Where the cursor stands is the whole of what `\x1b[K` reads,
        # so modelling a full row as having moved the cursor past the
        # edge is what made the screen keep a character a real console
        # erases - the fault `exact-width` is about
        while text:
            if self.pending or (self.width is not None
                                and self.column > self.width):
                self.newline()

            room = (len(text) if self.width is None
                    else self.width - self.column + 1)
            piece, text = text[:room], text[room:]

            line = self.rows.get(self.row, '')
            if len(line) < self.column - 1:
                line += ' ' * (self.column - 1 - len(line))
            self.rows[self.row] = (line[:self.column - 1] + piece +
                                   line[self.column - 1 + len(piece):])
            self.column += len(piece)

            if self.width is not None and self.column > self.width:
                self.column = self.width
                self.pending = True

    def put_lines(self, text):
        # write text that holds no escapes, a newline returning the
        # cursor to the start of the row below
        pieces = text.split('\n')
        for index, piece in enumerate(pieces):
            if piece:
                self.put(piece)
            if index < len(pieces) - 1:
                self.newline()

    def feed(self, written):
        # replay everything written to the terminal, in order
        #
        # Args:
        #     written: Every character the game sent to the stream
        #
        # Returns:
        #     TerminalScreen: The screen itself, for chaining

        position = 0
        for match in self.ESCAPE.finditer(written):
            self.put_lines(written[position:match.start()])
            position = match.end()
            first, second, final = match.groups()

            # a pending wrap is the state of the one cell the cursor is
            # on, so anything that moves the cursor or erases that cell
            # ends it. That is every escape here: addressing a row
            # takes the cursor off the edge, and erasing to the end of
            # the row blanks the character the wrap was pending on
            if final == 'J' and first == '2':
                self.rows = {}
                self.wipes += 1
                self.pending = False
            elif final == 'H':
                self.row = self.clamp(int(first) if first else 1)
                self.column = int(second) if second else 1
                self.pending = False
            elif final == 'K':
                self.rows[self.row] = self.rows.get(self.row,
                                                    '')[:self.column - 1]
                self.pending = False

        self.put_lines(written[position:])
        return self

    def lines(self):
        # Returns:
        #     list: The rows of the screen, top to bottom. A screen with
        #     a height is read back as deep as that however little was
        #     written on it, a row nothing reached reading as blank

        if self.height is not None:
            return [self.rows.get(row, '')
                    for row in range(1, self.height + 1)]
        if not self.rows:
            return []
        return [self.rows.get(row, '') for row in range(1, max(self.rows) + 1)]


# One play-through, captured the way the terminal received it. The keys
# are scripted, so the loop runs to its end without anyone at the
# keyboard, and every write is kept so a single keypress can be charged
# for what it drew.
class PlaySession:
    MOVES = {'w': (0, -1), 's': (0, 1), 'a': (-1, 0), 'd': (1, 0)}

    def __init__(self, keys, maze=None, grid=None, collectibles=(),
                 ticking=False, chaser=None, style=None):
        # Args:
        #     keys: The keypresses the game is fed, in order
        #     maze: Picture of the maze to play, defaulting to the
        #         hand-built one
        #     grid: A grid to play instead, for a generated maze
        #     collectibles: Cells holding something to pick up
        #     ticking: True for a clock that moves a second between one
        #         keypress and the next, so the tally changes
        #     chaser: A chaser to set on the player, for chase mode. The
        #         clock is the fake one, so a chaser only moves in a
        #         session whose clock is ticking
        #     style: The MazeStyle the play screen is drawn with, or
        #         None for the default. A run settles the style before
        #         the game starts and hands it over, so a session
        #         standing in for one passes it the same way

        self.keys = list(keys)
        self.ticking = ticking
        self.timeouts = []
        self.clock = FakeClock()
        self.boundaries = []
        self.writes = []
        self.output = self.tap()
        if grid is None:
            grid = grid_from_strings(maze or TestMazeGame.MAZE)
        self.game = py_maze.MazeGame(grid, collectibles=collectibles,
                                     clock=self.clock, chaser=chaser,
                                     style=style)

    def tap(self):
        # a stream keeping each write on its own as well as the whole
        recorder = self.writes

        class Tap(io.StringIO):
            def write(self, text):
                recorder.append(text)
                return io.StringIO.write(self, text)

        return Tap()

    def key(self, timeout=None):
        # the write count when a key was asked for marks the boundary
        # between what one keypress drew and what the next one drew
        #
        # Args:
        #     timeout: What the loop is willing to wait, which a
        #         scripted keyboard never needs: the next key is always
        #         there. It is kept so what the loop asked for can be
        #         read back, and a scripted None is a wait that ran out
        self.timeouts.append(timeout)
        self.boundaries.append(len(self.writes))
        if self.ticking:
            self.clock.advance(1)
        if not self.keys:
            raise AssertionError("the game asked for more keys than scripted")

        key = self.keys.pop(0)

        # a scripted exception is raised rather than returned, so a
        # Ctrl+C is written into a route the way TestInterruptedGame
        # writes one: mock raises an exception out of an iterable
        # side_effect, and this is a callable one. Mock raises an
        # instance exactly as it raises a class, so both forms are
        # scripted keys here as well - an instance handed back as a
        # keypress would be walked past as a key the game has no use
        # for, and the route would run off the end of its script
        if isinstance(key, BaseException) or (isinstance(key, type)
                                              and issubclass(key,
                                                             BaseException)):
            raise key

        return key

    def play(self, homed=True, wipe=False, sizes=None):
        # run the loop to its end
        #
        # Args:
        #     homed: Whether the terminal honours escape sequences
        #     wipe: True to mock the wipe, for the path that shells out
        #         to cls or clear and would wipe the terminal running
        #         the suite
        #     sizes: What the game measures the terminal as, frame by
        #         frame, the last of them answering every frame after
        #         it. None for a run whose output has been redirected
        #         and has no terminal to measure at all
        #
        # Returns:
        #     PlaySession: The session itself, for chaining

        with contextlib.ExitStack() as stack:
            if sizes is not None:
                measured = list(sizes)

                def measure():
                    return (measured.pop(0) if len(measured) > 1
                            else measured[0])

                stack.enter_context(mock.patch.object(
                    py_maze.game, 'terminal_size', side_effect=measure))
            for target, name in ((py_maze.game, 'ansi_enabled'),
                                 (py_maze.rendering, 'ansi_enabled')):
                stack.enter_context(mock.patch.object(target, name,
                                                      return_value=homed))
            stack.enter_context(mock.patch.object(py_maze.game.time, 'sleep'))
            stack.enter_context(mock.patch.object(self.game, 'get_key',
                                                  side_effect=self.key))
            stack.enter_context(mock.patch.object(sys, 'stdout', self.output))
            if wipe:
                self.wipe = stack.enter_context(
                    mock.patch.object(self.game, 'clear_screen'))

            self.game.play()

        return self

    def after(self, index):
        # Returns:
        #     list: The writes the game made while handling keypress
        #     `index`, which is nothing at all when it drew nothing

        start = self.boundaries[index]
        end = (self.boundaries[index + 1]
               if index + 1 < len(self.boundaries) else len(self.writes))
        return self.writes[start:end]

    def screen(self, height=None, width=None, text=None):
        # Args:
        #     height: Rows the screen holds, for the faults that only
        #         show on a screen the frame fills
        #     width: Columns each row holds, for the faults that only
        #         show once a line runs past the last of them
        #     text: What to replay, defaulting to everything written
        #
        # Returns:
        #     TerminalScreen: The screen the writes left

        if text is None:
            text = self.output.getvalue()
        return TerminalScreen(height, width).feed(text)

    def played(self):
        # Returns:
        #     str: Everything written while the game was still running,
        #     which ends at the last frame the player was looking at.
        #     What the end of the game prints is left out of it, since
        #     printing anything scrolls a screen the frame already fills

        return ''.join(self.writes[:self.boundaries[-1]])

    def maze_rows(self):
        # the maze alone, without the markers around it. The controls
        # line carries the letter the player is drawn with, so counting
        # markers over the whole screen would count those too
        return self.screen().lines()[1:1 + len(self.game.maze)]

    def rows(self):
        return len(self.game.frame())

    def park(self):
        # the row the cursor is left on once a redraw is finished
        return self.rows() + 1


def marks(line, marker):
    # whether a row of the screen holds a frame's edge marker
    #
    # A window that stops short of an edge of the maze names the rows
    # of it past that edge - "start 3 rows above", "end 1 row below" -
    # so a row is read by the marker it opens with rather than matched
    # against the bare word. On a console with rows to spare the window
    # reaches both edges and the markers are the bare words they always
    # were
    #
    # Args:
    #     line: One row of the screen, or one line of a frame
    #     marker: The marker it should be holding, "start" or "end"
    #
    # Returns:
    #     bool: True when the row is that marker, qualified or not

    return line == marker or line.startswith(marker + ' ')


def cursor_rows(text):
    # Returns:
    #     list: The rows a write moved the cursor to, in order

    return [int(row) for row in re.findall(r'\x1b\[(\d+);1H', text)]


class TestScriptedKeys(unittest.TestCase):
    # a scripted keyboard is the other instrument, and an exception
    # written into a route is the one entry that is not a keypress at
    # all. Mock raises an instance out of an iterable side_effect
    # exactly as it raises a class, so a route written either way means
    # the same thing here: a class handed back as a key would be walked
    # past as a key the game has no use for, and the route would run off
    # the end of its script rather than ending on the interrupt

    def session(self, keys):
        return PlaySession(keys)

    def test_a_scripted_exception_class_is_raised(self):
        session = self.session([KeyboardInterrupt])

        with self.assertRaises(KeyboardInterrupt):
            session.key()

    def test_a_scripted_exception_instance_is_raised_as_well(self):
        session = self.session([KeyboardInterrupt()])

        with self.assertRaises(KeyboardInterrupt):
            session.key()

    def test_an_ordinary_key_is_still_handed_back(self):
        self.assertEqual(self.session(['s']).key(), 's')

    def test_a_route_written_with_an_instance_ends_on_it(self):
        # the whole point of accepting both: the game reads the route to
        # its end and the interrupt is what stops it, rather than the
        # script running dry a step later
        session = PlaySession(TestMazeGame.ROUTE + [KeyboardInterrupt()])
        session.play(sizes=[terminal_size(100, 40)])

        self.assertIn(py_maze.GOODBYE_MESSAGE, session.output.getvalue())


class TestTerminalScreenBottom(unittest.TestCase):
    # the model is the instrument the redraw is measured with, so what
    # it does at the bottom of the screen is checked before it is
    # trusted to catch a redraw that wrote a row too low

    def test_a_screen_with_no_height_never_scrolls(self):
        screen = TerminalScreen().feed('first\nsecond\nthird\n')

        self.assertEqual(screen.lines(), ['first', 'second', 'third'])
        self.assertEqual(screen.scrolls, 0)

    def test_a_newline_on_the_bottom_row_takes_the_screen_up_with_it(self):
        screen = TerminalScreen(height=3).feed('first\nsecond\nthird\nfourth')

        self.assertEqual(screen.lines(), ['second', 'third', 'fourth'])
        self.assertEqual(screen.scrolls, 1)

    def test_a_row_addressed_below_the_screen_lands_on_the_last_one(self):
        screen = TerminalScreen(height=3).feed(py_maze.ANSI_ROW % 9 + 'below')

        self.assertEqual(screen.lines(), ['', '', 'below'])

    def test_a_screen_with_a_height_is_read_back_as_deep_as_it_is(self):
        screen = TerminalScreen(height=4).feed('only')

        self.assertEqual(screen.lines(), ['only', '', '', ''])


class TestTerminalScreenWidth(unittest.TestCase):
    # the model is the instrument the redraw is measured with, and it
    # modelled rows without modelling columns, so the one scroll a
    # player reaches without resizing anything was invisible to it

    def test_a_screen_with_no_width_never_wraps(self):
        screen = TerminalScreen().feed('a' * 40)

        self.assertEqual(screen.lines(), ['a' * 40])
        self.assertEqual(screen.scrolls, 0)

    def test_a_line_that_fills_the_row_exactly_stays_on_it(self):
        screen = TerminalScreen(height=2, width=5).feed('abcde')

        self.assertEqual(screen.lines(), ['abcde', ''])
        self.assertEqual(screen.scrolls, 0)

    def test_a_line_past_the_last_column_is_carried_onto_the_row_below(self):
        screen = TerminalScreen(height=2, width=5).feed('abcdefg')

        self.assertEqual(screen.lines(), ['abcde', 'fg'])
        self.assertEqual(screen.scrolls, 0)

    def test_a_wrap_on_the_bottom_row_takes_the_screen_up_with_it(self):
        # the top row falls off exactly as it does for a newline there
        screen = TerminalScreen(height=2, width=5).feed('first\nabcdefg')

        self.assertEqual(screen.scrolls, 1)
        self.assertEqual(screen.lines(), ['abcde', 'fg'])

    def test_a_filled_row_leaves_the_cursor_on_its_last_column(self):
        # the model had the cursor move past the last column, which is
        # the one thing `\x1b[K` reads, so a wipe after a full row left
        # the row whole here and one character short on a real console
        screen = TerminalScreen(height=2, width=5).feed('abcde')

        self.assertEqual((screen.row, screen.column), (1, 5))
        self.assertTrue(screen.pending)

    def test_a_wipe_after_a_filled_row_erases_what_filled_it(self):
        screen = TerminalScreen(height=2, width=5).feed(
            'abcde' + py_maze.ANSI_CLEAR_LINE)

        self.assertEqual(screen.lines(), ['abcd', ''])
        self.assertEqual(screen.scrolls, 0)

    def test_the_character_after_a_filled_row_is_what_carries_it_over(self):
        # the wrap is pending rather than taken, so the next character
        # written is what finally drops the cursor to the row below
        screen = TerminalScreen(height=2, width=5).feed('abcde').feed('f')

        self.assertEqual(screen.lines(), ['abcde', 'f'])
        self.assertEqual(screen.scrolls, 0)

    def test_addressing_a_row_takes_the_cursor_off_a_filled_row(self):
        # a terminal wraps on the character after the one that filled the
        # row, and a redraw that addresses a row next never writes it
        screen = TerminalScreen(height=2, width=5).feed(
            'abcde' + py_maze.ANSI_ROW % 2 + 'x')

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(screen.lines(), ['abcde', 'x'])
        self.assertFalse(screen.pending)

    def test_a_wrapped_line_ending_flush_leaves_the_cursor_on_the_edge(self):
        # a line twice the width of the screen fills its final row as
        # well, so the wrap is pending there exactly as it is on a line
        # that never wrapped at all
        screen = TerminalScreen(height=3, width=5).feed('abcdefghij')

        self.assertEqual((screen.row, screen.column), (2, 5))
        self.assertTrue(screen.pending)

    def test_a_carried_line_is_written_over_what_the_row_below_held(self):
        screen = TerminalScreen(height=2, width=5).feed(
            py_maze.ANSI_ROW % 2 + 'zzzzz' + py_maze.ANSI_ROW % 1 + 'abcdefg')

        self.assertEqual(screen.lines(), ['abcde', 'fgzzz'])


class TestLineFillsRow(unittest.TestCase):
    # the one row ANSI_CLEAR_LINE must not be written on, measured on
    # its own: a line ends flush with the last column when its length
    # divides by the width, a wrapped line being measured by the final
    # row it is carried onto

    def test_a_line_as_long_as_the_width_fills_the_row(self):
        self.assertTrue(py_maze.line_fills_row('x' * 60, terminal_size(60, 24)))

    def test_a_line_short_of_the_width_leaves_room_beside_it(self):
        self.assertFalse(
            py_maze.line_fills_row('x' * 59, terminal_size(60, 24)))

    def test_a_wrapped_line_is_measured_by_the_row_it_ends_on(self):
        size = terminal_size(60, 24)

        self.assertTrue(py_maze.line_fills_row('x' * 120, size))
        self.assertFalse(py_maze.line_fills_row('x' * 121, size))

    def test_an_empty_line_fills_nothing(self):
        # it occupies its row without writing to any column of it, so
        # the wipe is both wanted there and harmless: wiping a blank
        # row is how a frame gives a row up
        self.assertFalse(py_maze.line_fills_row('', terminal_size(60, 24)))

    def test_a_stream_with_no_terminal_has_no_last_column(self):
        self.assertFalse(py_maze.line_fills_row('x' * 60, None))

    def test_a_terminal_measured_at_no_columns_fills_nothing(self):
        # terminal_size can report a width of zero, and a modulus by it
        # would raise rather than answer
        self.assertFalse(py_maze.line_fills_row('x' * 60, terminal_size(0, 24)))


class TestAFrameLineAsWideAsTheConsole(unittest.TestCase):
    # ANSI_CLEAR_LINE follows every line of a frame so that a shorter
    # line never leaves the tail of a longer one beside it. On the one
    # row a line fills to the last column there is no tail to clear,
    # and the escape is not harmless there: the console leaves the
    # cursor on that column with the wrap still pending rather than
    # past it, and `\x1b[K` erases from where the cursor stands, so it
    # took the character just written.
    #
    # Read off a real console at 1.0.0a7: at 60 columns the plain
    # controls line lost its full stop and at 79 the quest line lost
    # its own, 59, 61, 78 and 80 columns all being correct. Those are
    # the widths each line was shortened to fit, so each landed on the
    # one width that broke it.

    HEAD = 'head'

    def drawn(self, line, columns):
        # draw a two line frame on a console of a given width and read
        # the second line back off it
        #
        # Args:
        #     line: The last line of the frame, the one measured here
        #     columns: Columns the console holds
        #
        # Returns:
        #     str: The line as the console holds it, joined back up from
        #     the rows it was carried onto

        size = terminal_size(columns, 40)
        screen = TerminalScreen(width=columns).feed(
            py_maze.frame_text([self.HEAD, line], home=True, size=size))

        return ''.join(row.ljust(columns)
                       for row in screen.lines()[1:]).rstrip()

    def test_a_line_as_wide_as_the_console_keeps_its_last_character(self):
        for columns in (10, 20, 60, 79):
            line = 'x' * (columns - 1) + 'z'

            self.assertEqual(self.drawn(line, columns), line,
                             'a %d character line on %d columns'
                             % (columns, columns))

    def test_it_keeps_it_at_one_column_narrower_where_the_line_wraps(self):
        line = 'x' * 59 + 'z'

        self.assertEqual(self.drawn(line, 59), line)

    def test_it_keeps_it_at_one_column_wider_where_the_line_does_not(self):
        line = 'x' * 59 + 'z'

        self.assertEqual(self.drawn(line, 61), line)

    def test_a_wrapped_line_ending_flush_keeps_its_last_character_too(self):
        # the final row of a wrapped line is full as well when the
        # length divides by the width, and it is the only row the
        # escape ever follows
        line = 'x' * 119 + 'z'

        self.assertEqual(self.drawn(line, 60), line)

    def test_the_controls_lines_survive_the_console_they_fit_exactly(self):
        # by name and by length both, so shortening either line again
        # moves the test with it rather than leaving it asserting a
        # width nothing is drawn at any more
        #
        # CONTROLS_LINE is 60 characters as of 1.0.0a7, where it lost
        # the word "Press" the quest line had already dropped, and
        # 1.0.0a29 restates the pairing. That is the claim
        # TestTheVersionsTheCommentsCredit is anchored on, and the
        # second version is why it can be: the roll moves the oldest
        # entries into a file no clone has, so a claim credited to the
        # entry recording a change goes unreadable the day that entry
        # ages out of the changelog
        for name, columns in (('CONTROLS_LINE', 60),
                              ('QUEST_CONTROLS_LINE', 79)):
            line = getattr(py_maze, name)

            self.assertEqual(len(line), columns,
                             '%s is %d characters, not %d'
                             % (name, len(line), columns))
            self.assertEqual(self.drawn(line, columns), line,
                             '%s on %d columns' % (name, columns))

    def test_the_full_stop_is_the_character_each_of_them_was_losing(self):
        for name in ('CONTROLS_LINE', 'QUEST_CONTROLS_LINE'):
            line = getattr(py_maze, name)

            self.assertTrue(line.endswith('.'), '%s ends mid sentence' % name)
            self.assertTrue(self.drawn(line, len(line)).endswith('.'),
                            '%s lost its full stop' % name)

    def test_the_escape_is_left_off_only_the_line_that_fills_its_row(self):
        size = terminal_size(60, 40)
        full, short = 'x' * 60, 'y' * 10
        frame = py_maze.frame_text([short, full], home=True, size=size)

        self.assertIn(short + py_maze.ANSI_CLEAR_LINE, frame)
        self.assertNotIn(full + py_maze.ANSI_CLEAR_LINE, frame)

    def test_a_redrawn_shorter_line_still_clears_the_tail_beside_it(self):
        # what the escape is there for in the first place, so leaving
        # it off a filled row must not reach the case it was added for
        size = terminal_size(60, 40)
        longer, shorter = 'x' * 60, 'y' * 10
        screen = TerminalScreen(width=60)

        screen.feed(py_maze.frame_text([self.HEAD, longer], home=True,
                                       size=size))
        screen.feed(py_maze.frame_diff([self.HEAD, longer],
                                       [self.HEAD, shorter], size=size))

        self.assertEqual(screen.lines()[1], shorter)

    def test_a_whole_frame_redrawn_over_a_filled_row_clears_it_as_well(self):
        size = terminal_size(60, 40)
        longer, shorter = 'x' * 60, 'y' * 10
        screen = TerminalScreen(width=60)

        screen.feed(py_maze.frame_text([self.HEAD, longer], home=True,
                                       size=size))
        screen.feed(py_maze.frame_text([self.HEAD, shorter], home=True,
                                       size=size))

        self.assertEqual(screen.lines()[1], shorter)

    def test_a_filled_row_redrawn_over_a_shorter_line_is_whole(self):
        # the other order, where the escape is the one being left off
        size = terminal_size(60, 40)
        longer, shorter = 'x' * 60, 'y' * 10
        screen = TerminalScreen(width=60)

        screen.feed(py_maze.frame_text([self.HEAD, shorter], home=True,
                                       size=size))
        screen.feed(py_maze.frame_diff([self.HEAD, shorter],
                                       [self.HEAD, longer], size=size))

        self.assertEqual(screen.lines()[1], longer)

    def test_a_stream_with_no_terminal_still_wipes_every_line(self):
        # there is no last column to end flush with, so nothing changes
        # for output that has been redirected
        frame = py_maze.frame_text([self.HEAD, 'x' * 60], home=True)

        self.assertIn('x' * 60 + py_maze.ANSI_CLEAR_LINE, frame)


class TestTheRowAWrappedLineIsCarriedOnto(unittest.TestCase):
    # a frame is a list of lines and a screen is a grid of rows, and a
    # console carries a line longer than it is wide onto the row below.
    # A line addressed by its place in the list therefore lands a row
    # high from the first wrapped line onward, and the line following a
    # wrapped one was written on the row the wrap was sitting on.
    #
    # Read off a real console at 1.0.0a8: `--mode quest
    # --collectibles 9` draws a 47 character tally, and on a 39 column
    # console the row holding `tems 0/3` came back as 39 spaces.
    # MazeGame.frame ends ['end', status, '', controls], so the blank
    # spacer follows the tally, and a blank line is not exempt from the
    # clear-line escape - line_fills_row returns False for an empty
    # line by design - so the escape was written at column 0 of the
    # wrap's row and erased it whole.
    #
    # frame_height already measured a frame in rows rather than lines
    # and got this right. frame_diff simply never asked it.

    # the mode, the collectible count and the console width, as each
    # row of the fault was read off the console
    WIDTHS = (('quest', 9, 39), ('quest', 9, 29), ('quest', 9, 24),
              ('quest', 9, 20), ('plain', 9, 29), ('plain', 9, 20),
              ('chase', 9, 29), ('chase', 9, 20))

    def foot(self, mode, collectibles):
        # the foot of a play screen, in the shape MazeGame.frame ends
        # with: the end marker, the tally, a blank spacer and the
        # controls line
        #
        # Returns:
        #     list: The four lines, as the frame builds them

        return ['end', py_maze.mode_status(mode, collectibles), '',
                py_maze.mode_controls(mode)]

    def drawn(self, lines, columns, whole=True, previous=None):
        # draw a frame on a console of a given width and read the rows
        # of it back
        #
        # Args:
        #     lines: The frame to draw
        #     columns: Columns the console holds
        #     whole: Whether every line is written or only the ones
        #         that changed
        #     previous: The frame already on screen, which defaults to
        #         a frame of the same length sharing none of its lines
        #
        # Returns:
        #     list: The rows of the screen, top to bottom

        size = terminal_size(columns, 24)
        if previous is None:
            previous = ['stale %d' % at for at in range(len(lines))]
        screen = TerminalScreen(height=24, width=columns)

        return screen.feed(py_maze.frame_diff(previous, lines, whole=whole,
                                              size=size)).lines()

    def read(self, rows, columns, first, height):
        # join a wrapped line back up from the rows it was carried onto
        #
        # Args:
        #     rows: The rows of the screen
        #     columns: Columns the console holds
        #     first: Row the line starts on, counted from 0
        #     height: Rows the line occupies
        #
        # Returns:
        #     str: The line as the console holds it

        return ''.join(row.ljust(columns)
                       for row in rows[first:first + height]).rstrip()

    def test_every_width_here_is_one_the_tally_wraps_on(self):
        # the premise: a console wide enough for the tally has no wrap
        # to lose and says nothing about this
        for mode, collectibles, columns in self.WIDTHS:
            size = terminal_size(columns, 24)
            status = py_maze.mode_status(mode, collectibles)

            self.assertGreater(
                len(status), columns,
                '%s on %d columns does not wrap' % (mode, columns))
            self.assertGreater(py_maze.frame_height([status], size), 1)

    def test_a_wrapped_tally_is_readable_whole_off_the_screen(self):
        for mode, collectibles, columns in self.WIDTHS:
            size = terminal_size(columns, 24)
            lines = self.foot(mode, collectibles)
            status = lines[1]
            rows = self.drawn(lines, columns)

            self.assertEqual(
                self.read(rows, columns, 1,
                          py_maze.frame_height([status], size)),
                status, '%s on %d columns' % (mode, columns))

    def test_it_is_readable_off_a_difference_as_well_as_a_whole_frame(self):
        # both paths address rows the same way, so both drifted
        for mode, collectibles, columns in self.WIDTHS:
            size = terminal_size(columns, 24)
            lines = self.foot(mode, collectibles)
            status = lines[1]
            rows = self.drawn(lines, columns, whole=False)

            self.assertEqual(
                self.read(rows, columns, 1,
                          py_maze.frame_height([status], size)),
                status, '%s on %d columns' % (mode, columns))

    def test_the_spacer_and_the_controls_line_land_below_the_wrap(self):
        # what the tally was losing its row to, and where the two lines
        # under it belong instead
        columns = 39
        size = terminal_size(columns, 24)
        lines = self.foot('quest', 9)
        rows = self.drawn(lines, columns)
        under = 1 + py_maze.frame_height([lines[1]], size)

        self.assertEqual(rows[under], '')
        self.assertEqual(self.read(rows, columns, under + 1,
                                   py_maze.frame_height([lines[3]], size)),
                         lines[3])

    def test_a_line_left_alone_still_counts_the_rows_it_occupies(self):
        # the difference path skips a line that did not change, and the
        # console is holding it on every row it was drawn on: the rows
        # of a skipped line count toward where the next written line
        # goes exactly as a written one's do
        columns = 39
        size = terminal_size(columns, 24)
        lines = self.foot('quest', 9)
        screen = TerminalScreen(height=24, width=columns)

        screen.feed(py_maze.frame_diff([], lines, whole=True, size=size))
        screen.feed(py_maze.frame_diff(lines, lines[:3] + ['pressed a key'],
                                       size=size))
        rows = screen.lines()

        self.assertEqual(self.read(rows, columns, 1,
                                   py_maze.frame_height([lines[1]], size)),
                         lines[1])
        self.assertEqual(rows[1 + py_maze.frame_height([lines[1]], size) + 1],
                         'pressed a key')

    def test_the_cursor_is_parked_below_the_rows_rather_than_the_lines(self):
        columns = 39
        size = terminal_size(columns, 24)
        lines = self.foot('quest', 9)
        diff = py_maze.frame_diff([], lines, whole=True, size=size)

        self.assertTrue(diff.endswith(
            py_maze.ANSI_ROW % (py_maze.frame_height(lines, size) + 1)))

    def test_a_shorter_frame_wipes_the_rows_its_dropped_lines_held(self):
        # the wipe starts on the row below the frame's own last one,
        # which is the row the addressing above it counted to, so the
        # two agree about where the frame ends however much of it
        # wrapped
        columns = 39
        size = terminal_size(columns, 24)
        lines = self.foot('quest', 9)
        diff = py_maze.frame_diff(lines, lines[:2], size=size)
        under = py_maze.frame_height(lines[:2], size)
        dropped = py_maze.frame_height(lines[2:], size)

        # every row the two dropped lines were occupying is wiped, and
        # the cursor is parked on the first of them
        self.assertEqual(cursor_rows(diff),
                         list(range(under + 1, under + 1 + dropped))
                         + [under + 1])

    def test_the_wipe_clears_where_a_dropped_line_was_drawn(self):
        # the check above hands over two frames whose kept lines occupy
        # the same rows in both, which is where a count of the dropped
        # rows and the rows themselves are the same run. A kept line
        # that loses a wrap parts them: the row count stays right and
        # the rows it addresses are the new frame's, a row above where
        # the dropped lines are sitting
        columns = 39
        size = terminal_size(columns, 24)
        previous = ['a' * (columns + 11), 'b']
        current = ['a']
        screen = TerminalScreen(height=24, width=columns)

        screen.feed(py_maze.frame_diff([], previous, whole=True, size=size))
        screen.feed(py_maze.frame_diff(previous, current, size=size))

        self.assertEqual(screen.lines()[2], '',
                         'the dropped line is still on the row the frame '
                         'that drew it put it on')

    def test_the_wipe_leaves_a_row_the_new_frame_has_taken(self):
        # a kept line can stand taller than the one it replaces, which
        # carries the dropped lines' old rows up under the new frame. A
        # wipe reaching back to where they were drawn would erase what
        # was just written, so it starts no higher than the row the
        # addressing counted to
        columns = 39
        size = terminal_size(columns, 24)
        previous = ['a', 'b']
        current = ['c' * (columns + 11)]
        screen = TerminalScreen(height=24, width=columns)

        screen.feed(py_maze.frame_diff([], previous, whole=True, size=size))
        screen.feed(py_maze.frame_diff(previous, current, size=size))

        self.assertEqual(self.read(screen.lines(), columns, 0,
                                   py_maze.frame_height(current, size)),
                         current[0])

    def test_a_frame_with_no_terminal_to_measure_is_addressed_by_line(self):
        # output that is piped or redirected is wrapped by nothing, so
        # a line's place in the list is the row it is on
        lines = self.foot('quest', 9)
        diff = py_maze.frame_diff([], lines, whole=True)

        self.assertEqual(cursor_rows(diff), [1, 2, 3, 4, 5])


class TestTheTallyIsPaddedAtItsBreak(unittest.TestCase):
    # the controls line was padded out to the end of its row so that
    # the console's break inside a word lands on a space instead, on
    # the premise that the last line of the frame is the only one long
    # enough to be carried onto the row below. The tally disproved that
    # premise - 47 characters for a quest played with --collectibles 9,
    # which is why fit_to_terminal reserves a row for it - so on a 29
    # column console it read `collect` with its number on the row
    # below. Both lines of the foot a console can be narrower than are
    # padded now, and wrap_on_spaces hands a line back unpadded where
    # the padding would cost a row, so the rows either line occupies
    # are unchanged and the maze is fitted exactly as it was.

    def drawn(self, columns, collectibles=(1, 1)):
        # play one frame of a game holding a pickup, on a console of a
        # given width
        #
        # Returns:
        #     tuple: (the game, the rows of the screen)

        size = terminal_size(columns, 24)
        game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE),
                                collectibles=[collectibles])
        stream = io.StringIO()

        with mock.patch.object(py_maze.game, 'terminal_size',
                               return_value=size), \
                mock.patch.object(py_maze.game, 'ansi_enabled',
                                  return_value=True), \
                mock.patch.object(game, 'clear_screen'):
            game.render(stream)

        screen = TerminalScreen(height=24, width=columns)

        return game, screen.feed(stream.getvalue()).lines()

    def tally_rows(self, rows, columns, game, size):
        # the rows the tally was drawn on, read off the screen
        #
        # Returns:
        #     list: Those rows, in order

        lines = game.frame()
        first = py_maze.frame_height(lines[:-3], size)

        return rows[first:first + py_maze.frame_height([game.status()], size)]

    # the widths a 35 character tally needs two rows for and whose
    # break falls on one of the three spaces separating `moves 0` from
    # `collected 0/1`. 29 was the only width this was ever asked at,
    # and the cut there lands on the last space of the run, so the row
    # below opened on its word whether or not the run was accounted
    # for. 19 cuts on the first of the three and 20 on the second, and
    # those are the widths that leave a space leading the row below
    BROKEN_ON_A_SPACE = (19, 20, 29)

    # the names a tally gives its fields, each followed by a single
    # space and then its value. A row of a padded tally opens on one of
    # these when the break fell between two fields, and on a value when
    # it fell inside one
    TALLY_FIELDS = ('time', 'moves', 'collected', 'items')

    # the narrowest console this repository has measured. Under it no
    # cut keeps a field whole at all - `collected 0/9` is 13 characters,
    # so a row of 11 holds the name or the value and never both - and
    # the widths below the floor are asked nothing about which of the
    # two spaces the break fell on
    NARROWEST_CONSOLE = 15

    # the widths at or above that floor where a padded tally still
    # opens a row on a value rather than on the name it belongs to.
    # Cutting on the run of spaces between two fields is what keeps a
    # field whole, and at these two the last such run sits early enough
    # in the row to leave it short of the width - `time 0:00` on a 17
    # column row - so keeping the field whole would buy the tally a row
    # the console's own break never needed. The single space inside the
    # field is the better cut of the two there, and `moves` parted from
    # its count is what the row the maze keeps is worth
    A_FIELD_IS_STILL_PARTED = {17, 18}

    def test_the_tally_wraps_on_this_console_and_is_broken_on_a_space(self):
        for columns in self.BROKEN_ON_A_SPACE:
            size = terminal_size(columns, 24)
            game, rows = self.drawn(columns)
            drawn = self.tally_rows(rows, columns, game, size)

            # the premise: the tally needs two rows at this width
            self.assertEqual(len(drawn), 2,
                             'the tally did not wrap on %d columns' % columns)
            self.assertFalse(
                drawn[1].startswith(' '),
                'the break left a space leading the row below on %d '
                'columns: %r' % (columns, drawn[1]))
            self.assertTrue(
                game.status().endswith(drawn[1].rstrip()),
                '%r is not the tail of the tally on %d columns'
                % (drawn[1], columns))

    def test_no_width_leaves_a_space_leading_a_row_of_a_padded_tally(self):
        # the widths above are the ones this repository draws a tally
        # at, and they are not the only ones a console can be. Every
        # width any of them wraps on is asked here, against all four
        # shapes mode_status builds: the plain game at 19 characters, a
        # quest with no collectibles at 31, a game carrying one pickup
        # at 35, and a quest played with --collectibles 9 at 47, whose
        # four fields are separated by three spaces each and so give a
        # break three places to fall rather than one. 47 is the widest
        # the game draws rather than the widest it can - --collectibles
        # takes any count, and ten of them draws 48
        parted = set()

        for status in (py_maze.status_line(0, 0, 0, 0),
                       py_maze.status_line(0, 0, 0, 0, 0, 3),
                       py_maze.status_line(0, 0, 0, 1),
                       py_maze.status_line(0, 0, 0, 9, 0, 3)):
            for columns in range(1, len(status) + 1):
                size = terminal_size(columns, 24)
                padded = py_maze.wrap_on_spaces(status, size)

                # a line handed back unpadded is the console's own
                # break and nothing this reaches: wrap_on_spaces
                # declines the padding where it would cost a row, and
                # a break inside a word is what is left
                if padded == status:
                    continue

                rows = [padded[at:at + columns]
                        for at in range(0, len(padded), columns)]

                for below in rows[1:]:
                    self.assertFalse(
                        below.startswith(' '),
                        'a padded break left a space leading a row on %d '
                        'columns: %r' % (columns, rows))

                    # the row opens on a field's name rather than on a
                    # value, which is the break having fallen between
                    # two fields rather than inside one
                    if below.split()[0] not in self.TALLY_FIELDS:
                        parted.add(columns)

                # padding moves the break and never buys it a row
                self.assertLessEqual(
                    py_maze.frame_height([padded], size),
                    py_maze.frame_height([status], size),
                    'the tally gained a row on %d columns' % columns)

        # and the widths where it still falls inside a field are the
        # two that cannot be had without a row, named above. Asserting
        # the set rather than skipping it is what catches a width
        # joining them as well as one leaving
        self.assertEqual(
            {columns for columns in parted
             if columns >= self.NARROWEST_CONSOLE},
            self.A_FIELD_IS_STILL_PARTED,
            'the widths a padded tally parts a field from its value on '
            'have moved: %r' % sorted(parted))

    def test_the_whole_tally_is_still_on_the_screen(self):
        columns = 29
        size = terminal_size(columns, 24)
        game, rows = self.drawn(columns)
        drawn = self.tally_rows(rows, columns, game, size)

        self.assertEqual(''.join(row.ljust(columns) for row in drawn).split(),
                         game.status().split())

    def test_padding_the_tally_costs_the_maze_no_row(self):
        # wrap_on_spaces hands a line back unchanged where the padding
        # would need a row the console's own break does not, so the
        # reserve fit_to_terminal counts is the same either way
        for columns in (20, 24, 29, 39):
            size = terminal_size(columns, 24)
            status = py_maze.mode_status('quest', 9)

            self.assertEqual(
                py_maze.frame_height([py_maze.wrap_on_spaces(status, size)],
                                     size),
                py_maze.frame_height([status], size),
                'the tally gained a row on %d columns' % columns)

    def test_a_tally_that_fits_its_row_is_left_exactly_as_it_was(self):
        columns = 60
        size = terminal_size(columns, 24)
        game, rows = self.drawn(columns)

        self.assertEqual(py_maze.frame_height([game.status()], size), 1)
        self.assertEqual(self.tally_rows(rows, columns, game, size),
                         [game.status()])


class TestTheTallyThroughAPlayedGame(unittest.TestCase):
    # the two classes above draw a frame each, and one frame is not
    # where this went wrong on a console. The blank spacer and the
    # controls line are exactly the lines a difference leaves alone, so
    # which row they were addressed to told on the frames after the
    # first as much as on the first - and MazeGame.render is where the
    # padding, the fitting and the addressing meet. 1.0.0a9 was read
    # off a real conhost across a walk, a hint and the ending; this is
    # the part of that reading no console is needed for, so every
    # platform the suite runs on asks it too.
    #
    # 29 columns is the width. A game holding a pickup draws a 35
    # character tally, so it wraps, and the 60 character controls line
    # below it wraps as well: the foot stands three rows taller than it
    # has lines here, and the two lines under the tally are the ones
    # that used to be written over it.

    COLUMNS = 29

    # rows enough that fit_frame never cuts the frame, so what is read
    # back is the whole foot rather than a window onto it
    LINES = 16

    # the cell the pickup is laid on, which is what puts `collected` on
    # the tally and carries it past the last column
    PICKUP = (3, 3)

    def walk(self, keys):
        # play a route on a console narrower than the tally
        #
        # The clock is left standing, so the tally changes from one
        # frame to the next only as the player moves. Every frame is
        # still a difference the move count rewrites, and what the
        # tally should say is the same read before or after the route
        #
        # Args:
        #     keys: The route walked before the game is quit
        #
        # Returns:
        #     tuple: (the session, the screen it was played on)

        session = PlaySession(list(keys) + ['q'],
                              collectibles=[self.PICKUP])
        session.play(sizes=[terminal_size(self.COLUMNS, self.LINES)])

        return session, session.screen(height=self.LINES,
                                       width=self.COLUMNS,
                                       text=session.played())

    def foot(self, session, screen):
        # the foot of the play screen, read as the rows it occupies
        #
        # A line is joined back up from the rows the console carried it
        # onto, each padded out to the last column: a row that lost its
        # final cell reads exactly like a row that never had one once
        # it is stripped, which is the fault this is here to catch
        #
        # Returns:
        #     tuple: (the tally joined back up, the row the blank
        #     spacer landed on, the controls line joined back up)

        size = terminal_size(self.COLUMNS, self.LINES)
        rows = screen.lines()
        first = next((at for at, row in enumerate(rows)
                      if row.startswith('time ')), None)
        self.assertIsNotNone(first, 'no tally is on the screen at all')

        def held(at, line):
            tall = py_maze.frame_height([line], size)
            return ''.join(row.ljust(self.COLUMNS)
                           for row in rows[at:at + tall])

        tally = py_maze.wrap_on_spaces(session.game.status(), size)
        under = first + py_maze.frame_height([tally], size)

        return (held(first, tally), rows[under],
                held(under + 1, py_maze.wrap_on_spaces(
                    py_maze.CONTROLS_LINE, size)))

    def tally_reads(self, session, screen):
        # what the console is holding where the tally was written, with
        # the padding collapsed
        #
        # The break wrap_on_spaces moves consumes the space it falls
        # on, and the tally breaks inside a three space field
        # separator, so the whole of it survives a join: only the
        # separator is shorter by the one space the break took
        #
        # Returns:
        #     tuple: (the tally as read, the tally as the frame built it)

        held, _, _ = self.foot(session, screen)

        return (' '.join(held.split()),
                ' '.join(session.game.status().split()))

    def test_the_tally_and_the_controls_line_both_wrap_here(self):
        # the premise of every test below it: a console with room for
        # either line has no wrap to lose and says nothing about this
        session, _ = self.walk([])
        size = terminal_size(self.COLUMNS, self.LINES)
        frame = session.game.frame()

        self.assertGreater(len(session.game.status()), self.COLUMNS)
        self.assertGreater(len(py_maze.CONTROLS_LINE), self.COLUMNS)
        self.assertEqual(py_maze.frame_height(frame, size), len(frame) + 3)

    def test_the_whole_tally_is_there_before_a_key_is_pressed(self):
        session, screen = self.walk([])
        read, built = self.tally_reads(session, screen)

        self.assertEqual(read, built)

    def test_the_whole_tally_is_still_there_after_a_route(self):
        # every frame after the first is drawn as a difference, and the
        # lines landing under the tally are the ones a difference skips
        session, screen = self.walk(TestMazeGame.ROUTE[:-1])
        read, built = self.tally_reads(session, screen)

        self.assertEqual(read, built)

    def test_the_whole_tally_is_still_there_after_a_hint(self):
        session, screen = self.walk(['h'])
        read, built = self.tally_reads(session, screen)

        self.assertEqual(read, built)

    def test_the_spacer_and_the_controls_line_land_below_the_tally(self):
        # the row directly under the tally's last row is blank, and the
        # controls line starts on the row after that - whole, which is
        # asked of the cells rather than of a join: the controls line
        # breaks on a single space between words, so a join reads
        # `'h' fora hint` however right the screen is
        size = terminal_size(self.COLUMNS, self.LINES)
        padded = py_maze.wrap_on_spaces(py_maze.CONTROLS_LINE, size)

        for keys in ([], ['h'], TestMazeGame.ROUTE[:-1]):
            session, screen = self.walk(keys)
            _, spacer, controls = self.foot(session, screen)

            self.assertEqual(spacer.strip(), '')
            self.assertEqual(controls, padded.ljust(
                py_maze.frame_height([padded], size) * self.COLUMNS))

    def test_nothing_scrolled_the_screen(self):
        # a frame carried onto the bottom row takes the screen up a
        # row, which is the fault the row addressing is built over
        for keys in ([], ['h'], TestMazeGame.ROUTE[:-1]):
            _, screen = self.walk(keys)

            self.assertEqual(screen.scrolls, 0)


class TestPlayScreenOnAScreenItFills(unittest.TestCase):
    # 2.2.5 drew only the lines that changed, addressing each by an
    # absolute screen row on the understanding that frame line 1 sits on
    # screen row 1. The first frame used to break that understanding as
    # it was drawn: its last line ended with a newline, which on the
    # bottom row scrolled the screen up one, and every redraw after it
    # wrote a row below the line it was replacing. The maze was left
    # holding rows of older frames and never repaired, because only
    # changed lines are ever written again.

    def walk(self, keys, short=0):
        # play a route and read back the screen it was played on
        #
        # Args:
        #     keys: The route walked before the game is quit
        #     short: Rows fewer than the frame the screen holds, 0 for a
        #         screen the frame fills exactly
        #
        # Returns:
        #     tuple: (the session, the screen it left)

        session = PlaySession(list(keys) + ['q']).play()

        return session, session.screen(height=session.rows() - short,
                                       text=session.played())

    def test_a_fitted_maze_fills_an_even_terminal_exactly(self):
        # the size is not an unlucky one: RENDER_ROW_OVERHEAD reserves
        # exactly the lines the frame adds around the maze and no row
        # for the cursor below it, so a maze capped to a terminal with
        # an even number of rows draws a frame as tall as the screen
        for rows in (24, 26, 28, 30):
            _, height = py_maze.fit_to_terminal(
                9, 99, size=terminal_size(80, rows), stream=io.StringIO())

            self.assertEqual(height * 2 + 1 + py_maze.RENDER_ROW_OVERHEAD,
                             rows, "a maze fitted to %d rows" % rows)

    def test_the_first_frame_does_not_scroll_the_screen_it_fills(self):
        session, screen = self.walk([])

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(screen.lines(), session.game.frame())

    def test_the_game_writes_no_newline_to_scroll_the_screen_with(self):
        session, _ = self.walk(TestMazeGame.ROUTE[:-1] + ['h'])

        self.assertNotIn('\n', session.played())

    def test_the_screen_still_matches_the_frame_after_a_route(self):
        session, screen = self.walk(TestMazeGame.ROUTE[:-1])

        self.assertEqual(screen.lines(), session.game.frame())

    def test_no_row_of_an_older_frame_is_left_on_the_maze(self):
        # the fault a player saw: rows the redraw wrote a line too low,
        # leaving the row above them holding a frame that had gone
        session, screen = self.walk(TestMazeGame.ROUTE[:-1])
        game = session.game

        self.assertEqual(
            screen.lines()[1:1 + len(game.maze)],
            py_maze.maze_lines(game.maze, [(py_maze.PLAYER_MARKER,
                                            {(game.player_x, game.player_y)})]))

    def test_a_hint_leaves_no_marker_behind_on_a_screen_it_fills(self):
        session, screen = self.walk(['h'])

        self.assertNotIn(py_maze.HINT_MARKER,
                         ''.join(screen.lines()[1:1 + len(session.game.maze)]))

    def test_a_frame_taller_than_the_screen_keeps_the_rows_it_has_true(self):
        # a maze the terminal has no room for cannot be drawn whole, and
        # fit_to_terminal says so rather than shrinking it below the
        # smallest maze there is. The rows there is room for still hold
        # the frame's own lines, and the bottom row holds its last one,
        # because a row addressed below the screen lands on the last row
        # rather than scrolling the screen to reach it
        session, screen = self.walk(TestMazeGame.ROUTE[:-1], short=1)
        frame = session.game.frame()

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(screen.lines()[:-1], frame[:len(frame) - 2])
        self.assertEqual(screen.lines()[-1], frame[-1])


class TestPlayScreenOnANarrowTerminal(unittest.TestCase):
    # CONTROLS_LINE is 60 characters and is the last line of the frame,
    # and fit_to_terminal measures only the maze against the terminal's
    # columns, so any terminal narrower than that wraps it. A frame
    # carrying a wrapped line stands a row taller than it has lines, and
    # on a screen the frame fills that is a row the screen does not
    # have: 2.2.6 drew the frame anyway and the write of its last line
    # took the screen up before a key had been pressed, every step
    # drifting the picture a row further from the truth.
    #
    # fit_frame measures the frame in screen rows now rather than in
    # lines, so the row the wrap needs is paid for out of the maze
    # window the way a reserve already is. Nothing scrolls, the start
    # marker keeps the first row of the screen, and what the narrow
    # terminal costs is one row of maze.
    #
    # 50 columns is the width read here. The controls line lost the
    # word "Press" in 1.0.0a7 and fits a 60 column console exactly, so
    # 60 is no longer a width anything wraps at and the class needs one
    # that is narrower than the line rather than one that used to be

    COLUMNS = 50

    def walk(self, keys):
        # play a route on a terminal too narrow for the controls line
        #
        # Args:
        #     keys: The route walked before the game is quit
        #
        # Returns:
        #     tuple: (the session, the screen it was played on)

        session = PlaySession(list(keys) + ['q'])
        rows = session.rows()
        session.play(sizes=[terminal_size(self.COLUMNS, rows)])

        return session, session.screen(height=rows, width=self.COLUMNS,
                                       text=session.played())

    def cut(self, session):
        # the frame as the game draws it on this console: the last line
        # padded so the console breaks it on a space, then cut to the
        # rows there are
        #
        # Returns:
        #     list: The lines of the frame, as fit_frame hands them back

        game = session.game
        size = terminal_size(self.COLUMNS, session.rows())
        frame = game.frame()
        frame[-1] = py_maze.wrap_on_spaces(frame[-1], size)

        return py_maze.fit_frame(frame, size, focus=game.player_y)

    def fitted(self, session):
        # what a frame whose last line wraps leaves on a screen it
        # fills: the frame cut by the row the wrap needs, read back as
        # the rows the screen carries it on. The whole of the frame is
        # there, start marker and foot together, one row of maze short
        #
        # Returns:
        #     list: The rows the screen should be holding

        lines = self.cut(session)
        foot = lines[-1]

        return lines[:-1] + [foot[at:at + self.COLUMNS]
                             for at in range(0, len(foot), self.COLUMNS)]

    def test_the_controls_line_is_wider_than_the_terminal(self):
        # the premise of every test below it, so a change to either
        # number is caught here rather than read as a passing redraw
        self.assertGreater(len(py_maze.CONTROLS_LINE), self.COLUMNS)

    def test_the_first_frame_gives_up_a_maze_row_to_its_wrapped_foot(self):
        session, screen = self.walk([])
        frame = session.game.frame()

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(screen.lines()[0], frame[0])
        self.assertEqual(screen.lines(), self.fitted(session))

    def test_the_frame_as_cut_is_exactly_as_tall_as_the_screen(self):
        # the row the wrap costs is given up once and no more: the
        # frame is cut to the rows there are rather than below them
        session, _ = self.walk([])
        size = terminal_size(self.COLUMNS, session.rows())
        lines = py_maze.fit_frame(session.game.frame(), size,
                                  focus=session.game.player_y)

        self.assertEqual(py_maze.frame_height(lines, size), session.rows())
        self.assertEqual(len(lines), len(session.game.frame()) - 1)

    def test_the_screen_still_holds_the_frame_after_a_route(self):
        # every frame is drawn whole here, since a frame carrying a
        # wrapped line cannot be repaired a changed line at a time
        session, screen = self.walk(TestMazeGame.ROUTE[:-1])

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(screen.lines(), self.fitted(session))

    def test_no_row_of_an_older_frame_is_left_on_the_maze(self):
        session, screen = self.walk(TestMazeGame.ROUTE[:-1])
        game = session.game
        drawn = py_maze.maze_lines(
            game.maze, [(py_maze.PLAYER_MARKER,
                         {(game.player_x, game.player_y)})])
        window = screen.lines()[1:len(game.maze)]

        # a row of maze paid for the wrap, so what is on screen is a
        # window one row short of the maze - and every row of it is a
        # row of the maze as it stands now, in order and unbroken
        self.assertEqual(len(window), len(drawn) - 1)
        self.assertIn('\n'.join(window), '\n'.join(drawn))

    def test_a_hint_leaves_no_marker_behind(self):
        session, screen = self.walk(['h'])

        self.assertNotIn(py_maze.HINT_MARKER,
                         ''.join(screen.lines()[1:len(session.game.maze)]))

    def test_the_end_marker_says_the_maze_goes_on_below_the_window(self):
        # start and end are the only labels on a play screen, and a
        # player reads them as naming the two ends of the maze. With
        # the player at the top the window stops short of the bottom,
        # and the bottom wall is where the exit is: a bare "end" there
        # says the maze ends at an interior corridor row
        session, screen = self.walk([])
        lines = self.cut(session)
        maze = session.game.maze
        window = len(lines) - py_maze.FRAME_HEAD_ROWS - py_maze.FRAME_FOOT_ROWS

        self.assertLess(window, len(maze), 'the window has to be a cut one')
        self.assertEqual(lines[-py_maze.FRAME_FOOT_ROWS],
                         py_maze.cut_marker('end', len(maze) - window,
                                            py_maze.CUT_BELOW))
        self.assertIn('end %d row' % (len(maze) - window),
                      ''.join(screen.lines()))

    def test_the_start_marker_says_the_maze_goes_on_above_the_window(self):
        # walked far enough down, the window leaves the top of the maze
        # behind instead, and the entrance goes with it
        session, _ = self.walk(TestMazeGame.ROUTE[:-1])
        lines = self.cut(session)
        maze = session.game.maze
        window = len(lines) - py_maze.FRAME_HEAD_ROWS - py_maze.FRAME_FOOT_ROWS
        above = session.game.player_y - window // 2

        self.assertGreater(above, 0, 'the window has to have moved down')
        self.assertEqual(lines[0], py_maze.cut_marker('start', above,
                                                      py_maze.CUT_ABOVE))

    def test_a_console_with_rows_to_spare_reads_as_it_always_did(self):
        # the change is to two rows that were being printed anyway, and
        # only where the window stops short of an edge. A frame that
        # fits is handed back untouched
        session = PlaySession(['q'])
        rows = session.rows()
        size = terminal_size(self.COLUMNS, rows + 4)
        frame = session.game.frame()
        frame[-1] = py_maze.wrap_on_spaces(frame[-1], size)

        fitted = py_maze.fit_frame(frame, size, focus=0)

        self.assertEqual(fitted, frame)
        self.assertEqual(fitted[0], 'start')
        self.assertEqual(fitted[-py_maze.FRAME_FOOT_ROWS], 'end')

    def test_the_marked_frame_is_still_the_height_of_the_screen(self):
        # whatever the markers were replaced with, the frame is fitted
        # to the rows there are and nothing takes the screen up
        for keys in ([], ['h'], TestMazeGame.ROUTE[:-1]):
            with self.subTest(keys=keys):
                session, screen = self.walk(keys)
                size = terminal_size(self.COLUMNS, session.rows())

                self.assertEqual(py_maze.frame_height(self.cut(session), size),
                                 session.rows())
                self.assertEqual(screen.scrolls, 0)

    def test_no_tail_of_the_controls_line_outlives_its_head(self):
        # a frame carrying a wrapped line stands a row taller than it
        # has lines, and the wipe that clears the rows a shorter frame
        # gave up was counted in lines at both ends. So it stopped a
        # row short of the old frame's last row and the second row of
        # the controls line survived: quitting left " quit." on the
        # bottom of the screen, under the summary, with nothing above
        # it.
        #
        # It takes the ending to show, which is why 1108 tests passed
        # with it in place: every test above replays session.played(),
        # which stops at the last frame the player was looking at
        session = PlaySession(['q'])
        rows = session.rows()
        size = terminal_size(self.COLUMNS, rows)
        session.play(sizes=[size])
        screen = session.screen(height=rows, width=self.COLUMNS,
                                text=session.output.getvalue())
        lines = screen.lines()

        padded = py_maze.wrap_on_spaces(py_maze.CONTROLS_LINE, size)
        head, tail = padded[:self.COLUMNS], padded[self.COLUMNS:]
        heads = [at for at, line in enumerate(lines) if line == head]

        self.assertTrue(tail, 'the controls line does not wrap here')
        for at in [at for at, line in enumerate(lines) if line == tail]:
            self.assertIn(at - 1, heads,
                          'row %d holds the tail of the controls line with '
                          'nothing above it' % at)

    def test_the_bottom_of_the_screen_belongs_to_the_ending(self):
        # the companion to it: what the stale row was below. The last
        # thing written is the ending, so the last row anything reached
        # is a row of the ending rather than a row of the frame
        session = PlaySession(['q'])
        rows = session.rows()
        session.play(sizes=[terminal_size(self.COLUMNS, rows)])
        screen = session.screen(height=rows, width=self.COLUMNS,
                                text=session.output.getvalue())
        written = [line for line in screen.lines() if line.strip()]
        ending = [line for line in session.game.ending(py_maze.QUIT_MESSAGE)
                  if line.strip()]

        self.assertTrue(ending, 'the ending prints nothing at all')
        self.assertIn(written[-1], ending)

    def test_nothing_is_over_wiped_where_no_line_wrapped(self):
        # both ends of the wipe are rows now, and on a console nothing
        # wraps on, a frame's rows are its lines: the frame and the
        # ending under it are left exactly as they were drawn
        session = PlaySession(['q'])
        rows = session.rows() + 6
        columns = len(py_maze.CONTROLS_LINE) + 10
        session.play(sizes=[terminal_size(columns, rows)])
        screen = session.screen(height=rows, width=columns,
                                text=session.output.getvalue())
        lines = screen.lines()
        frame = session.game.frame()
        ending = session.game.ending(py_maze.QUIT_MESSAGE)

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(lines[:len(frame)], frame)
        self.assertEqual(lines[len(frame):len(frame) + len(ending)], ending)

    def test_the_ending_starts_below_the_row_the_frame_wrapped_onto(self):
        # the third site the line count was read as a row count: a
        # redraw parks the cursor under the frame, and under was the
        # frame's line count rather than its height. The two wrongs
        # cancelled on every console where the frame and the ending
        # wrapped by the same number of rows, which is most of them -
        # the park sat high by what the frame wrapped and handed the
        # ending back the rows its own wrap cost.
        #
        # This console is the case they do not cover: 50 columns wraps
        # the 60 character controls line and wraps nothing of the
        # ending, so a park counted in lines lands on the row the
        # controls line was carried onto and the ending is printed over
        # it
        session = PlaySession(['q'])
        rows = 24
        size = terminal_size(self.COLUMNS, rows)
        session.play(sizes=[size])
        screen = session.screen(height=rows, width=self.COLUMNS,
                                text=session.output.getvalue())
        lines = screen.lines()
        frame = session.game.frame()
        frame[-1] = py_maze.wrap_on_spaces(frame[-1], size)
        ending = session.game.ending(py_maze.QUIT_MESSAGE)
        drawn = frame[:-1] + [frame[-1][at:at + self.COLUMNS]
                              for at in range(0, len(frame[-1]),
                                              self.COLUMNS)]

        # the premise: the frame wraps here and the ending does not
        self.assertEqual(py_maze.frame_height(frame, size), len(frame) + 1)
        self.assertEqual(py_maze.frame_height(ending, size), len(ending))

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(lines[:len(drawn)], drawn)
        self.assertEqual(lines[len(drawn):len(drawn) + len(ending)], ending)

    def test_the_wrapped_controls_line_breaks_on_a_space(self):
        # the console breaks on the column, so the line is padded out to
        # the end of the row and the next word starts the row below
        session, screen = self.walk([])
        rows = [line for line in screen.lines() if line.strip()]
        tail = rows[-1]

        self.assertTrue(py_maze.CONTROLS_LINE.endswith(tail),
                        '%r is not the tail of the controls line' % tail)
        self.assertFalse(tail.startswith(' '),
                         'the break fell inside a word: %r' % tail)


class TestRenderAcrossAResize(unittest.TestCase):
    # nothing tells the game its window was resized, and a resize moves
    # every line of the frame off the row it was written to. Measuring
    # the terminal once a frame is what notices; drawing the frame whole
    # is what puts it back

    SIZE = terminal_size(80, 40)

    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def render(self, size):
        # draw one frame on a terminal of a given size
        #
        # Args:
        #     size: What the game measures the terminal as, or None for
        #         output with no terminal behind it at all
        #
        # Returns:
        #     str: Everything drawing that frame cost

        stream = io.StringIO()
        with mock.patch.object(py_maze.game, 'terminal_size',
                               return_value=size), \
                mock.patch.object(py_maze.game, 'ansi_enabled',
                                  return_value=True), \
                mock.patch.object(self.game, 'clear_screen'):
            self.game.render(stream)

        return stream.getvalue()

    def whole(self, size=None):
        # Returns:
        #     list: The rows a frame drawn whole addresses, the row it
        #     parks the cursor on included. Each line is addressed by
        #     its own index; the park is below the frame's height, which
        #     is a row further down than its last line whenever a line
        #     of it wrapped
        #
        # Args:
        #     size: The console the frame is read on, or None for one
        #         wide enough that no line of it wraps

        frame = self.game.frame()

        return (list(range(1, len(frame) + 1)) +
                [py_maze.frame_height(frame, size) + 1])

    def test_a_still_screen_on_a_still_terminal_is_left_alone(self):
        self.render(self.SIZE)

        self.assertEqual(self.render(self.SIZE), '')

    def test_a_resize_redraws_every_row_though_no_line_of_it_changed(self):
        self.render(self.SIZE)
        drawn = self.render(terminal_size(80, 30))

        self.assertEqual(cursor_rows(drawn), self.whole())
        self.assertIn(py_maze.CONTROLS_LINE, drawn)

    def test_a_terminal_that_only_lost_columns_is_a_resize_too(self):
        self.render(self.SIZE)
        drawn = self.render(terminal_size(70, 40))

        self.assertEqual(cursor_rows(drawn), self.whole())

    def test_the_frame_after_a_resize_is_back_to_drawing_what_changed(self):
        self.render(self.SIZE)
        self.render(terminal_size(80, 30))
        self.game.move_player(0, 1)
        drawn = self.render(terminal_size(80, 30))

        self.assertTrue(drawn)
        self.assertNotIn(py_maze.CONTROLS_LINE, drawn)

    def test_a_frame_wider_than_the_terminal_is_drawn_whole_every_time(self):
        narrow = terminal_size(len(py_maze.CONTROLS_LINE) - 1, 40)
        self.render(narrow)
        self.game.move_player(0, 1)
        drawn = self.render(narrow)

        # the line goes out padded to the end of the row it wraps on,
        # so the console breaks it at a space rather than inside a word
        self.assertEqual(cursor_rows(drawn), self.whole(narrow))
        self.assertIn(py_maze.wrap_on_spaces(py_maze.CONTROLS_LINE, narrow),
                      drawn)

    def test_a_terminal_dragged_wider_wipes_the_row_its_wrap_was_on(self):
        # a console narrower than the controls line carries the line
        # onto the row below, and widening the console takes that row
        # back: the frame standing on it is the shorter of the two, and
        # the tail of the line is still on the row it gave up. The
        # redraw addresses every row of the new frame and parks the
        # cursor on the one below it, and a park clears nothing, so
        # that tail outlives the resize and reads under whatever the
        # end of the game prints there
        narrow = terminal_size(len(py_maze.CONTROLS_LINE) - 1, 40)
        self.render(narrow)
        gave_up = py_maze.frame_height(self.game.frame(), narrow)
        drawn = self.render(terminal_size(80, 40))

        self.assertEqual(gave_up, len(self.game.frame()) + 1,
                         'the narrow frame has to have wrapped a line')
        self.assertIn(py_maze.ANSI_ROW % gave_up + py_maze.ANSI_CLEAR_LINE,
                      drawn)

    def test_a_frame_that_wraps_and_changed_nothing_writes_nothing(self):
        # the wrap does its damage as the frame is written, so a frame
        # with nothing to say leaves the screen where it is rather than
        # scrolling it to repair a scroll it has not caused yet
        narrow = terminal_size(len(py_maze.CONTROLS_LINE) - 1, 40)
        self.render(narrow)

        self.assertEqual(self.render(narrow), '')

    def test_output_with_no_terminal_behind_it_draws_what_changed(self):
        # piped output has no size to compare against and no last column
        # to run past, so the redraw is the one it always was
        self.render(None)
        self.game.move_player(0, 1)
        drawn = self.render(None)

        self.assertTrue(drawn)
        self.assertNotIn(py_maze.CONTROLS_LINE, drawn)


class TestRenderAfterAWrappingFrame(unittest.TestCase):
    # the frame after a wrapping one need not wrap itself. In quest mode
    # the guide's answer is 104 characters and the controls line that
    # takes its row back is 79, so at 100 columns the answer wraps and
    # its replacement does not: the answer's frame took the screen up a
    # row, and the frame bringing the controls line back was drawn a
    # changed line at a time onto rows that had all moved. What that
    # left on screen was two tallies, one of them stale and frozen, and
    # the answer stranded on the blank spacer's row - the spacer never
    # changes from one frame to the next, so the diff never wrote it and
    # never cleared it, and asking again repaired none of it.
    #
    # The doubt is carried a frame further than the wrap, since it is
    # the frame already on screen whose rows moved and the frame
    # replacing it cannot tell that from its own lines

    SIZE = terminal_size(100, 40)
    WRAPPING = 'a' * (SIZE.columns + 4)
    FITTING = 'b' * (SIZE.columns - 4)

    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def render(self, controls):
        # draw one frame whose controls line is the text given, standing
        # in for the guide's answer and the line that replaces it
        #
        # Returns:
        #     str: Everything drawing that frame cost

        stream = io.StringIO()
        with mock.patch.object(py_maze.game, 'terminal_size',
                               return_value=self.SIZE), \
                mock.patch.object(py_maze.game, 'ansi_enabled',
                                  return_value=True), \
                mock.patch.object(self.game, 'controls',
                                  return_value=controls), \
                mock.patch.object(self.game, 'clear_screen'):
            self.game.render(stream)

        return stream.getvalue()

    def rows(self):
        # Returns:
        #     list: Every row of the frame there is to draw
        return list(range(1, len(self.game.frame()) + 1))

    def wiped(self):
        # the row a wrapping frame's last line was carried onto. The
        # frame that replaces it stands one row shorter, and what is
        # printed over a row writes across it rather than clearing it,
        # so that row is cleared before the redraw rather than left
        # holding the tail of the line that wrapped
        #
        # Returns:
        #     list: The rows the wipe addresses, ahead of the redraw

        return [len(self.game.frame()) + 1]

    def test_the_two_stand_in_lines_straddle_the_last_column(self):
        # the premise: one of them wraps on this console and the other
        # does not, which is the pair the fault needs
        self.assertGreater(len(self.WRAPPING), self.SIZE.columns)
        self.assertLessEqual(len(self.FITTING), self.SIZE.columns)

    def test_a_frame_that_wraps_is_drawn_whole(self):
        drawn = self.render(self.WRAPPING)

        self.assertEqual(cursor_rows(drawn)[:-1], self.rows())

    def test_the_frame_after_a_wrapping_one_is_drawn_whole_as_well(self):
        # the fault: this frame does not wrap, so nothing in its own
        # lines says the rows beneath it have moved
        self.render(self.WRAPPING)
        drawn = self.render(self.FITTING)

        self.assertEqual(cursor_rows(drawn)[:-1], self.wiped() + self.rows())

    def test_the_frame_after_that_is_drawn_a_changed_line_at_a_time(self):
        # the doubt is carried one frame, not kept for good: a screen
        # put back whole is a screen that can be repaired line by line
        # again, which is what keeps a still controls line still
        self.render(self.WRAPPING)
        self.render(self.FITTING)
        self.game.move_player(0, 1)
        drawn = self.render(self.FITTING)

        # the maze row the player left, the row it stepped onto, and the
        # tally that counted the step
        self.assertEqual(cursor_rows(drawn)[:-1], [2, 3, 8])

    def test_a_wrapping_frame_that_changed_nothing_still_writes_nothing(self):
        # the wrap does its damage as the frame is written, so a frame
        # with nothing to say leaves the screen where it is - and the
        # doubt stands, because nothing has been written over it
        self.render(self.WRAPPING)

        self.assertEqual(self.render(self.WRAPPING), '')
        self.assertEqual(cursor_rows(self.render(self.FITTING))[:-1],
                         self.wiped() + self.rows())


class TestRenderOnAShortenedConsole(unittest.TestCase):
    # a console shortened below the height of the play screen clamps
    # every row address past its last onto its last, so the foot of the
    # frame - the end marker, the tally, the spacer and the controls
    # line - was written over itself on the bottom row and the player
    # read whichever of them went out last. The maze rows below the fold
    # were not drawn at all, the player standing on one of them included

    SIZE = terminal_size(80, 10)
    SHORT = terminal_size(80, 7)
    ROUTE = [(0, 1), (1, 0), (1, 0), (0, 1), (0, 1), (0, 1)]

    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def render(self, size):
        # draw one frame on a console of a given size
        #
        # Returns:
        #     str: Everything drawing that frame cost

        stream = io.StringIO()
        with mock.patch.object(py_maze.game, 'terminal_size',
                               return_value=size), \
                mock.patch.object(py_maze.game, 'ansi_enabled',
                                  return_value=True), \
                mock.patch.object(self.game, 'clear_screen'):
            self.game.render(stream)

        return stream.getvalue()

    def screen(self, size):
        # Returns:
        #     TerminalScreen: What one frame drawn on that console left

        return TerminalScreen(size.lines, size.columns).feed(self.render(size))

    def test_the_frame_the_console_holds_is_the_frame_it_is_sent(self):
        # the premise: the play screen is taller than this console
        self.assertGreater(len(self.game.frame()), self.SHORT.lines)

    def test_no_row_past_the_last_one_is_ever_addressed(self):
        drawn = cursor_rows(self.render(self.SHORT))[:-1]

        self.assertEqual(drawn, list(range(1, self.SHORT.lines + 1)))

    def test_the_foot_of_the_screen_is_still_on_the_screen(self):
        lines = self.screen(self.SHORT).lines()
        window = self.SHORT.lines - py_maze.RENDER_ROW_OVERHEAD

        # the window stops short of the bottom of the maze here, so the
        # end marker names the rows under it rather than claiming the
        # maze ends on the row above it
        self.assertEqual(lines[0], 'start')
        self.assertEqual(lines[-4],
                         py_maze.cut_marker('end',
                                            len(self.game.maze) - window,
                                            py_maze.CUT_BELOW))
        self.assertIn('moves', lines[-3])
        self.assertEqual(lines[-2], '')
        self.assertEqual(lines[-1], py_maze.CONTROLS_LINE)

    def test_the_screen_is_not_scrolled_by_the_frame_that_fills_it(self):
        self.assertEqual(self.screen(self.SHORT).scrolls, 0)

    def test_the_player_is_drawn_however_little_of_the_maze_is(self):
        # the window follows the row being played on, so a player near
        # the bottom of the maze is on screen rather than below the fold
        for dx, dy in self.ROUTE:
            self.game.move_player(dx, dy)
        shown = self.screen(self.SHORT).lines()[1:self.SHORT.lines - 4]

        self.assertEqual(len(shown), 2)
        self.assertEqual(''.join(shown).count(py_maze.PLAYER_MARKER), 1)

    def test_a_console_that_shrank_wipes_no_row_it_no_longer_has(self):
        # the rows the shorter frame gives up went with the console, so
        # wiping them would land on the bottom row and take the controls
        # line off it
        self.render(self.SIZE)
        drawn = self.render(self.SHORT)

        self.assertEqual(cursor_rows(drawn)[:-1],
                         list(range(1, self.SHORT.lines + 1)))
        self.assertIn(py_maze.CONTROLS_LINE, drawn)

    def test_a_console_given_its_rows_back_draws_the_whole_frame(self):
        self.render(self.SHORT)
        drawn = self.render(self.SIZE)

        self.assertEqual(cursor_rows(drawn)[:-1],
                         list(range(1, len(self.game.frame()) + 1)))
        self.assertIn(py_maze.CONTROLS_LINE, drawn)

    def test_a_console_tall_enough_is_drawn_exactly_as_before(self):
        self.assertEqual(self.screen(self.SIZE).lines(), self.game.frame())


class TestPlayScreenReplay(unittest.TestCase):
    # the partial redraw is judged by what it leaves on the screen, so
    # these drive the loop to its end and read the screen back rather
    # than checking a single call to render

    def test_walking_into_a_wall_draws_nothing_at_all(self):
        # the entrance has walls to its left, its right and above it, so
        # none of these steps is taken and none is counted
        session = PlaySession(['a', 'w', 'd', 'a', 'q']).play()

        for index in range(4):
            self.assertEqual(session.after(index), [],
                             "a blocked step must not repaint anything")
        self.assertEqual(session.game.moves, 0)

    def test_the_tally_is_redrawn_when_the_clock_moved_on(self):
        # the status line is the one thing a blocked step can change
        session = PlaySession(['a', 'a', 'q'], ticking=True).play()
        blocked = ''.join(session.after(0) + session.after(1))

        self.assertEqual(cursor_rows(blocked),
                         [8, session.park(), 8, session.park()])
        self.assertNotIn(py_maze.CONTROLS_LINE, blocked)

    def test_a_hint_and_its_removal_light_only_the_hinted_row(self):
        # both the hint going up and the hint coming down used to redraw
        # the whole screen
        session = PlaySession(['h', 'q']).play()
        lit, unlit = session.after(0)

        self.assertIn(py_maze.HINT_MARKER, lit)
        self.assertEqual(cursor_rows(lit), [3, session.park()])
        self.assertEqual(cursor_rows(unlit), [3, session.park()])
        self.assertNotIn(py_maze.CONTROLS_LINE, lit + unlit)

    def test_a_hint_leaves_no_marker_behind(self):
        session = PlaySession(['h', 'q']).play()

        self.assertNotIn(py_maze.HINT_MARKER, ''.join(session.maze_rows()))

    def test_the_screen_matches_the_frame_after_a_route(self):
        session = PlaySession(TestMazeGame.ROUTE[:-1] + ['q']).play()

        self.assertEqual(session.screen().lines()[:session.rows()],
                         session.game.frame())

    def test_a_route_leaves_exactly_one_player_on_the_maze(self):
        session = PlaySession(TestMazeGame.ROUTE[:-1] + ['q']).play()
        marks = sum(row.count(py_maze.PLAYER_MARKER)
                    for row in session.maze_rows())

        self.assertEqual(marks, 1)

    def test_a_collectible_walked_over_is_wiped_from_the_screen(self):
        session = PlaySession(TestMazeGame.ROUTE[:-1] + ['q'],
                              collectibles=[(2, 1)]).play()

        self.assertEqual(session.game.collected, 1)
        self.assertNotIn(py_maze.COLLECTIBLE_MARKER,
                         ''.join(session.maze_rows()))

    def test_a_collectible_not_walked_over_is_still_drawn(self):
        session = PlaySession(['s', 'q'], collectibles=[(3, 3)]).play()

        self.assertIn(py_maze.COLLECTIBLE_MARKER,
                      ''.join(session.maze_rows()))

    def test_the_first_frame_wipes_what_the_run_printed_before_it(self):
        # the prompt asking whether to play must not survive above the
        # maze once the maze is drawn
        session = PlaySession(['q']).play()
        screen = TerminalScreen().feed("Would you like to play? y\n" +
                                       session.output.getvalue())

        self.assertEqual(screen.wipes, 1)
        self.assertEqual(screen.lines()[0], 'start')

    def test_the_win_banner_and_summary_land_under_the_maze(self):
        # the cursor is parked below the frame after a partial redraw,
        # so what the end of the game prints lands under it
        session = PlaySession(TestMazeGame.ROUTE + ['x']).play()
        lines = session.screen().lines()

        self.assertEqual(lines[:session.rows()], session.game.frame())
        self.assertIn('Time', '\n'.join(lines[session.rows():]))
        self.assertIn('Moves', '\n'.join(lines[session.rows():]))

    def test_the_won_maze_still_shows_the_player_on_the_exit(self):
        session = PlaySession(TestMazeGame.ROUTE + ['x']).play()

        self.assertEqual(session.maze_rows(), py_maze.maze_lines(
            session.game.maze, [(py_maze.PLAYER_MARKER, {(3, 4)})]))

    def test_quitting_prints_its_message_under_the_maze(self):
        session = PlaySession(['s', 'q']).play()
        lines = session.screen().lines()

        self.assertEqual(lines[:session.rows()], session.game.frame())
        self.assertIn('Thanks for playing!',
                      '\n'.join(lines[session.rows():]))

    def test_a_terminal_that_prints_escapes_still_plays_the_game(self):
        # the old behaviour, which flickers and is meant to: every frame
        # is written whole with the screen wiped before it
        session = PlaySession(['s', 'd', 'a', 'q']).play(homed=False,
                                                         wipe=True)
        written = session.output.getvalue()

        self.assertEqual(session.wipe.call_count, 4)
        self.assertNotIn('\x1b', written)
        self.assertEqual(written.count(py_maze.CONTROLS_LINE), 4)
        self.assertEqual(session.game.moves, 3)
        self.assertIn('Thanks for playing!', written)


class TestTheClockKeepsItsOwnTime(unittest.TestCase):
    # the time and the moves are two tallies on one line, and the time
    # only ever moved when the moves were asked to: the loop waited for
    # a keypress however long it took, so a player standing still
    # watched a clock that had stopped. The loop waits a moment instead,
    # and draws again when the moment passes with nothing pressed

    def test_the_loop_waits_only_a_moment_for_a_key(self):
        session = PlaySession(['q']).play()

        self.assertEqual(session.timeouts, [py_maze.TICK_SECONDS])

    def test_the_win_screen_waits_for_a_key_however_long_it_takes(self):
        # there is nothing left to draw while it waits, so a deadline
        # there would be a loop spinning over a game that has finished
        session = PlaySession(TestMazeGame.ROUTE + ['x']).play()

        self.assertIsNone(session.timeouts[-1])
        self.assertEqual(session.timeouts[:-1],
                         [py_maze.TICK_SECONDS] * len(TestMazeGame.ROUTE))

    def test_a_wait_that_ran_out_moves_the_clock_and_nothing_else(self):
        # None is the reader saying nobody pressed anything, and only
        # the status line has anything new on it
        session = PlaySession([None, None, 'q'], ticking=True).play()
        ticked = ''.join(session.after(0) + session.after(1))

        self.assertEqual(cursor_rows(ticked),
                         [8, session.park(), 8, session.park()])
        self.assertNotIn(py_maze.CONTROLS_LINE, ticked)
        self.assertEqual(session.game.moves, 0)

    def test_the_tally_a_tick_redraws_is_the_time_it_reached(self):
        session = PlaySession([None, 'q'], ticking=True).play()

        self.assertIn(py_maze.status_line(1, 0), ''.join(session.after(0)))

    def test_a_tick_the_clock_did_not_turn_over_on_draws_nothing(self):
        # the status line counts whole seconds and the loop comes back
        # four times a second, so three ticks in four have nothing to say
        session = PlaySession([None, 'q']).play()

        self.assertEqual(session.after(0), [])

    def test_neither_tally_moves_the_other(self):
        # a step into a wall counts no move and a second with nothing
        # pressed counts no move either, and both are still seconds
        session = PlaySession([None, 'a', None, 'q'], ticking=True).play()

        self.assertEqual(session.game.moves, 0)
        self.assertEqual(session.game.elapsed(), 4)


class TestGameKeyReading(unittest.TestCase):
    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def test_no_deadline_waits_for_a_key_however_long_it_takes(self):
        with mock.patch.object(py_maze.game, 'read_key',
                               return_value='w') as reader:
            self.assertEqual(self.game.get_key(), 'w')

        reader.assert_called_once_with()

    def test_a_deadline_goes_to_the_reader_that_takes_one(self):
        with mock.patch.object(py_maze.game, 'read_key_timed',
                               return_value=None) as reader:
            self.assertIsNone(self.game.get_key(py_maze.TICK_SECONDS))

        reader.assert_called_once_with(py_maze.TICK_SECONDS)


class TestPlayScreenReplayOnAGeneratedMaze(unittest.TestCase):
    # the hand-built maze is five rows, so the screen is checked against
    # a generated one at the size a player would see, and after every
    # keypress rather than only once the route is walked

    KEYS = {(0, -1): 'w', (0, 1): 's', (-1, 0): 'a', (1, 0): 'd'}

    def setUp(self):
        random.seed(2024)
        self.session = PlaySession([],
                                   grid=py_maze.MazeGenerator(8, 6).generate())

    def route(self, game):
        # Returns:
        #     list: A keypress for each step of the solution

        path = py_maze.solve_maze(game.maze, (game.player_x, game.player_y),
                                  (game.end_x, game.end_y))
        return [self.KEYS[(after[0] - cell[0], after[1] - cell[1])]
                for cell, after in zip(path, path[1:])]

    def test_the_screen_tracks_the_frame_at_every_step_of_the_route(self):
        session = self.session
        keys = self.route(session.game)
        self.assertGreater(len(keys), 15, "a route worth calling long")

        session.keys = keys + ['x']
        session.play()
        screen = session.screen()

        self.assertTrue(session.game.check_win())
        self.assertEqual(screen.lines()[:session.rows()],
                         session.game.frame())
        self.assertEqual(sum(row.count(py_maze.PLAYER_MARKER)
                             for row in session.maze_rows()), 1)

    def test_a_step_costs_a_fraction_of_a_whole_frame(self):
        # what the change bought: a step writes the two maze rows it
        # touched and the tally rather than the whole screen
        session = self.session
        keys = self.route(session.game)
        session.keys = keys + ['x']
        session.play()

        # the whole frame is the second write, after the wipe. The last
        # step is left out of the average because the banner and the
        # summary are printed while it is still being charged for
        whole = len(session.writes[1])
        walked = keys[:-1]
        drawn = sum(len(''.join(session.after(index)))
                    for index in range(len(walked)))

        self.assertLess(drawn / len(walked), whole / 2)


class TestVersion(unittest.TestCase):
    # the documents that describe the version scheme, as against the
    # entries that merely use it: all three told a reader the project
    # was on semantic versioning while __version__ was a PEP 440
    # pre-release counter
    SCHEME_DOCUMENTS = (CHANGELOG_PATH, CONTRIBUTING_PATH, DEVELOPMENT_PATH)

    def test_the_version_is_an_unreleased_pre_release(self):
        # py_maze is published to no registry, so the version has to
        # carry a pre-release marker rather than read as a release.
        # The whole string is matched: an unanchored `^\d+\.\d+\.\d+`
        # passes for a bare `1.0.0`, which is the one thing the version
        # must not say. One number after the marker is all PEP 440
        # allows, which is why no size is encoded here
        self.assertRegex(py_maze.__version__, r'^\d+\.\d+\.\d+(?:a|b|rc)\d+$')

    def test_the_documents_name_the_scheme_the_version_is_in(self):
        # the version string and the prose describing it are the pair
        # that has to agree. The span is read rather than the file,
        # which also makes a scheme section that has been renamed away
        # or deleted a failure here: scheme_prose() comes back empty
        for path in self.SCHEME_DOCUMENTS:
            with self.subTest(document=os.path.basename(path)):
                self.assertIn('PEP 440', scheme_prose(path))

    def test_no_scheme_document_weighs_a_change_as_a_version_step(self):
        # the drift the test above was written for and could not see:
        # "PEP 440" stays in the file while a sentence beside it reaches
        # for "patch" or "minor" out of habit, which is advice a single
        # counter cannot carry out. Presence of a link is satisfied by a
        # link, so the absence of the vocabulary is read as well, and
        # only a weight named on its own counts - version_weights_named()
        # carries why the three together are the one allowed shape
        for path in self.SCHEME_DOCUMENTS:
            with self.subTest(document=os.path.basename(path)):
                self.assertEqual(
                    version_weights_named(scheme_prose(path)), [],
                    'the counter advances by one whatever the size of the '
                    'change, and the size goes in the changelog entry')

    def test_the_road_map_weighs_no_section_as_a_version_step(self):
        # TODO.md is not one of SCHEME_DOCUMENTS and does not join them:
        # it describes no scheme and carries no PEP 440 link to hold it
        # to. It is read here instead, because its section intros are the
        # prose a run acts on before it writes a version, which makes it
        # the document where this drift costs most - thirteen of them
        # told a run to move a number 1.0.0aN has nowhere to put. Only
        # the road map's own prose is read, so the items under
        # `## Current` that quote the drift in order to describe it, and
        # the archived ones under `## Complete`, are left out. The block
        # is read through version_weights_named_by_line(), so a section
        # that denies the three the way the scheme documents do is
        # allowed it even where the wrap puts "major" on the next line
        named = ['TODO.md:%d names a %s' % (number, weight)
                 for number, weight
                 in version_weights_named_by_line(road_map_prose())]

        self.assertEqual(named, [],
                         'a section intro says what finishing its items '
                         'does to the counter, and the size of the change '
                         'is written in the changelog entry')

    def test_every_road_map_section_opens_with_prose(self):
        # the second reader the check above needs to mean anything.
        # road_map_prose() was read by that one assertion and compared
        # against `[]`, so an empty result passed it: rewrite the
        # section intros as blockquotes, indent them under their
        # headings, or rename `## Current` out of WORKING_SECTIONS, and
        # the weight check reports zero weights and stays green. The
        # scheme documents have had that reader all along - scheme_prose()
        # coming back empty fails the PEP 440 check, because the two read
        # the same span - and the road map had none. The prose this file
        # is held to is the prose a run reads before it writes a version,
        # so a guard that passes once that prose stops being read is the
        # one way the check fails quietly
        #
        # Read section by section rather than over the file, so an intro
        # that was deleted or reshaped fails by the name of its section,
        # and subsection by subsection as well - a section holding one
        # answered for both otherwise, and `## Gameplay Enhancements`
        # losing its paragraph was green while `### New Game Modes` kept
        # the one under it
        silent = [title for title, prose in road_map_sections() if not prose]

        self.assertEqual(silent, [],
                         'a road map section opens with a paragraph saying '
                         'what it covers, and that paragraph is what the '
                         'weight check above reads')
        self.assertTrue(road_map_prose(),
                        'the road map carries no prose for the weight check '
                        'above to read')

    def test_the_changelog_documents_the_version(self):
        # the manifest reads __version__, so the changelog is the one
        # other place the number has to agree - and it has to agree with
        # the entry a run just wrote rather than with any heading in the
        # file. Reading every heading stopped requiring that on the one
        # release it matters most for: the counter climbs to a `1.0.0`
        # the old scheme already spent, so the 2025 entry would have
        # satisfied the check in the release's own place. An `Unreleased`
        # heading is not a candidate either, which is why the dated
        # entries alone are read
        dated = [entry for entry in changelog_entries() if entry.date]

        self.assertTrue(dated, 'the changelog carries no dated entry at all')
        self.assertEqual(dated[0].version, py_maze.__version__,
                         'the newest dated entry is the version the '
                         'package is on')

    def test_the_changelog_writes_its_dated_entries_newest_first(self):
        # the order the check above depends on and assumed: dated[0] is
        # the first dated entry in file order, and the newest only
        # because Keep a Changelog writes a file newest-first. Nothing
        # held the file to it. A run appending its entry at the bottom
        # failed that check with "the newest dated entry is the version
        # the package is on", which sends a reader after an entry that
        # is present and misplaced, and two entries swapped anywhere
        # below the first were reported by nothing at all
        #
        # The dates are ISO, so they compare as they are written. Two
        # entries may share a day - a version is not owed one of its own
        dated = [entry for entry in changelog_entries() if entry.date]
        out_of_order = ['CHANGELOG.md:%d is dated %s, below %s'
                        % (entry.number, entry.date, above.date)
                        for above, entry in zip(dated, dated[1:])
                        if entry.date > above.date]

        self.assertEqual(out_of_order, [],
                         'the dated entries descend by date, which is the '
                         'order the check above reads the newest entry from')

    def test_the_changelog_heads_every_entry_one_of_the_two_shapes(self):
        # a version with the date it was written, or the dateless
        # `## [Unreleased]`. CONTRIBUTING.md sends documentation and
        # chore work to the second, and the file had never carried one
        # and nothing recognized one, so the first run to take that
        # advice wrote a shape the repository had not seen
        #
        # This is the check written to catch a third shape, and the
        # pattern it reads with used to accept any text in brackets as
        # the version - so `## [TBD]`, `## [next]` and a heading whose
        # date was forgotten were all the third shape, passing. The
        # vocabulary is named at CHANGELOG_HEADING instead, the one
        # label outside the two shapes with it, so a label coined later
        # is reported here until it is written down there
        unread = ['CHANGELOG.md:%d' % entry.number
                  for entry in changelog_entries() if entry.version is None]

        self.assertEqual(unread, [],
                         'an entry heading reads `## [x.y.z] - YYYY-MM-DD`, '
                         '`## [%s]` with neither, or the named `## [%s]`'
                         % (UNRELEASED_ENTRY, SEMVER_FINAL_ENTRY))

    def test_an_unreleased_heading_stands_dateless_above_the_entries(self):
        # one heading holds everything waiting for a number, it carries
        # no date because there is no release day to give it, and it
        # sits above the entries the way Keep a Changelog puts it. None
        # at all is the ordinary state: it is there only while something
        # is waiting
        entries = changelog_entries()
        waiting = [entry for entry in entries
                   if entry.version == UNRELEASED_ENTRY]

        self.assertLessEqual(len(waiting), 1,
                             'one heading holds all of the work that has '
                             'no number yet')

        for entry in waiting:
            self.assertIsNone(entry.date,
                              'nothing under this heading has a release '
                              'day to be dated by')
            self.assertEqual(entry.number, entries[0].number,
                             'the work with no number yet goes above the '
                             'entries that have one')

    def test_the_manifest_reads_the_module_version(self):
        # pyproject.toml single-sources the version from py_maze
        content = read_project_file(MANIFEST_PATH)

        self.assertIn('dynamic = ["version"]', content)
        self.assertIn('version = { attr = "py_maze.__version__" }', content)


class TestMazeDimension(unittest.TestCase):
    def test_accepts_the_minimum_and_above(self):
        self.assertEqual(py_maze.maze_dimension('2'), 2)
        self.assertEqual(py_maze.maze_dimension('30'), 30)

    def test_rejects_values_below_the_minimum(self):
        for value in ['1', '0', '-5']:
            with self.assertRaises(argparse.ArgumentTypeError) as caught:
                py_maze.maze_dimension(value)

            self.assertIn('at least 2 cells', str(caught.exception))

    def test_rejects_non_numeric_values(self):
        with self.assertRaises(argparse.ArgumentTypeError) as caught:
            py_maze.maze_dimension('wide')

        self.assertIn('whole number', str(caught.exception))


# Reads a command line the way main() does, without running anything.
class ParserRunner:
    def parse(self, argv):
        return py_maze.build_parser().parse_args(argv)

    def parse_error(self, argv):
        # Returns:
        #     str: Whatever argparse wrote to stderr before exiting

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as caught:
                self.parse(argv)

        self.assertEqual(caught.exception.code, 2)
        return stderr.getvalue()


class TestBuildParser(ParserRunner, unittest.TestCase):
    def test_defaults(self):
        # the size now comes from the difficulty preset, so the options
        # themselves default to "not given"
        args = self.parse([])

        self.assertEqual((args.width, args.height), (None, None))
        self.assertEqual(args.difficulty, py_maze.DEFAULT_DIFFICULTY)
        self.assertIsNone(args.seed)
        self.assertFalse(args.solve)
        self.assertFalse(args.animate)

    def test_the_default_maze_is_still_nine_by_eleven(self):
        # the normal preset is the size py_maze has always generated
        self.assertEqual(py_maze.resolve_dimensions(self.parse([])), (9, 11))

    def test_difficulty_chooses_a_preset_size(self):
        for name, size in py_maze.DIFFICULTIES.items():
            args = self.parse(['--difficulty', name])

            self.assertEqual(py_maze.resolve_dimensions(args), size)

    def test_difficulty_short_flag(self):
        args = self.parse(['-d', 'hard'])

        self.assertEqual(args.difficulty, 'hard')

    def test_an_unknown_difficulty_is_rejected(self):
        message = self.parse_error(['-d', 'nightmare'])

        self.assertIn('nightmare', message)

    def test_seed_is_a_number_when_it_reads_as_one(self):
        for flag in ['--seed', '-s']:
            self.assertEqual(self.parse([flag, '2024']).seed, 2024)

    def test_seed_can_be_text(self):
        self.assertEqual(self.parse(['--seed', 'winter']).seed, 'winter')

    def test_solve_and_animate_are_off_until_asked_for(self):
        for flags, solve, animate in [(['--solve'], True, False),
                                      (['-S'], True, False),
                                      (['--animate'], False, True),
                                      (['-a'], False, True),
                                      (['-S', '-a'], True, True)]:
            args = self.parse(flags)

            self.assertEqual((args.solve, args.animate), (solve, animate))

    def test_documented_short_flags(self):
        # the README example: -w for width, capital -H for height
        args = self.parse(['-w', '20', '-H', '30'])

        self.assertEqual((args.width, args.height), (20, 30))

    def test_long_flags(self):
        args = self.parse(['--width', '4', '--height', '6'])

        self.assertEqual((args.width, args.height), (4, 6))

    def test_lowercase_h_is_help_not_height(self):
        # argparse reserves -h, which is why the README uses -H
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as caught:
                self.parse(['-h'])

        self.assertEqual(caught.exception.code, 0)
        self.assertIn('usage:', stdout.getvalue())

    def test_width_below_minimum_is_rejected(self):
        message = self.parse_error(['-w', '1'])

        self.assertIn('at least 2 cells', message)

    def test_height_below_minimum_is_rejected(self):
        message = self.parse_error(['-H', '0'])

        self.assertIn('at least 2 cells', message)

    def test_non_numeric_dimension_is_rejected(self):
        message = self.parse_error(['--width', 'big'])

        self.assertIn('whole number', message)

    def test_version_flag_reports_the_package_version(self):
        # -V, because -v is left free for a future verbose option
        for flag in ['--version', '-V']:
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                with self.assertRaises(SystemExit) as caught:
                    self.parse([flag])

            self.assertEqual(caught.exception.code, 0)
            self.assertIn(py_maze.__version__, stdout.getvalue())
            self.assertIn('py_maze', stdout.getvalue())


class TestAlgorithmOption(ParserRunner, unittest.TestCase):
    def test_it_defaults_to_recursive_backtracking(self):
        # a bare run carves the maze it has always carved
        self.assertEqual(self.parse([]).algorithm, py_maze.DEFAULT_ALGORITHM)

    def test_either_flag_chooses_an_algorithm(self):
        for flag in ['--algorithm', '-A']:
            for name in py_maze.ALGORITHMS:
                self.assertEqual(self.parse([flag, name]).algorithm, name)

    def test_an_unknown_algorithm_is_rejected(self):
        message = self.parse_error(['-A', 'spiral'])

        self.assertIn('spiral', message)

    def test_the_summary_names_every_algorithm_and_what_it_carves(self):
        summary = py_maze.algorithm_summary()

        for name, note in py_maze.ALGORITHM_NOTES.items():
            self.assertIn(name, summary)
            self.assertIn(note, summary)

    def test_the_help_describes_the_algorithms(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            with self.assertRaises(SystemExit):
                self.parse(['-h'])

        for name in py_maze.ALGORITHMS:
            self.assertIn(name, stdout.getvalue())


class TestBraidOption(ParserRunner, unittest.TestCase):
    def test_no_dead_ends_are_opened_until_the_option_is_given(self):
        self.assertEqual(self.parse([]).braid, 0.0)

    def test_the_bare_flag_opens_all_of_them(self):
        for flag in ['--braid', '-b']:
            self.assertEqual(self.parse([flag]).braid, 1.0)

    def test_a_share_is_read_as_a_number(self):
        self.assertEqual(self.parse(['--braid', '0.25']).braid, 0.25)
        self.assertEqual(self.parse(['-b', '1']).braid, 1.0)
        self.assertEqual(self.parse(['-b', '0']).braid, 0.0)

    def test_a_share_outside_none_to_all_is_rejected(self):
        for value in ['-0.5', '1.5', '2']:
            message = self.parse_error(['--braid', value])

            self.assertIn('from 0 to 1', message)

    def test_a_share_that_is_not_a_number_is_rejected(self):
        message = self.parse_error(['--braid', 'most'])

        self.assertIn('share of the dead ends', message)


class TestModeOption(ParserRunner, unittest.TestCase):
    def test_a_bare_run_plays_the_game_it_always_has(self):
        self.assertEqual(self.parse([]).mode, py_maze.DEFAULT_MODE)
        self.assertEqual(py_maze.DEFAULT_MODE, py_maze.PLAIN_MODE)

    def test_every_mode_there_is_can_be_named(self):
        for name in py_maze.MODES:
            with self.subTest(mode=name):
                self.assertEqual(self.parse(['--mode', name]).mode, name)
                self.assertEqual(self.parse(['-m', name]).mode, name)

    def test_a_mode_nothing_answers_to_is_refused(self):
        # a name no mode answers to, which is what this asks about.
        # 'quest' stood here until quest mode was built, which is the
        # trap a stand-in taken from the roadmap sets
        message = self.parse_error(['--mode', 'labyrinth'])

        self.assertIn('labyrinth', message)

    def test_the_help_text_lists_the_modes_that_exist(self):
        help_text = ' '.join(py_maze.build_parser().format_help().split())

        for name in py_maze.MODES:
            with self.subTest(mode=name):
                self.assertIn(name, help_text)
                self.assertIn(py_maze.MODE_NOTES[name], help_text)

    def test_the_help_text_says_which_options_belong_to_which_mode(self):
        summary = py_maze.mode_summary()

        for name, owned in py_maze.MODE_OPTIONS.items():
            with self.subTest(mode=name):
                for option in owned:
                    self.assertIn(option, summary)

    def test_the_registry_is_the_shape_the_others_are(self):
        # a mode is an entry here rather than a branch in main(), which
        # is what lets quest mode join the list without editing --mode
        self.assertEqual(set(py_maze.MODES), set(py_maze.MODE_NOTES))
        self.assertEqual(py_maze.game_mode(py_maze.CHASE_MODE),
                         py_maze.chase_game)
        self.assertEqual(py_maze.game_mode(py_maze.PLAIN_MODE),
                         py_maze.plain_game)
        self.assertEqual(py_maze.game_mode(py_maze.QUEST_MODE),
                         py_maze.quest_game)

    def test_a_mode_no_game_answers_to_is_refused_by_name(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.game_mode('labyrinth')

        self.assertIn('labyrinth', str(caught.exception))

    def test_every_mode_names_the_controls_line_its_game_prints(self):
        # the one fact about a mode that is asked twice: a game answers
        # it from the quest it holds, and the mode answers it before
        # there is a game to ask, because the line decides how many
        # rows the foot of the play screen occupies and so how tall a
        # maze a console can show whole. The two have to agree, and
        # this is what stops them drifting
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()

        for name in sorted(py_maze.MODES):
            with self.subTest(mode=name):
                self.assertEqual(py_maze.mode_controls(name),
                                 py_maze.game_mode(name)(grid).controls())

    def test_a_mode_adding_no_key_of_its_own_gets_the_plain_line(self):
        # the table lists the modes that print something else, the way
        # MODE_OPTIONS lists the ones that own an option
        for name in sorted(set(py_maze.MODES) - set(py_maze.MODE_CONTROLS)):
            with self.subTest(mode=name):
                self.assertEqual(py_maze.mode_controls(name),
                                 py_maze.CONTROLS_LINE)

    def test_the_quest_line_is_the_one_quest_mode_names(self):
        self.assertEqual(py_maze.mode_controls(py_maze.QUEST_MODE),
                         py_maze.QUEST_CONTROLS_LINE)

    def test_a_mode_no_controls_line_answers_to_is_refused_by_name(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.mode_controls('labyrinth')

        self.assertIn('labyrinth', str(caught.exception))

    def test_every_mode_names_the_status_line_its_game_first_draws(self):
        # the other fact about a mode asked twice, and for the same
        # reason: the tally is a line of the play screen's foot, the
        # foot is measured against the console's width nowhere, and a
        # maze carved without counting the rows it wraps onto is a row
        # too tall for its console. The two have to agree
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()
        collectibles = {(1, 1)}

        for name in sorted(py_maze.MODES):
            with self.subTest(mode=name):
                game = py_maze.game_mode(name)(
                    grid, collectibles,
                    quest=py_maze.place_quest(grid, py_maze.
                                              DEFAULT_QUEST_STAGES,
                                              random.Random(1)))

                self.assertEqual(
                    py_maze.mode_status(name, collectibles=len(collectibles)),
                    game.status())

    def test_a_mode_filling_no_inventory_gets_a_tally_without_one(self):
        # the table lists the modes that fill one, the way MODE_CONTROLS
        # lists the ones that print their own line
        for name in sorted(set(py_maze.MODES) - set(py_maze.MODE_ITEMS)):
            with self.subTest(mode=name):
                self.assertEqual(py_maze.mode_status(name, collectibles=9),
                                 py_maze.status_line(0, 0, 0, 9, 0, 0))
                self.assertNotIn('items', py_maze.mode_status(name))

    def test_quest_mode_puts_its_stages_on_the_tally(self):
        self.assertIn('items 0/7', py_maze.mode_status(py_maze.QUEST_MODE,
                                                       quest_stages=7))
        self.assertIn('items 0/%d' % py_maze.DEFAULT_QUEST_STAGES,
                      py_maze.mode_status(py_maze.QUEST_MODE))

    def test_a_maze_with_no_pickups_in_it_gets_no_collectible_tally(self):
        # over-reserving costs a maze row as surely as under-reserving
        # costs a console one, so the tally is the mode's own and not
        # the widest one there is
        self.assertNotIn('collected', py_maze.mode_status(py_maze.QUEST_MODE))

    def test_a_mode_no_status_line_answers_to_is_refused_by_name(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.mode_status('labyrinth')

        self.assertIn('labyrinth', str(caught.exception))

    def test_the_settings_a_mode_reads_its_item_count_from_are_tabled(self):
        # MODE_ITEMS names a setting, and a setting nothing passes is a
        # count that silently falls back to its default forever
        for name, (setting, _) in py_maze.MODE_ITEMS.items():
            with self.subTest(mode=name):
                self.assertIn(name, py_maze.MODES)
                self.assertIn('--%s' % setting.replace('_', '-'),
                              py_maze.build_parser().format_help())

    def test_every_option_a_mode_owns_is_an_option_the_parser_takes(self):
        help_text = py_maze.build_parser().format_help()

        for owned in py_maze.MODE_OPTIONS.values():
            for option in owned:
                with self.subTest(option=option):
                    self.assertIn(option, help_text)

    def test_the_plain_mode_builds_the_game_with_nothing_chasing_it(self):
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()
        game = py_maze.build_game(self.parse([]), grid)

        self.assertIsNone(game.chaser)

    def test_the_chase_mode_sets_a_chaser_on_the_entrance(self):
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()
        game = py_maze.build_game(self.parse(['-m', 'chase']), grid)

        self.assertEqual(game.chaser.cell(), py_maze.find_entrance(grid))
        self.assertFalse(game.chaser.started)

    def test_the_chase_options_reach_the_chaser(self):
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()
        game = py_maze.build_game(self.parse(
            ['-m', 'chase', '--chase-point', '80', '--chase-speed', '4']),
            grid)

        self.assertEqual(game.chaser.point, 80)
        self.assertEqual(game.chaser.speed, 4)

    def test_a_chase_option_given_to_another_mode_is_ignored(self):
        # every mode is handed every setting and reads the ones that are
        # its own, so an option for a mode not being played does no harm
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()
        game = py_maze.build_game(
            self.parse(['--chase-point', '80']), grid)

        self.assertIsNone(game.chaser)

    def test_the_game_is_handed_the_collectibles_whichever_mode(self):
        grid = py_maze.MazeGenerator(4, 4, seed=1).generate()
        for name in py_maze.MODES:
            with self.subTest(mode=name):
                game = py_maze.build_game(self.parse(['-m', name]), grid,
                                          {(1, 1)})

                self.assertEqual(game.collectibles, {(1, 1)})


class TestChaseOptions(ParserRunner, unittest.TestCase):
    # --chase-point and --chase-speed share their whole validation shape

    RANGES = {
        '--chase-point': ('chase_point', py_maze.MIN_CHASE_POINT,
                          py_maze.MAX_CHASE_POINT,
                          py_maze.DEFAULT_CHASE_POINT),
        '--chase-speed': ('chase_speed', py_maze.MIN_CHASE_SPEED,
                          py_maze.MAX_CHASE_SPEED,
                          py_maze.DEFAULT_CHASE_SPEED),
    }

    def read(self, option, value):
        # Returns:
        #     tuple: (what the option settled on, what was left on
        #     standard error while reading it)

        # the value is joined to the option with an equals sign so a
        # leading minus is read as part of it rather than as an option
        # of its own, which is how argparse reads '-inf'
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            args = self.parse(['%s=%s' % (option, value)])

        return getattr(args, self.RANGES[option][0]), stderr.getvalue()

    def test_neither_is_given_a_value_until_it_is_asked_for(self):
        args = self.parse([])

        self.assertEqual(args.chase_point, py_maze.DEFAULT_CHASE_POINT)
        self.assertEqual(args.chase_speed, py_maze.DEFAULT_CHASE_SPEED)

    def test_a_whole_number_inside_the_range_is_taken_as_it_stands(self):
        for option, (_, low, high, _default) in self.RANGES.items():
            with self.subTest(option=option):
                for value in (low, high):
                    self.assertEqual(self.read(option, str(value))[0], value)

    def test_a_value_under_the_range_resolves_to_the_bottom_of_it(self):
        for option, (_, low, _high, _default) in self.RANGES.items():
            with self.subTest(option=option):
                self.assertEqual(self.read(option, str(low - 15))[0], low)

    def test_a_value_over_the_range_resolves_to_the_top_of_it(self):
        for option, (_, _low, high, _default) in self.RANGES.items():
            with self.subTest(option=option):
                self.assertEqual(self.read(option, str(high + 15))[0], high)

    def test_a_decimal_rounds_to_the_nearest_whole_number(self):
        self.assertEqual(self.read('--chase-point', '60.4')[0], 60)
        self.assertEqual(self.read('--chase-point', '60.5')[0], 61)
        self.assertEqual(self.read('--chase-speed', '2.4')[0], 2)
        self.assertEqual(self.read('--chase-speed', '2.5')[0], 3)

    def test_a_value_that_is_not_a_number_is_a_notice_not_a_refusal(self):
        for option, (_, _low, _high, default) in self.RANGES.items():
            with self.subTest(option=option):
                settled, said = self.read(option, 'a34')

                self.assertEqual(settled, default)
                self.assertIn(option, said)
                self.assertIn('a34', said)

    def test_a_number_that_names_no_place_on_the_range_is_refused_too(self):
        for value in ('nan', 'inf', '-inf', ''):
            with self.subTest(value=value):
                settled, said = self.read('--chase-point', value)

                self.assertEqual(settled, py_maze.DEFAULT_CHASE_POINT)
                self.assertIn('--chase-point', said)

    def test_the_notice_leaves_standard_output_to_the_maze(self):
        # a quiet run's output is read by another program, and a notice
        # about an option it was given is not part of the maze
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            self.parse(['--chase-speed', 'fast'])

        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('fast', stderr.getvalue())

    def test_the_run_carries_on_as_though_the_option_were_not_given(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            args = self.parse(['--mode', 'chase', '--chase-point', 'a34'])

        self.assertEqual(args.mode, 'chase')
        self.assertEqual(args.chase_point, py_maze.DEFAULT_CHASE_POINT)


class TestSeed(unittest.TestCase):
    def generate(self, seed):
        return py_maze.MazeGenerator(5, 6, seed=seed).generate()

    def test_the_same_seed_carves_the_same_maze(self):
        self.assertEqual(self.generate(2024), self.generate(2024))

    def test_different_seeds_carve_different_mazes(self):
        # a 5 by 6 maze has far too many shapes for two seeds to collide
        self.assertNotEqual(self.generate(2024), self.generate(2025))

    def test_a_text_seed_is_repeatable_too(self):
        self.assertEqual(self.generate('winter'), self.generate('winter'))
        self.assertNotEqual(self.generate('winter'), self.generate('summer'))

    def test_the_generator_records_its_seed(self):
        self.assertEqual(py_maze.MazeGenerator(3, 3, seed=7).seed, 7)
        self.assertIsNone(py_maze.MazeGenerator(3, 3).seed)

    def test_a_seeded_generator_leaves_the_shared_random_alone(self):
        # seeding the module would make every later maze repeat as well
        random.seed(11)
        expected = random.random()

        random.seed(11)
        self.generate(2024)

        self.assertEqual(random.random(), expected)

    def test_without_a_seed_the_shared_random_is_used(self):
        random.seed(3)
        first = py_maze.MazeGenerator(5, 6).generate()
        random.seed(3)
        second = py_maze.MazeGenerator(5, 6).generate()

        self.assertEqual(first, second)


class TestRegenerating(unittest.TestCase):
    # generate() used to carve into whatever the last call had left in
    # the grid, so a second maze from the same generator was the first
    # one with more walls knocked out of it

    def openings(self, grid):
        # Returns:
        #     int: How many cells of the grid can be stood on
        return len(list(py_maze.open_cells(grid)))

    def test_a_seeded_generator_carves_the_same_maze_again(self):
        generator = py_maze.MazeGenerator(6, 6, seed=2024)
        first = [row[:] for row in generator.generate()]

        self.assertEqual(generator.generate(), first)

    def test_each_call_hands_back_a_grid_of_its_own(self):
        # the caller's maze must not change under it when another is made
        generator = py_maze.MazeGenerator(4, 4, seed=7)
        first = generator.generate()
        second = generator.generate()

        self.assertIsNot(first, second)

    def test_an_unseeded_generator_carves_a_whole_maze_every_time(self):
        # a maze carved over the last one has more open cells than a
        # maze of that size has, whatever the random numbers did
        expected = self.openings(py_maze.MazeGenerator(8, 8).generate())
        generator = py_maze.MazeGenerator(8, 8)

        for _ in range(3):
            self.assertEqual(self.openings(generator.generate()), expected)

    def test_a_regenerated_maze_is_still_solvable(self):
        generator = py_maze.MazeGenerator(8, 8)
        generator.generate()
        grid = generator.generate()

        self.assertIsNotNone(py_maze.solve_maze(grid))

    def test_the_pickups_land_where_the_seed_put_them_last_time(self):
        # place_collectibles draws from the generator's own numbers, so
        # rewinding them for the maze rewinds them for the pickups too
        generator = py_maze.MazeGenerator(6, 6, seed=99)
        grid = generator.generate()
        first = py_maze.place_collectibles(grid, 5, generator.random)
        grid = generator.generate()
        second = py_maze.place_collectibles(grid, 5, generator.random)

        self.assertEqual(first, second)

    def test_an_unseeded_generator_is_not_rewound(self):
        # there is no seed to go back to, and the shared random module
        # is nobody's to reset
        generator = py_maze.MazeGenerator(6, 6)
        generator.generate()

        self.assertIs(generator.random, random)


def passage_count(grid):
    # how many pairs of neighbouring squares a player can step between
    #
    # Args:
    #     grid: 2D list of booleans (True = wall, False = path)
    #
    # Returns:
    #     int: The number of steps there are to take, counted once each

    return sum(1 for x, y in py_maze.open_cells(grid)
               for _ in py_maze.open_neighbors(grid, x, y)) // 2


def dead_end_count(grid):
    # how many squares of a maze have one way in and no way on
    #
    # Args:
    #     grid: 2D list of booleans (True = wall, False = path)
    #
    # Returns:
    #     int: The number of dead ends inside the maze, the entrance and
    #     the exit on its border left out

    return sum(1 for x, y in py_maze.open_cells(grid)
               if 0 < x < len(grid[0]) - 1 and 0 < y < len(grid) - 1
               and sum(1 for _ in py_maze.open_neighbors(grid, x, y)) == 1)


def spanning_wall(grid):
    # whether a row or a column of the maze is wall but for one square
    #
    # That is the wall recursive division builds first: it runs the whole
    # way across and has a single gap to cross it by.
    #
    # Args:
    #     grid: 2D list of booleans (True = wall, False = path)
    #
    # Returns:
    #     bool: True when the maze has such a row or column

    lines = [row[1:-1] for row in grid[1:-1]]
    lines.extend([grid[y][x] for y in range(1, len(grid) - 1)]
                 for x in range(1, len(grid[0]) - 1))

    return any(sum(1 for square in line if not square) == 1 for line in lines)


class TestAlgorithmRegistry(unittest.TestCase):
    # one name in the registry is what an algorithm costs, so a maze can
    # be carved a new way without MazeGenerator learning anything about it

    def test_the_default_is_the_algorithm_py_maze_has_always_carved_with(self):
        self.assertEqual(py_maze.DEFAULT_ALGORITHM, 'backtracker')
        self.assertIs(py_maze.ALGORITHMS[py_maze.DEFAULT_ALGORITHM],
                      py_maze.carve_backtracker)

    def test_the_registry_holds_the_three_algorithms(self):
        self.assertEqual(sorted(py_maze.ALGORITHMS),
                         ['backtracker', 'division', 'prim'])

    def test_carver_looks_an_algorithm_up_by_name(self):
        for name, carve in py_maze.ALGORITHMS.items():
            self.assertIs(py_maze.carver(name), carve)

    def test_an_unknown_name_is_refused_and_the_message_lists_them(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.carver('spiral')

        self.assertIn('spiral', str(caught.exception))
        for name in py_maze.ALGORITHMS:
            self.assertIn(name, str(caught.exception))

    def test_the_generator_refuses_an_unknown_name_when_it_is_built(self):
        # rather than at the first generate(), which could be much later
        with self.assertRaises(ValueError):
            py_maze.MazeGenerator(4, 4, algorithm='spiral')

    def test_the_generator_records_the_algorithm_it_carves_with(self):
        self.assertEqual(py_maze.MazeGenerator(4, 4).algorithm,
                         py_maze.DEFAULT_ALGORITHM)
        self.assertEqual(
            py_maze.MazeGenerator(4, 4, algorithm='prim').algorithm, 'prim')

    def test_every_algorithm_has_a_note_for_the_help_text(self):
        self.assertEqual(sorted(py_maze.ALGORITHM_NOTES),
                         sorted(py_maze.ALGORITHMS))
        for name, note in py_maze.ALGORITHM_NOTES.items():
            self.assertTrue(note.strip(), '%s has no note' % name)

    def test_the_default_carves_the_maze_it_has_always_carved(self):
        # a bare run must not change under a caller because the carving
        # moved into a module of its own
        grid = py_maze.MazeGenerator(3, 3, seed=1).generate()

        self.assertEqual(py_maze.maze_lines(grid),
                         ['* *****',
                          '*     *',
                          '***** *',
                          '*   * *',
                          '* *** *',
                          '*     *',
                          '***** *'])


class TestCarvingAlgorithms(unittest.TestCase):
    # every algorithm answers the same question - a size and a random
    # number generator in, a carved grid out - so what a maze promises is
    # checked against all of them rather than against the default alone

    SIZES = ((2, 2), (3, 7), (9, 11), (12, 4))

    def carve(self, algorithm, width=9, height=11, seed=0):
        # Returns:
        #     list: The grid the named algorithm carves for that seed
        return py_maze.MazeGenerator(width, height, seed=seed,
                                     algorithm=algorithm).generate()

    def test_a_carver_takes_a_size_and_a_generator_and_returns_a_grid(self):
        # the interface itself: nothing is carried between calls, so the
        # function on its own is enough to carve with
        for name, carve in py_maze.ALGORITHMS.items():
            with self.subTest(algorithm=name):
                grid = carve(4, 5, random.Random(1))

                self.assertEqual(len(grid), 5 * 2 + 1)
                for row in grid:
                    self.assertEqual(len(row), 4 * 2 + 1)
                self.assertEqual(grid, carve(4, 5, random.Random(1)))

    def test_every_algorithm_carves_a_maze_of_the_size_asked_for(self):
        for name in py_maze.ALGORITHMS:
            for width, height in self.SIZES:
                with self.subTest(algorithm=name, size=(width, height)):
                    grid = self.carve(name, width, height)

                    self.assertEqual(len(grid), height * 2 + 1)
                    for row in grid:
                        self.assertEqual(len(row), width * 2 + 1)

    def test_every_algorithm_carves_a_solvable_maze(self):
        for name in py_maze.ALGORITHMS:
            for width, height in self.SIZES:
                for seed in range(4):
                    with self.subTest(algorithm=name, size=(width, height),
                                      seed=seed):
                        grid = self.carve(name, width, height, seed)

                        self.assertIsNotNone(py_maze.solve_maze(grid))

    def test_every_algorithm_opens_the_entrance_and_the_exit(self):
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                grid = self.carve(name, 5, 5)

                self.assertFalse(grid[0][1], 'the entrance is walled')
                self.assertFalse(grid[-1][-2], 'the exit is walled')

    def test_every_algorithm_seals_the_border(self):
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                grid = self.carve(name, 5, 5)
                top, bottom = grid[0], grid[-1]

                self.assertTrue(
                    all(square for x, square in enumerate(top) if x != 1))
                self.assertTrue(
                    all(square for x, square in enumerate(bottom)
                        if x != len(bottom) - 2))
                for row in grid:
                    self.assertTrue(row[0] and row[-1])

    def test_every_algorithm_leaves_every_cell_standable(self):
        width, height = 6, 5
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                grid = self.carve(name, width, height)
                reachable = find_open_cells(grid, 1, 0)

                for cell_y in range(1, height * 2, 2):
                    for cell_x in range(1, width * 2, 2):
                        self.assertFalse(grid[cell_y][cell_x])
                        self.assertIn((cell_x, cell_y), reachable)

    def test_every_algorithm_leaves_one_route_between_any_two_squares(self):
        # a connected maze with one fewer passage than it has squares is
        # a tree: there is exactly one way from anywhere to anywhere
        for name in py_maze.ALGORITHMS:
            for width, height in self.SIZES:
                for seed in range(4):
                    with self.subTest(algorithm=name, size=(width, height),
                                      seed=seed):
                        grid = self.carve(name, width, height, seed)
                        squares = len(list(py_maze.open_cells(grid)))

                        self.assertEqual(passage_count(grid), squares - 1)

    def test_no_algorithm_leaves_four_open_squares_in_a_block(self):
        # an open corner where four walls meet draws the maze as a blob
        # and lets the solver cut the corner between two corridors
        for name in py_maze.ALGORITHMS:
            for seed in range(4):
                with self.subTest(algorithm=name, seed=seed):
                    grid = self.carve(name, 8, 8, seed)

                    for y in range(len(grid) - 1):
                        for x in range(len(grid[0]) - 1):
                            self.assertTrue(
                                grid[y][x] or grid[y][x + 1] or
                                grid[y + 1][x] or grid[y + 1][x + 1],
                                'four open squares at (%d, %d)' % (x, y))

    def test_the_same_seed_carves_the_same_maze_whichever_algorithm(self):
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                self.assertEqual(self.carve(name, 6, 6, 2024),
                                 self.carve(name, 6, 6, 2024))

    def test_different_seeds_carve_different_mazes(self):
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                self.assertNotEqual(self.carve(name, 8, 8, 2024),
                                    self.carve(name, 8, 8, 2025))

    def test_the_algorithms_carve_differently_from_one_another(self):
        # an option that made no difference would not be worth having
        carved = [self.carve(name, 8, 8, 2024) for name in py_maze.ALGORITHMS]

        for first in range(len(carved)):
            for second in range(first + 1, len(carved)):
                self.assertNotEqual(carved[first], carved[second])


class TestPrimsAlgorithm(unittest.TestCase):
    def test_it_leaves_more_dead_ends_than_backtracking(self):
        # growing from the whole edge at once branches often and stops
        # short, where a backtracking walk wanders a long way before it
        # has to turn round: the same cells, cut up into more, shorter
        # dead ends and a maze that reads as more open
        for seed in range(5):
            with self.subTest(seed=seed):
                prim = py_maze.MazeGenerator(10, 10, seed=seed,
                                             algorithm='prim').generate()
                backtracker = py_maze.MazeGenerator(10, 10,
                                                    seed=seed).generate()

                self.assertGreater(dead_end_count(prim),
                                   dead_end_count(backtracker))


class TestRecursiveDivision(unittest.TestCase):
    def test_it_walls_the_maze_in_two_before_anything_else(self):
        # the first wall runs the whole way across with a single gap in
        # it, which is what dividing is. The straight corridors and the
        # squared-off rooms follow from doing that over and over
        for width, height in [(2, 2), (5, 5), (9, 11), (12, 4)]:
            for seed in range(4):
                with self.subTest(size=(width, height), seed=seed):
                    grid = py_maze.MazeGenerator(
                        width, height, seed=seed,
                        algorithm='division').generate()

                    self.assertTrue(spanning_wall(grid),
                                    'no wall runs the whole way across')


class TestBraiding(unittest.TestCase):
    def carve(self, seed=5, width=10, height=10, algorithm='backtracker'):
        # Returns:
        #     list: A freshly carved maze, with no braiding done to it
        return py_maze.MazeGenerator(width, height, seed=seed,
                                     algorithm=algorithm).generate()

    def test_no_share_leaves_the_maze_exactly_as_it_was(self):
        grid = self.carve()
        expected = [row[:] for row in grid]

        self.assertEqual(py_maze.braid_maze(grid, 0.0, random.Random(1)),
                         expected)

    def test_it_hands_back_the_grid_it_was_given(self):
        grid = self.carve()

        self.assertIs(py_maze.braid_maze(grid, 0.5, random.Random(1)), grid)

    def test_a_full_share_opens_every_dead_end(self):
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                grid = self.carve(algorithm=name)
                self.assertGreater(dead_end_count(grid), 0)

                py_maze.braid_maze(grid, 1.0, random.Random(7))

                self.assertEqual(dead_end_count(grid), 0)

    def test_half_a_share_opens_about_half_of_them(self):
        for seed in range(4):
            with self.subTest(seed=seed):
                grid = self.carve(seed=seed)
                before = dead_end_count(grid)

                py_maze.braid_maze(grid, 0.5, random.Random(seed))
                after = dead_end_count(grid)

                self.assertLess(after, before)
                self.assertAlmostEqual(after / before, 0.5, delta=0.15)

    def test_a_braided_maze_has_more_than_one_way_through(self):
        # a carved maze is a tree, one passage short of its squares. Every
        # dead end opened adds a passage without adding a square, so the
        # maze stops being a tree and starts having a route to choose
        grid = self.carve()
        py_maze.braid_maze(grid, 1.0, random.Random(5))
        squares = len(list(py_maze.open_cells(grid)))

        self.assertGreater(passage_count(grid), squares - 1)

    def test_the_solver_picks_a_shortest_route_rather_than_the_only_one(self):
        # the whole point of the option: braiding can only shorten the
        # way through, and on most mazes it does
        shortened = 0
        for seed in range(6):
            carved = self.carve(seed=seed)
            braided = self.carve(seed=seed)
            py_maze.braid_maze(braided, 1.0, random.Random(seed))

            through = len(py_maze.solve_maze(carved))
            shortcut = len(py_maze.solve_maze(braided))

            self.assertLessEqual(shortcut, through)
            shortened += shortcut < through

        self.assertGreater(shortened, 0)

    def test_a_braided_maze_is_still_solvable(self):
        for name in py_maze.ALGORITHMS:
            for seed in range(4):
                with self.subTest(algorithm=name, seed=seed):
                    grid = self.carve(seed=seed, algorithm=name)
                    py_maze.braid_maze(grid, 1.0, random.Random(seed))

                    self.assertIsNotNone(py_maze.solve_maze(grid))

    def test_it_never_breaches_the_border(self):
        # the entrance and the exit are the only ways in and out however
        # much of the maze is opened up
        for seed in range(4):
            with self.subTest(seed=seed):
                grid = self.carve(seed=seed)
                py_maze.braid_maze(grid, 1.0, random.Random(seed))
                top, bottom = grid[0], grid[-1]

                self.assertTrue(
                    all(square for x, square in enumerate(top) if x != 1))
                self.assertTrue(
                    all(square for x, square in enumerate(bottom)
                        if x != len(bottom) - 2))
                for row in grid:
                    self.assertTrue(row[0] and row[-1])

    def test_it_only_ever_opens_walls(self):
        # braiding takes walls out; a square that could be stood on
        # before must still be there afterwards
        grid = self.carve()
        before = set(py_maze.open_cells(grid))

        py_maze.braid_maze(grid, 1.0, random.Random(5))

        self.assertTrue(before.issubset(set(py_maze.open_cells(grid))))

    def test_the_same_numbers_braid_the_same_maze(self):
        def braid():
            grid = self.carve()
            return py_maze.braid_maze(grid, 0.5, random.Random(42))

        self.assertEqual(braid(), braid())

    def test_different_numbers_braid_it_differently(self):
        def braid(seed):
            grid = self.carve()
            return py_maze.braid_maze(grid, 0.5, random.Random(seed))

        self.assertNotEqual(braid(1), braid(2))

    def test_it_falls_back_to_the_shared_random_module(self):
        random.seed(4)
        grid = self.carve()
        py_maze.braid_maze(grid, 1.0)

        self.assertEqual(dead_end_count(grid), 0)


class TestWalledGrid(unittest.TestCase):
    def test_a_new_grid_is_solid_wall(self):
        self.assertTrue(all(all(row) for row in py_maze.walled_grid(4, 5)))

    def test_the_grid_is_the_size_the_maze_needs(self):
        grid = py_maze.walled_grid(4, 5)

        self.assertEqual(len(grid), 5 * 2 + 1)
        self.assertEqual(len(grid[0]), 4 * 2 + 1)

    def test_no_row_is_shared_with_another(self):
        # a grid of repeated rows would carve every row at once
        grid = py_maze.walled_grid(3, 3)
        grid[0][0] = False

        self.assertTrue(all(row[0] for row in grid[1:]))


class TestMazeSeed(unittest.TestCase):
    def test_whole_numbers_are_read_as_numbers(self):
        self.assertEqual(py_maze.maze_seed('0'), 0)
        self.assertEqual(py_maze.maze_seed('-12'), -12)

    def test_anything_else_is_kept_as_text(self):
        self.assertEqual(py_maze.maze_seed('winter'), 'winter')
        self.assertEqual(py_maze.maze_seed('1.5'), '1.5')


class TestDifficulty(unittest.TestCase):
    def resolve(self, difficulty=py_maze.DEFAULT_DIFFICULTY,
                width=None, height=None):
        args = argparse.Namespace(
            difficulty=difficulty, width=width, height=height)
        return py_maze.resolve_dimensions(args)

    def test_the_presets_run_from_easy_to_hard(self):
        self.assertEqual(list(py_maze.DIFFICULTIES),
                         ['easy', 'normal', 'hard'])

    def test_harder_presets_are_larger(self):
        sizes = [width * height for width, height
                 in py_maze.DIFFICULTIES.values()]

        self.assertEqual(sizes, sorted(sizes))

    def test_every_preset_meets_the_minimum(self):
        for width, height in py_maze.DIFFICULTIES.values():
            self.assertGreaterEqual(min(width, height), py_maze.MIN_DIMENSION)

    def test_the_preset_supplies_both_dimensions(self):
        self.assertEqual(self.resolve('easy'), py_maze.DIFFICULTIES['easy'])
        self.assertEqual(self.resolve('hard'), py_maze.DIFFICULTIES['hard'])

    def test_width_and_height_override_the_preset(self):
        preset_width, preset_height = py_maze.DIFFICULTIES['hard']

        self.assertEqual(self.resolve('hard', width=3),
                         (3, preset_height))
        self.assertEqual(self.resolve('hard', height=4),
                         (preset_width, 4))
        self.assertEqual(self.resolve('hard', width=3, height=4), (3, 4))

    def test_the_summary_names_every_preset(self):
        summary = py_maze.difficulty_summary()

        for name, (width, height) in py_maze.DIFFICULTIES.items():
            self.assertIn(name, summary)
            self.assertIn('%d by %d' % (width, height), summary)


class TestFindEntranceAndExit(unittest.TestCase):
    def test_they_find_the_openings(self):
        grid = grid_from_strings(TestMazeGame.MAZE)

        self.assertEqual(py_maze.find_entrance(grid), (1, 0))
        self.assertEqual(py_maze.find_exit(grid), (3, 4))

    def test_an_entrance_below_the_top_row_is_found(self):
        grid = grid_from_strings([
            "*****",
            "* * *",
            "*   *",
            "*** *",
        ])

        self.assertEqual(py_maze.find_entrance(grid), (1, 1))

    def test_a_sealed_maze_falls_back_to_the_border(self):
        grid = grid_from_strings(["*****"] * 4)

        self.assertEqual(py_maze.find_entrance(grid), (1, 0))
        self.assertEqual(py_maze.find_exit(grid), (3, 3))


class TestSolveMaze(unittest.TestCase):
    # a maze with two ways round: the right-hand corridor is the short one
    LOOPED = [
        "* *****",
        "*     *",
        "*** * *",
        "*   * *",
        "* *** *",
        "*     *",
        "***** *",
    ]

    def test_the_path_runs_from_the_entrance_to_the_exit(self):
        grid = grid_from_strings(TestMazeGame.MAZE)
        path = py_maze.solve_maze(grid)

        self.assertEqual(
            path,
            [(1, 0), (1, 1), (2, 1), (3, 1), (3, 2), (3, 3), (3, 4)])

    def test_every_step_is_open_and_adjacent(self):
        random.seed(5)
        grid = py_maze.MazeGenerator(7, 9).generate()
        path = py_maze.solve_maze(grid)

        for x, y in path:
            self.assertFalse(grid[y][x], "the path crosses a wall")
        for (x, y), (next_x, next_y) in zip(path, path[1:]):
            self.assertEqual(abs(next_x - x) + abs(next_y - y), 1)

    def test_the_shortest_way_round_is_chosen(self):
        grid = grid_from_strings(self.LOOPED)
        path = py_maze.solve_maze(grid)

        self.assertEqual(
            path,
            [(1, 0), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1),
             (5, 2), (5, 3), (5, 4), (5, 5), (5, 6)])

    def test_generated_mazes_are_all_solvable(self):
        for seed in range(5):
            grid = py_maze.MazeGenerator(6, 8, seed=seed).generate()
            path = py_maze.solve_maze(grid)

            self.assertIsNotNone(path, "seed %d produced no solution" % seed)
            self.assertEqual(path[0], py_maze.find_entrance(grid))
            self.assertEqual(path[-1], py_maze.find_exit(grid))

    def test_a_walled_off_exit_has_no_solution(self):
        grid = grid_from_strings([
            "* ***",
            "*   *",
            "*****",
            "*   *",
            "*** *",
        ])

        self.assertIsNone(py_maze.solve_maze(grid))

    def test_a_start_inside_a_wall_has_no_solution(self):
        grid = grid_from_strings(TestMazeGame.MAZE)

        self.assertIsNone(py_maze.solve_maze(grid, start=(0, 0)))

    def test_solving_from_the_exit_is_a_single_cell(self):
        grid = grid_from_strings(TestMazeGame.MAZE)

        self.assertEqual(py_maze.solve_maze(grid, start=(3, 4)), [(3, 4)])

    def test_a_custom_start_and_end_are_honored(self):
        grid = grid_from_strings(TestMazeGame.MAZE)

        self.assertEqual(
            py_maze.solve_maze(grid, start=(1, 1), end=(3, 1)),
            [(1, 1), (2, 1), (3, 1)])


class TestSearchFrames(unittest.TestCase):
    def frames(self, rows, **kwargs):
        grid = grid_from_strings(rows)
        return grid, list(py_maze.search_frames(grid, **kwargs))

    def test_the_search_starts_at_the_entrance(self):
        _, frames = self.frames(TestMazeGame.MAZE)
        visited, frontier, path = frames[0]

        self.assertEqual(visited, {(1, 0)})
        self.assertEqual(frontier, {(1, 0)})
        self.assertIsNone(path)

    def test_the_frontier_grows_one_step_per_frame(self):
        grid, frames = self.frames(TestMazeGame.MAZE)
        previous = set()

        for visited, frontier, _ in frames:
            self.assertTrue(frontier <= visited)
            self.assertTrue(previous <= visited, "cells were forgotten")
            for x, y in visited:
                self.assertFalse(grid[y][x], "a wall was searched")
            previous = visited

    def test_only_the_last_frame_carries_the_path(self):
        _, frames = self.frames(TestMazeGame.MAZE)

        for visited, frontier, path in frames[:-1]:
            self.assertIsNone(path)

        visited, frontier, path = frames[-1]
        self.assertEqual(frontier, set(), "the search should have finished")
        self.assertEqual(path[-1], (3, 4))

    def test_the_search_stops_once_the_exit_is_reached(self):
        # the exit is reached by the wave grown after the last drawn
        # frame, and nothing is searched past it
        _, frames = self.frames(TestMazeGame.MAZE)

        self.assertIn((3, 4), frames[-1][0])
        self.assertNotIn((3, 4), frames[-2][0])
        self.assertTrue(frames[-2][0] < frames[-1][0])

    def test_an_unreachable_exit_ends_without_a_path(self):
        grid, frames = self.frames([
            "* ***",
            "*   *",
            "*****",
            "*   *",
            "*** *",
        ])
        visited, frontier, path = frames[-1]

        self.assertIsNone(path)
        self.assertEqual(visited, {(1, 0), (1, 1), (2, 1), (3, 1)})

    def test_a_search_from_a_wall_draws_nothing(self):
        _, frames = self.frames(TestMazeGame.MAZE, start=(0, 0))

        self.assertEqual(frames, [(set(), set(), None)])


class TestSolutionRuns(unittest.TestCase):
    # a solution is measured as the straight runs it is made of rather
    # than as a count of cells, which is what lets a share of it be
    # pointed at: a run holds the point, and a list of cells does not

    def runs(self, maze):
        return py_maze.solution_runs(
            py_maze.solve_maze(grid_from_strings(maze)))

    def test_a_winding_solution_is_split_at_its_corners(self):
        # the hand-built maze turns twice: down one, across two, down three
        self.assertEqual(self.runs(TestMazeGame.MAZE), [1, 2, 3])

    def test_a_straight_solution_is_the_one_run(self):
        self.assertEqual(self.runs(["* *", "* *", "* *"]), [2])

    def test_the_runs_sum_to_the_steps_the_solution_takes(self):
        # every step belongs to exactly one run, so nothing is counted
        # twice at a corner and nothing is dropped there either
        path = py_maze.solve_maze(
            py_maze.MazeGenerator(7, 9, seed=2024).generate())

        self.assertEqual(sum(py_maze.solution_runs(path)), len(path) - 1)

    def test_a_solution_that_goes_nowhere_is_made_of_no_runs(self):
        for path in (None, [], [(1, 0)]):
            with self.subTest(path=path):
                self.assertEqual(py_maze.solution_runs(path), [])


class TestMazeProgress(unittest.TestCase):
    # how far along the solution a cell stands, which is what the chase
    # point is read off

    def setUp(self):
        self.grid = grid_from_strings(TestMazeGame.MAZE)
        self.path = py_maze.solve_maze(self.grid)

    def test_the_entrance_is_none_of_the_solution_walked(self):
        self.assertEqual(py_maze.maze_progress(self.grid, self.path[0]), 0.0)

    def test_the_exit_is_the_whole_of_it(self):
        self.assertEqual(py_maze.maze_progress(self.grid, self.path[-1]), 1.0)

    def test_a_cell_is_the_distance_walked_to_it_over_the_whole(self):
        # three of the six steps the solution takes, so half the maze
        self.assertEqual(py_maze.maze_progress(self.grid, self.path[3]), 0.5)

    def test_progress_rises_the_whole_way_along_the_solution(self):
        grid = py_maze.MazeGenerator(7, 9, seed=2024).generate()
        path = py_maze.solve_maze(grid)
        shares = [py_maze.maze_progress(grid, cell, path) for cell in path]

        self.assertEqual(shares, sorted(shares))
        self.assertEqual((shares[0], shares[-1]), (0.0, 1.0))

    def test_the_share_falls_in_the_run_the_worked_example_names(self):
        # a solution of four runs of 4, 2, 5 and 3 totals 14, so 55% of
        # it is 7.7, which falls in the third run rather than the second
        runs = [4, 2, 5, 3]
        walked = 0.55 * sum(runs)

        self.assertAlmostEqual(walked, 7.7)
        self.assertGreater(walked, sum(runs[:2]))
        self.assertLess(walked, sum(runs[:3]))

    def test_a_cell_off_the_solution_has_no_share_of_it(self):
        # a player standing in a dead end has walked none of the route,
        # and saying so is more use than a number invented for it
        off = [cell for cell in py_maze.open_cells(self.grid)
               if cell not in self.path]
        self.assertTrue(off, 'the maze has no cell off its solution')

        for cell in off:
            with self.subTest(cell=cell):
                self.assertIsNone(py_maze.maze_progress(self.grid, cell))

    def test_a_maze_with_no_way_through_reports_no_progress(self):
        blocked = grid_from_strings([
            "* ***",
            "*   *",
            "*****",
            "*   *",
            "*** *",
        ])

        self.assertIsNone(py_maze.maze_progress(blocked, (1, 1)))

    def test_a_maze_entered_where_it_is_left_is_already_finished(self):
        # nothing to walk, so the one cell the solution has is the whole
        # of it and standing on it is standing at the end
        self.assertEqual(
            py_maze.maze_progress(self.grid, (1, 0), [(1, 0)]), 1.0)

    def test_the_solution_can_be_handed_in_rather_than_solved_again(self):
        # a caller measuring cell after cell against the one maze pays
        # for one search rather than one a cell
        with mock.patch.object(py_maze.solving, 'solve_maze') as solve:
            share = py_maze.maze_progress(self.grid, self.path[3], self.path)

        self.assertEqual(share, 0.5)
        self.assertEqual(solve.call_count, 0)

    def test_a_search_that_found_no_route_is_not_run_again(self):
        # None is what a search came back with, not the absence of a
        # search: a caller holding it has already paid, so taking it at
        # its word is what keeps the second search from happening. This
        # is the reading maze_stats takes of the same argument
        blocked = grid_from_strings([
            "* ***",
            "*   *",
            "*****",
            "*   *",
            "*** *",
        ])

        with mock.patch.object(py_maze.solving, 'solve_maze') as solve:
            solve.return_value = None
            share = py_maze.maze_progress(blocked, (1, 1), None)

        self.assertEqual(solve.call_count, 0)
        self.assertIsNone(share)

    def test_a_caller_holding_no_route_at_all_asks_for_the_search(self):
        # UNSEARCHED is the default written down, which is what a caller
        # forwarding a route it may or may not be holding passes in place
        # of None
        for path in ((), (py_maze.UNSEARCHED,)):
            with self.subTest(path=path or 'left out'):
                with mock.patch.object(py_maze.solving,
                                       'solve_maze') as solve:
                    solve.return_value = self.path
                    share = py_maze.maze_progress(self.grid, self.path[3],
                                                  *path)

                self.assertEqual(solve.call_count, 1)
                self.assertEqual(share, 0.5)

    def test_a_chaser_left_to_measure_the_maze_itself_still_starts(self):
        # Chaser.chasing forwards its own path straight through, so its
        # default has to say "not searched" as well. A default of None
        # would be believed and no chase would ever begin from a caller
        # that left the route out
        chaser = py_maze.Chaser(py_maze.find_entrance(self.grid),
                               point=py_maze.MIN_CHASE_POINT)

        self.assertTrue(chaser.chasing(0.0, self.grid, self.path[-1]))


class TestDeadEnds(unittest.TestCase):
    # the reader braid_maze opens a share of, now reachable on its own

    PICTURE = [
        "* ***",
        "*   *",
        "*** *",
        "*   *",
        "*** *",
    ]

    def test_it_finds_the_cells_with_one_way_in_and_no_way_on(self):
        grid = grid_from_strings(self.PICTURE)

        self.assertEqual(list(py_maze.dead_ends(grid)), [(1, 3)])

    def test_it_leaves_the_entrance_and_the_exit_out(self):
        # both sit on the border with a single open neighbour apiece, and
        # neither is a dead end to open: they are how the maze is entered
        # and left
        grid = grid_from_strings(self.PICTURE)
        ends = list(py_maze.dead_ends(grid))

        self.assertNotIn(py_maze.find_entrance(grid), ends)
        self.assertNotIn(py_maze.find_exit(grid), ends)

    def test_it_reads_them_in_reading_order(self):
        # two in one row and a third in a later one, so both halves of
        # reading order are read: across a row, then down the rows
        grid = grid_from_strings([
            "*****",
            "* * *",
            "*   *",
            "* ***",
            "*****",
        ])

        self.assertEqual(list(py_maze.dead_ends(grid)),
                         [(1, 1), (3, 1), (1, 3)])

    def test_it_yields_rather_than_building_a_list(self):
        # a caller counting them pays for no list, and braid_maze asks
        # for one by name
        found = py_maze.dead_ends(grid_from_strings(self.PICTURE))

        self.assertNotIsInstance(found, list)
        self.assertEqual(next(iter(found)), (1, 3))

    def test_a_carved_maze_has_some_and_a_braided_one_has_none(self):
        grid = py_maze.MazeGenerator(10, 10, seed=5).generate()
        self.assertGreater(sum(1 for _ in py_maze.dead_ends(grid)), 0)

        py_maze.braid_maze(grid, 1.0, random.Random(7))

        self.assertEqual(sum(1 for _ in py_maze.dead_ends(grid)), 0)

    def test_it_agrees_with_the_count_this_suite_takes_itself(self):
        # the braiding tests count dead ends their own way, so the two
        # readings are worth holding against each other rather than
        # letting the package grade its own homework
        for seed in range(4):
            with self.subTest(seed=seed):
                grid = py_maze.MazeGenerator(8, 8, seed=seed).generate()

                self.assertEqual(sum(1 for _ in py_maze.dead_ends(grid)),
                                 dead_end_count(grid))

    def test_a_maze_with_no_open_cell_has_none(self):
        self.assertEqual(list(py_maze.dead_ends(py_maze.walled_grid(3, 3))),
                         [])


class TestJunctions(unittest.TestCase):
    # where more than one way on meets, which is what says how much
    # branching a carver left

    def test_it_finds_a_fork(self):
        grid = grid_from_strings([
            "*****",
            "*   *",
            "** **",
            "*****",
        ])
        # (2, 1) has a way east, a way west and a way south; its two
        # neighbours along the corridor have one way on apiece
        self.assertEqual(list(py_maze.junctions(grid)), [(2, 1)])

    def test_it_finds_a_crossroads(self):
        grid = grid_from_strings([
            "** **",
            "*   *",
            "** **",
        ])

        self.assertEqual(list(py_maze.junctions(grid)), [(2, 1)])

    def test_a_corridor_is_no_junction(self):
        grid = grid_from_strings([
            "*****",
            "*   *",
            "*****",
        ])

        self.assertEqual(list(py_maze.junctions(grid)), [])

    def test_a_dead_end_is_no_junction(self):
        grid = grid_from_strings([
            "* ***",
            "*   *",
            "*** *",
            "*   *",
            "*** *",
        ])
        junctions = list(py_maze.junctions(grid))

        self.assertNotIn((1, 3), junctions)

    def test_it_reads_them_in_reading_order(self):
        grid = grid_from_strings([
            "** **",
            "*   *",
            "** **",
            "*   *",
            "** **",
        ])

        self.assertEqual(list(py_maze.junctions(grid)), [(2, 1), (2, 3)])

    def test_braiding_makes_more_of_them(self):
        # every dead end opened joins a cell to the corridor behind it,
        # which is a way on where there was not one
        grid = py_maze.MazeGenerator(10, 10, seed=5).generate()
        before = sum(1 for _ in py_maze.junctions(grid))

        py_maze.braid_maze(grid, 1.0, random.Random(7))

        self.assertGreater(sum(1 for _ in py_maze.junctions(grid)), before)

    def test_a_maze_with_no_open_cell_has_none(self):
        self.assertEqual(list(py_maze.junctions(py_maze.walled_grid(3, 3))),
                         [])


class TestLongestCorridor(unittest.TestCase):
    # the longest straight line of cells a player can walk, which is the
    # difference between a maze of corridors and a maze of corners

    def test_it_measures_a_run_across_a_row(self):
        grid = grid_from_strings([
            "*****",
            "*   *",
            "*****",
        ])

        self.assertEqual(py_maze.longest_corridor(grid), 3)

    def test_it_measures_a_run_down_a_column(self):
        grid = grid_from_strings([
            "***",
            "* *",
            "* *",
            "* *",
            "***",
        ])

        self.assertEqual(py_maze.longest_corridor(grid), 3)

    def test_it_takes_the_longest_of_the_two_directions(self):
        grid = grid_from_strings([
            "******",
            "*    *",
            "**** *",
            "**** *",
            "******",
        ])

        self.assertEqual(py_maze.longest_corridor(grid), 4)

    def test_a_wall_breaks_a_run_in_two(self):
        grid = grid_from_strings([
            "*******",
            "*  *  *",
            "*******",
        ])

        self.assertEqual(py_maze.longest_corridor(grid), 2)

    def test_one_cell_on_its_own_is_a_corridor_of_one(self):
        grid = grid_from_strings([
            "***",
            "* *",
            "***",
        ])

        self.assertEqual(py_maze.longest_corridor(grid), 1)

    def test_a_maze_with_no_open_cell_measures_nothing(self):
        self.assertEqual(py_maze.longest_corridor(py_maze.walled_grid(3, 3)),
                         0)

    def test_an_empty_grid_measures_nothing(self):
        # a grid with no rows has no row 0 to take a width from, which is
        # the one shape that would raise rather than answer
        self.assertEqual(py_maze.longest_corridor([]), 0)

    def test_braiding_never_shortens_it(self):
        # opening a wall joins two runs into one and breaks none, so the
        # measurement only ever goes up. That is the one claim about a
        # carver's corridors this can make without reading the maze: the
        # comparison between the three algorithms is a number to be
        # measured rather than one to be predicted here
        for seed in range(4):
            with self.subTest(seed=seed):
                grid = py_maze.MazeGenerator(12, 12, seed=seed).generate()
                before = py_maze.longest_corridor(grid)

                py_maze.braid_maze(grid, 1.0, random.Random(seed))

                self.assertGreaterEqual(py_maze.longest_corridor(grid),
                                        before)


class TestSolutionShare(unittest.TestCase):
    # how much of a maze the solution walks through, which is what
    # separates a maze that is mostly one long corridor from one of the
    # same size that is mostly wrong turns

    def test_a_maze_that_is_all_route_is_the_whole_of_it(self):
        # every open cell is on the way through, so there is nowhere
        # wrong to go
        grid = grid_from_strings([
            "* *",
            "* *",
            "* *",
        ])
        path = py_maze.solve_maze(grid)

        self.assertEqual(py_maze.solution_share(path, 3), 1.0)

    def test_a_maze_with_a_branch_is_less_than_the_whole_of_it(self):
        # the same route through a maze that also carries a dead end off
        # it, so the share falls while nothing about the route changes
        corridor = grid_from_strings([
            "* ***",
            "* ***",
            "*   *",
            "*** *",
            "*** *",
        ])
        branched = grid_from_strings([
            "* ***",
            "* ***",
            "*   *",
            "* * *",
            "*** *",
        ])
        straight = py_maze.maze_stats(corridor)
        forked = py_maze.maze_stats(branched)

        self.assertEqual(straight['solution'], forked['solution'])
        self.assertEqual(straight['solution_share'], 1.0)
        self.assertEqual(forked['solution_share'], 7 / 8)

    def test_it_counts_the_cells_the_route_stands_on(self):
        # cells rather than steps, the maze it is a share of being
        # counted in cells
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        path = py_maze.solve_maze(grid)
        stats = py_maze.maze_stats(grid, path)

        self.assertEqual(stats['solution_share'],
                         len(path) / stats['open'])
        self.assertNotEqual(len(path), stats['solution'])

    def test_a_route_of_no_steps_still_stands_on_a_cell(self):
        # the narrowest grid has_ends admits: the entrance and the exit
        # are the one cell, so the route takes no steps and is still the
        # whole of the maze
        grid = grid_from_strings([
            "***",
            "* *",
            "***",
        ])
        stats = py_maze.maze_stats(grid)

        self.assertEqual(stats['solution'], 0)
        self.assertEqual(stats['solution_share'], 1.0)

    def test_a_maze_with_no_way_through_has_no_share_to_report(self):
        blocked = grid_from_strings([
            "* ***",
            "*****",
            "*** *",
        ])

        self.assertIsNone(py_maze.maze_stats(blocked)['solution_share'])
        self.assertIsNone(py_maze.solution_share(None, 2))

    def test_a_maze_with_nothing_open_has_nothing_to_measure_against(self):
        # the share's divisor, guarded rather than divided by
        self.assertIsNone(py_maze.solution_share([(1, 1)], 0))

    def test_it_is_a_share_rather_than_a_percentage(self):
        # --braid already reads a share as 0 to 1, so the package has one
        # vocabulary for one idea. The printed line is what rounds it
        for algorithm in py_maze.ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                grid = py_maze.MazeGenerator(
                    12, 12, seed=4, algorithm=algorithm).generate()
                share = py_maze.maze_stats(grid)['solution_share']

                self.assertGreater(share, 0.0)
                self.assertLessEqual(share, 1.0)

    def test_a_long_corridor_walks_more_of_its_maze_than_a_thicket_does(
            self):
        # the reading the measurement exists for: recursive backtracking
        # leaves long winding routes and randomized Prim's leaves short
        # ones among many branches, and the share is what says so
        winding = py_maze.MazeGenerator(25, 25, seed=2,
                                        algorithm='backtracker').generate()
        thicket = py_maze.MazeGenerator(25, 25, seed=2,
                                        algorithm='prim').generate()

        self.assertGreater(py_maze.maze_stats(winding)['solution_share'],
                           py_maze.maze_stats(thicket)['solution_share'])


class TestBraidedBeforeAndAfter(unittest.TestCase):
    # --braid opens a share of a maze's dead ends, and the tally says how
    # many were opened rather than how many are left

    def maze(self):
        # a carved maze rather than a drawn one: braiding needs dead ends
        # with a wall worth opening, and a picture small enough to read
        # here has its dead ends against the border
        #
        # Returns:
        #     list: The grid, with dead ends for a braid to open

        return py_maze.MazeGenerator(8, 8, seed=2024).generate()

    def test_it_reports_the_difference_the_braid_made(self):
        grid = self.maze()
        before = sum(1 for _ in py_maze.dead_ends(grid))
        py_maze.braid_maze(grid, 1.0, random.Random(3))
        stats = py_maze.maze_stats(grid, dead_ends_before=before)

        self.assertEqual(stats['dead_ends_opened'],
                         before - stats['dead_ends'])
        self.assertGreater(stats['dead_ends_opened'], 0)

    def test_the_two_tallies_add_back_up_to_what_was_there(self):
        # how many were opened and how many are left are the dead ends
        # the carver made, so a reader can recover either from the other
        grid = self.maze()
        before = sum(1 for _ in py_maze.dead_ends(grid))
        py_maze.braid_maze(grid, 0.5, random.Random(3))
        stats = py_maze.maze_stats(grid, dead_ends_before=before)

        self.assertEqual(stats['dead_ends'] + stats['dead_ends_opened'],
                         before)

    def test_a_maze_nobody_braided_reports_nothing(self):
        # a nought would say a braid opened none of them, which is not
        # the same as never having been braided
        grid = self.maze()

        self.assertIsNone(py_maze.maze_stats(grid)['dead_ends_opened'])

    def test_braiding_none_of_them_opens_none_of_them(self):
        grid = self.maze()
        before = sum(1 for _ in py_maze.dead_ends(grid))
        py_maze.braid_maze(grid, 0.0, random.Random(3))

        self.assertEqual(
            py_maze.maze_stats(grid, dead_ends_before=before)
            ['dead_ends_opened'], 0)

    def test_braiding_never_opens_more_than_there_were(self):
        # opening a dead end makes a corridor of it and of the wall it
        # came through, so braiding only ever takes dead ends away
        for seed in range(6):
            with self.subTest(seed=seed):
                grid = py_maze.MazeGenerator(8, 8, seed=seed).generate()
                before = sum(1 for _ in py_maze.dead_ends(grid))
                py_maze.braid_maze(grid, 1.0, random.Random(seed))
                stats = py_maze.maze_stats(grid, dead_ends_before=before)

                self.assertGreaterEqual(stats['dead_ends_opened'], 0)
                self.assertLessEqual(stats['dead_ends_opened'], before)

    def test_the_maze_is_measured_as_it_now_stands(self):
        # the before count is the one thing handed in; everything else is
        # read off the braided grid rather than carried over with it
        grid = self.maze()
        plain = py_maze.maze_stats(grid)
        before = plain['dead_ends']
        py_maze.braid_maze(grid, 1.0, random.Random(3))
        braided = py_maze.maze_stats(grid, dead_ends_before=before)

        self.assertGreater(braided['open'], plain['open'])
        self.assertGreater(braided['junctions'], plain['junctions'])


class TestDifficultyScore(unittest.TestCase):
    # a reading rather than a measurement, published as what it is made
    # of rather than as a number to trust

    def grid(self, algorithm='backtracker', seed=2024, size=12):
        return py_maze.MazeGenerator(size, size, seed=seed,
                                     algorithm=algorithm).generate()

    def score(self, grid):
        stats = py_maze.maze_stats(grid)
        return py_maze.difficulty_score(stats['open'], stats['junctions'],
                                        py_maze.solve_maze(grid))

    def test_it_names_the_three_parts_it_adds_up(self):
        # the point of the item: a reader can hold the number against
        # what went into it
        self.assertEqual(py_maze.DIFFICULTY_PARTS,
                         ('wrong turns', 'decisions', 'corners'))

    def test_it_is_a_whole_number_out_of_a_hundred(self):
        for algorithm in py_maze.ALGORITHMS:
            for seed in range(3):
                with self.subTest(algorithm=algorithm, seed=seed):
                    score = self.score(self.grid(algorithm, seed))

                    self.assertIsInstance(score, int)
                    self.assertGreaterEqual(score, 0)
                    self.assertLessEqual(score, 100)

    def test_maze_stats_reports_the_score_the_function_reads(self):
        grid = self.grid()

        self.assertEqual(py_maze.maze_stats(grid)['difficulty'],
                         self.score(grid))

    def test_a_maze_of_wrong_turns_scores_above_one_long_corridor(self):
        # randomized Prim's leaves short routes among many branches and
        # recursive backtracking leaves long winding ones, so the two
        # carvers are the reading this score exists to give
        self.assertGreater(self.score(self.grid('prim', 2, 25)),
                           self.score(self.grid('backtracker', 2, 25)))

    def test_a_one_cell_maze_is_as_easy_as_a_maze_gets(self):
        # nowhere wrong to go, no choice offered and no corner to turn,
        # so every part of the score is nought
        grid = grid_from_strings([
            "***",
            "* *",
            "***",
        ])

        self.assertEqual(py_maze.maze_stats(grid)['difficulty'], 0)

    def test_a_straight_corridor_is_as_easy_as_a_longer_maze_gets(self):
        grid = grid_from_strings([
            "* *",
            "* *",
            "* *",
        ])

        self.assertEqual(py_maze.maze_stats(grid)['difficulty'], 0)

    def test_a_maze_with_no_way_through_has_no_difficulty_to_report(self):
        # two of the three parts are read off the route, so a maze that
        # cannot be crossed scores nothing rather than scoring nought
        blocked = grid_from_strings([
            "* ***",
            "*****",
            "*** *",
        ])

        self.assertIsNone(py_maze.maze_stats(blocked)['difficulty'])
        self.assertIsNone(py_maze.difficulty_score(2, 0, None))

    def test_a_maze_with_nothing_open_reports_nothing_either(self):
        self.assertIsNone(py_maze.difficulty_score(0, 0, [(1, 1)]))

    def test_the_decisions_part_is_capped_at_its_ceiling(self):
        # a maze braided into a network passes the busiest share the
        # carvers reach, and the part stops at full marks rather than
        # carrying the score past a hundred
        grid = py_maze.MazeGenerator(12, 12, seed=1).generate()
        stats = py_maze.maze_stats(grid)
        path = py_maze.solve_maze(grid)
        crowded = py_maze.difficulty_score(
            stats['open'],
            round(stats['open'] * py_maze.JUNCTION_CEILING * 4), path)
        at_ceiling = py_maze.difficulty_score(
            stats['open'],
            round(stats['open'] * py_maze.JUNCTION_CEILING), path)

        self.assertEqual(crowded, at_ceiling)
        self.assertLessEqual(crowded, 100)

    def test_the_ceiling_is_above_the_busiest_maze_py_maze_carves(self):
        # the number is only defensible while it is, so it is read back
        # against the carvers rather than left as an assertion in prose
        busiest = 0.0
        for algorithm in py_maze.ALGORITHMS:
            for seed in range(4):
                stats = py_maze.maze_stats(self.grid(algorithm, seed, 25))
                busiest = max(busiest,
                              stats['junctions'] / stats['open'])

        self.assertLess(busiest, py_maze.JUNCTION_CEILING)

    def test_the_score_rises_with_the_share_of_the_maze_gone_wrong(self):
        # one part moved on its own, the other two held still
        path = py_maze.solve_maze(py_maze.MazeGenerator(
            8, 8, seed=5).generate())

        self.assertGreater(py_maze.difficulty_score(400, 20, path),
                           py_maze.difficulty_score(200, 10, path))


class TestMazeStats(unittest.TestCase):
    # the measurements in one call, which is what --stats reports

    PICTURE = [
        "* ***",
        "*   *",
        "*** *",
        "*   *",
        "*** *",
    ]

    def setUp(self):
        self.grid = grid_from_strings(self.PICTURE)
        self.stats = py_maze.maze_stats(self.grid)

    def test_it_counts_every_position_of_the_grid(self):
        self.assertEqual(self.stats['cells'], 25)

    def test_it_counts_the_positions_the_player_can_stand_on(self):
        self.assertEqual(self.stats['open'],
                         sum(1 for _ in py_maze.open_cells(self.grid)))

    def test_the_open_count_is_never_more_than_the_cell_count(self):
        # the two are measured over the same positions, so one is a share
        # of the other rather than a number beside it
        self.assertLessEqual(self.stats['open'], self.stats['cells'])

    def test_it_reports_what_each_reader_finds(self):
        self.assertEqual(self.stats['dead_ends'],
                         sum(1 for _ in py_maze.dead_ends(self.grid)))
        self.assertEqual(self.stats['junctions'],
                         sum(1 for _ in py_maze.junctions(self.grid)))
        self.assertEqual(self.stats['longest_corridor'],
                         py_maze.longest_corridor(self.grid))

    def test_the_solution_is_the_steps_the_route_takes(self):
        path = py_maze.solve_maze(self.grid)

        self.assertEqual(self.stats['solution'],
                         sum(py_maze.solution_runs(path)))

    def test_it_reports_every_key_and_no_others(self):
        # the printed line and the document's `stats` key both read them
        # by name, so the set of keys is what the measurements are
        self.assertEqual(set(self.stats),
                         {'cells', 'open', 'dead_ends', 'dead_ends_opened',
                          'junctions', 'longest_corridor', 'solution',
                          'solution_share', 'difficulty'})

    def test_a_maze_with_no_way_through_has_no_solution_to_measure(self):
        blocked = grid_from_strings([
            "* ***",
            "*****",
            "*** *",
        ])

        self.assertIsNone(py_maze.maze_stats(blocked)['solution'])

    def test_the_rest_is_measured_for_a_maze_with_no_way_through(self):
        # the walls are still there to count, so an unsolvable maze
        # reports everything but the route
        blocked = grid_from_strings([
            "* ***",
            "*****",
            "*** *",
        ])
        stats = py_maze.maze_stats(blocked)

        self.assertEqual(stats['cells'], 15)
        self.assertEqual(stats['open'], 2)

    def test_the_solution_can_be_handed_in_rather_than_solved_again(self):
        # a run that solved the maze for --solve pays for one search
        with mock.patch.object(py_maze.analysis, 'solve_maze') as solve:
            stats = py_maze.maze_stats(self.grid,
                                       py_maze.solve_maze(self.grid))

        self.assertEqual(solve.call_count, 0)
        self.assertEqual(stats['solution'], self.stats['solution'])

    def test_a_search_that_found_no_route_is_not_run_again(self):
        # None is what a search came back with, not the absence of a
        # search: a caller holding it has already paid, so taking it at
        # its word is what keeps the second search from happening
        blocked = grid_from_strings([
            "* ***",
            "*****",
            "*** *",
        ])

        with mock.patch.object(py_maze.analysis, 'solve_maze') as solve:
            solve.return_value = None
            stats = py_maze.maze_stats(blocked, None)

        self.assertEqual(solve.call_count, 0)
        self.assertIsNone(stats['solution'])

    def test_a_caller_holding_no_route_at_all_asks_for_the_search(self):
        # UNSEARCHED is the default written down, which is what a caller
        # forwarding a route it may not be holding passes in place of None
        for path in ((), (py_maze.UNSEARCHED,)):
            with self.subTest(path=path or 'left out'):
                with mock.patch.object(py_maze.analysis,
                                       'solve_maze') as solve:
                    solve.return_value = None
                    py_maze.maze_stats(self.grid, *path)

                self.assertEqual(solve.call_count, 1)

    def test_it_leaves_the_maze_exactly_as_it_was(self):
        expected = [row[:] for row in self.grid]

        py_maze.maze_stats(self.grid)

        self.assertEqual(self.grid, expected)

    def test_a_generated_maze_is_measured_like_a_loaded_one(self):
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        drawn = py_maze.maze_lines(grid)
        loaded, _, _ = py_maze.parse_save(
            "%s\n%s\n" % (py_maze.SAVE_HEADER, '\n'.join(drawn)))

        self.assertEqual(py_maze.maze_stats(loaded), py_maze.maze_stats(grid))


class TestMazeLines(unittest.TestCase):
    PICTURE = [
        "* ***",
        "*   *",
        "*** *",
    ]

    def test_a_bare_maze_is_drawn_as_it_is(self):
        grid = grid_from_strings(self.PICTURE)

        self.assertEqual(py_maze.maze_lines(grid), self.PICTURE)

    def test_an_overlay_marks_its_cells(self):
        grid = grid_from_strings(self.PICTURE)
        lines = py_maze.maze_lines(grid, [('.', {(1, 0), (1, 1)})])

        self.assertEqual(lines, ["*.***", "*.  *", "*** *"])

    def test_the_first_overlay_wins(self):
        grid = grid_from_strings(self.PICTURE)
        cell = {(1, 1)}
        lines = py_maze.maze_lines(grid, [('o', cell), ('?', cell)])

        self.assertEqual(lines[1], "*o  *")

    def test_an_overlay_can_cover_a_wall(self):
        # the search marks whole cells, walls included, while it runs
        grid = grid_from_strings(self.PICTURE)
        lines = py_maze.maze_lines(grid, [('~', {(0, 0)})])

        self.assertEqual(lines[0], "~ ***")

    def test_a_solution_overlay_is_empty_without_a_solution(self):
        self.assertEqual(py_maze.solution_overlay(None), [])
        self.assertEqual(py_maze.solution_overlay([]), [])
        self.assertEqual(py_maze.solution_overlay([(1, 0)]),
                         [(py_maze.SOLUTION_MARKER, {(1, 0)})])

    def test_print_maze_wraps_the_maze_in_its_markers(self):
        stream = io.StringIO()
        py_maze.print_maze(grid_from_strings(self.PICTURE), stream=stream)

        self.assertEqual(stream.getvalue().splitlines(),
                         ["start"] + self.PICTURE + ["end"])

    def test_to_string_can_overlay_a_solution(self):
        generator = py_maze.MazeGenerator(width=2, height=2)
        generator.grid = grid_from_strings(TestMazeGame.MAZE)
        path = py_maze.solve_maze(generator.grid)

        self.assertEqual(
            generator.to_string(path),
            "*.***\n*...*\n***.*\n*  .*\n***.*")


# Records the frames an animation draws, in place of a real terminal.
class FakeScreen:
    def __init__(self):
        self.stream = io.StringIO()
        self.clears = 0
        self.pauses = []

    def clear(self):
        self.clears += 1

    def pause(self, delay):
        self.pauses.append(delay)

    def sections(self):
        # Returns:
        #     list: Everything each frame wrote, split on the screen clears
        return self.stream.getvalue().split('Solving...\n')[1:]

    def frames(self):
        # Returns:
        #     list: Just the maze each frame drew, without the markers
        #     around it or the legend below it
        drawn = []
        for section in self.sections():
            lines = section.splitlines()
            drawn.append('\n'.join(
                lines[lines.index('start') + 1:lines.index('end')]))

        return drawn


class TestAnimateSearch(unittest.TestCase):
    def animate(self, rows, **kwargs):
        # Returns:
        #     tuple: (solution path, fake screen it was drawn on)

        grid = grid_from_strings(rows)
        screen = FakeScreen()
        path = py_maze.animate_search(
            grid, stream=screen.stream, clear=screen.clear,
            pause=screen.pause, **kwargs)

        return path, screen

    def test_it_returns_the_same_path_the_solver_finds(self):
        path, _ = self.animate(TestMazeGame.MAZE)

        self.assertEqual(
            path, py_maze.solve_maze(grid_from_strings(TestMazeGame.MAZE)))

    def test_every_frame_is_cleared_and_paused_for(self):
        expected = len(list(py_maze.search_frames(
            grid_from_strings(TestMazeGame.MAZE))))
        _, screen = self.animate(TestMazeGame.MAZE)

        self.assertEqual(screen.clears, expected)
        self.assertEqual(len(screen.pauses), expected)
        self.assertEqual(len(screen.frames()), expected)

    def test_the_frame_delay_can_be_set(self):
        _, screen = self.animate(TestMazeGame.MAZE, delay=0.25)

        self.assertEqual(set(screen.pauses), {0.25})

    def test_the_default_delay_is_the_frame_delay(self):
        _, screen = self.animate(TestMazeGame.MAZE)

        self.assertEqual(set(screen.pauses), {py_maze.FRAME_DELAY})

    def test_the_frontier_leads_and_the_solution_lands_last(self):
        _, screen = self.animate(TestMazeGame.MAZE)
        frames = screen.frames()

        self.assertIn(py_maze.FRONTIER_MARKER, frames[0])
        self.assertNotIn(py_maze.SOLUTION_MARKER, frames[0])
        self.assertIn(py_maze.VISITED_MARKER, frames[-1])
        self.assertIn(py_maze.SOLUTION_MARKER, frames[-1])

    def test_every_frame_explains_its_markers(self):
        _, screen = self.animate(TestMazeGame.MAZE)

        for section in screen.sections():
            self.assertIn('frontier', section)
            self.assertIn('explored', section)
            self.assertIn('solution', section)

    def test_an_unsolvable_maze_still_draws_its_search(self):
        path, screen = self.animate([
            "* ***",
            "*   *",
            "*****",
            "*   *",
            "*** *",
        ])

        self.assertIsNone(path)
        self.assertTrue(screen.clears)
        for frame in screen.frames():
            self.assertNotIn(py_maze.SOLUTION_MARKER, frame)


class TestHint(unittest.TestCase):
    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def show_hint(self):
        # Returns:
        #     tuple: (highlighted cells, what was drawn, sleep mock)

        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(time, 'sleep') as sleep, \
                contextlib.redirect_stdout(stdout):
            steps = self.game.show_hint()

        return steps, stdout.getvalue(), sleep

    def test_the_next_step_of_the_solution_is_highlighted(self):
        steps, drawn, _ = self.show_hint()

        self.assertEqual(steps, [(1, 1)])
        self.assertIn("*%s  *" % py_maze.HINT_MARKER, drawn)

    def test_the_hint_is_only_shown_for_a_moment(self):
        _, _, sleep = self.show_hint()

        sleep.assert_called_once_with(py_maze.HINT_SECONDS)
        self.assertEqual(self.game.hint_cells, set(),
                         "the hint should be cleared for the next render")

    def test_a_hint_points_the_way_back_after_a_wrong_turn(self):
        # step off the solution, into the dead end at the top left
        self.game.player_x, self.game.player_y = 1, 1
        self.game.maze = grid_from_strings([
            "* ***",
            "*   *",
            "* * *",
            "*   *",
            "*** *",
        ])
        steps, _, _ = self.show_hint()

        self.assertEqual(steps, [(2, 1)])

    def test_there_is_no_hint_at_the_exit(self):
        self.game.player_x, self.game.player_y = self.game.end_x, self.game.end_y
        steps, _, sleep = self.show_hint()

        self.assertEqual(steps, [])
        self.assertEqual(sleep.call_count, 0)

    def test_there_is_no_hint_when_the_exit_is_walled_off(self):
        self.game.maze[1][1] = True
        steps, _, _ = self.show_hint()

        self.assertEqual(steps, [])

    def test_the_h_key_shows_a_hint_and_the_maze_is_redrawn_without_it(self):
        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(self.game, 'get_key',
                                  side_effect=['h', 'q']), \
                mock.patch.object(time, 'sleep'), \
                contextlib.redirect_stdout(stdout):
            self.game.play()

        output = stdout.getvalue()
        self.assertIn(py_maze.HINT_MARKER, output)
        self.assertNotIn(py_maze.HINT_MARKER, output.rsplit('start', 1)[-1])
        self.assertEqual((self.game.player_x, self.game.player_y), (1, 0),
                         "a hint should not move the player")

    def test_a_hint_draws_the_row_it_lights_up_and_no_more(self):
        # the hint used to write the whole screen twice, once to light
        # the step up and once to take it away again
        screen = RecordingStream()
        with mock.patch.object(py_maze.game, 'ansi_enabled',
                               return_value=True), \
                mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(time, 'sleep'), \
                contextlib.redirect_stdout(screen):
            self.game.render()
            self.game.show_hint()
            self.game.render()

        # the frame drawn whole, then the hint lit and taken away again
        self.assertEqual(len(screen.writes), 3)
        for write in screen.writes[1:]:
            self.assertEqual(write.count(py_maze.ANSI_CLEAR_LINE), 1,
                             "a hint should redraw the row it lights up")

    def test_the_controls_offer_the_hint_key(self):
        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                contextlib.redirect_stdout(stdout):
            self.game.render()

        self.assertIn("'h' for a hint", stdout.getvalue())


class TestFormatDuration(unittest.TestCase):
    def test_seconds_are_padded_under_a_minute(self):
        self.assertEqual(py_maze.format_duration(0), "0:00")
        self.assertEqual(py_maze.format_duration(7), "0:07")

    def test_minutes_and_seconds(self):
        self.assertEqual(py_maze.format_duration(75), "1:15")
        self.assertEqual(py_maze.format_duration(599), "9:59")

    def test_hours_are_shown_once_there_are_any(self):
        self.assertEqual(py_maze.format_duration(3600), "1:00:00")
        self.assertEqual(py_maze.format_duration(3725), "1:02:05")

    def test_part_seconds_are_dropped_rather_than_rounded_up(self):
        # a stopwatch reads the second it is in, not the next one
        self.assertEqual(py_maze.format_duration(9.99), "0:09")


class TestStatusAndSummaryLines(unittest.TestCase):
    def test_the_status_reports_the_time_and_the_moves(self):
        self.assertEqual(py_maze.status_line(75, 12), "time 1:15   moves 12")

    def test_the_status_counts_collectibles_when_there_are_any(self):
        self.assertIn("collected 2/5", py_maze.status_line(0, 0, 2, 5))

    def test_a_maze_without_collectibles_does_not_mention_them(self):
        self.assertNotIn("collected", py_maze.status_line(0, 0, 0, 0))

    def test_the_summary_reports_the_time_and_the_moves(self):
        self.assertEqual(py_maze.summary_lines(75, 12),
                         ["Time:  1:15", "Moves: 12"])

    def test_the_summary_tallies_collectibles_when_there_are_any(self):
        lines = py_maze.summary_lines(0, 4, 1, 3)

        self.assertEqual(lines[-1], "Collected: 1 of 3")

    def test_a_summary_without_collectibles_does_not_mention_them(self):
        self.assertEqual(len(py_maze.summary_lines(0, 4, 0, 0)), 2)


class TestStatsLines(unittest.TestCase):
    # the measurements as --stats prints them, written the way the status
    # line writes its own tallies rather than as a table

    MEASURED = {'cells': 169, 'open': 73, 'dead_ends': 3,
                'dead_ends_opened': None, 'junctions': 4,
                'longest_corridor': 9, 'solution': 34,
                'solution_share': 0.4794520547945205, 'difficulty': 37}

    def test_it_reports_every_measurement(self):
        self.assertEqual(py_maze.stats_lines(self.MEASURED),
                         ["cells 169   open 73   dead ends 3   junctions 4",
                          "longest corridor 9   solution 34   "
                          "solution share 48%   difficulty 37"])

    def test_a_braided_run_tallies_what_was_opened_beside_them(self):
        # the tally is about the dead ends, so it is printed next to them
        # rather than at the end of a line it has nothing to do with
        measured = dict(self.MEASURED, dead_ends_opened=2)

        self.assertEqual(py_maze.stats_lines(measured)[0],
                         "cells 169   open 73   dead ends 3   opened 2   "
                         "junctions 4")

    def test_a_run_that_braided_nothing_tallies_nothing(self):
        # a nought here would read as a braid that opened none, which is
        # a different thing from a maze nobody asked to braid
        self.assertNotIn('opened', py_maze.stats_lines(self.MEASURED)[0])

    def test_the_share_prints_as_the_percent_it_rounds_to(self):
        # the exact share is what a script compares and a whole percent is
        # what a player reads, so the two are one number in two forms
        # rather than two numbers that can drift
        for share, shown in ((0.0, '0%'), (0.4794520547945205, '48%'),
                             (0.5, '50%'), (0.999, '100%'), (1.0, '100%')):
            with self.subTest(share=share):
                measured = dict(self.MEASURED, solution_share=share)

                self.assertIn('solution share %s' % shown,
                              py_maze.stats_lines(measured)[-1])

    def test_it_is_written_in_the_style_of_the_status_line(self):
        # three spaces between one tally and the next, the label first,
        # which is how a player already reads the line under a maze
        for line in py_maze.stats_lines(self.MEASURED):
            with self.subTest(line=line):
                for tally in line.split('   '):
                    self.assertRegex(tally, r'^[a-z ]+ \S+$')

    def test_no_line_runs_past_a_narrow_terminal(self):
        # one line of six tallies would, which is why there are two
        for line in py_maze.stats_lines(self.MEASURED):
            self.assertLessEqual(len(line), 80, line)

    def test_a_maze_with_no_way_through_says_so_in_a_word(self):
        # a route of no steps is a maze entered where it is left, which is
        # not the same thing as a maze that cannot be crossed. Every tally
        # read off the route says so in the same word, so the line carries
        # no nought a reader would take for a measurement
        measured = dict(self.MEASURED, solution=None, solution_share=None,
                        difficulty=None)
        printed = py_maze.stats_lines(measured)[-1]

        self.assertEqual(printed, "longest corridor 9   solution none   "
                                  "solution share none   difficulty none")
        self.assertNotIn("solution 0", printed)
        self.assertNotIn(" 0%", printed)

    def test_a_route_of_no_steps_prints_as_a_number(self):
        # the other side of that reading, and the one nothing else here
        # reaches. Three characters across is the narrowest grid has_ends
        # admits, and it leaves a single column that is not a border, so
        # find_entrance and find_exit both answer with the one open cell
        # in it: the route between them takes no steps and prints as 0,
        # where a maze that cannot be crossed prints the word instead
        grid = grid_from_strings([
            "***",
            "* *",
            "***",
        ])
        measured = py_maze.maze_stats(grid)

        self.assertEqual(measured['solution'], 0)
        self.assertEqual(py_maze.stats_lines(measured)[-1],
                         "longest corridor 1   solution 0   "
                         "solution share 100%   difficulty 0")

    # what each measurement is labelled on the printed lines. The share
    # and the braid tally are the two whose label is not their key with
    # the underscores taken out, so the pairing is written down rather
    # than derived: a key renamed in one place and not the other is then
    # a failure here instead of a tally quietly going missing
    LABELS = {'cells': 'cells', 'open': 'open', 'dead_ends': 'dead ends',
              'dead_ends_opened': 'opened', 'junctions': 'junctions',
              'longest_corridor': 'longest corridor',
              'solution': 'solution', 'solution_share': 'solution share',
              'difficulty': 'difficulty'}

    def test_it_labels_every_measurement_maze_stats_takes(self):
        # the two are written against each other, so a key added to one
        # and not the other fails here rather than printing a maze with a
        # hole in the tally
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        stats = py_maze.maze_stats(grid, dead_ends_before=99)

        self.assertEqual(set(self.LABELS), set(stats),
                         'the labels and the measurements have drifted '
                         'apart')
        printed = ' '.join(py_maze.stats_lines(stats))
        for key, label in sorted(self.LABELS.items()):
            with self.subTest(key=key):
                self.assertIn('%s ' % label, printed)

    def test_it_reports_what_maze_stats_measures(self):
        # every tally that prints as its own number, held against the
        # number measured. The share is the one that does not, and the
        # test above holds its two forms together
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        stats = py_maze.maze_stats(grid, dead_ends_before=99)
        printed = ' '.join(py_maze.stats_lines(stats))

        for key, measured in sorted(stats.items()):
            if key == 'solution_share':
                continue
            with self.subTest(key=key):
                self.assertIn('%s %s' % (self.LABELS[key], measured),
                              printed)


class TestGameClock(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE),
                                     clock=self.clock)

    def test_the_clock_reads_nothing_before_the_game_starts(self):
        self.clock.advance(60)

        self.assertEqual(self.game.elapsed(), 0.0)

    def test_the_clock_runs_from_the_start_of_the_game(self):
        self.game.start_clock()
        self.clock.advance(30)

        self.assertEqual(self.game.elapsed(), 30)

    def test_starting_twice_does_not_restart_the_clock(self):
        self.game.start_clock()
        self.clock.advance(30)
        self.game.start_clock()

        self.assertEqual(self.game.elapsed(), 30)

    def test_the_clock_freezes_when_the_game_ends(self):
        # the summary should read the same however long it is left up
        self.game.start_clock()
        self.clock.advance(45)
        self.game.stop_clock()
        self.clock.advance(600)

        self.assertEqual(self.game.elapsed(), 45)

    def test_stopping_twice_keeps_the_first_reading(self):
        self.game.start_clock()
        self.clock.advance(45)
        self.game.stop_clock()
        self.clock.advance(10)
        self.game.stop_clock()

        self.assertEqual(self.game.elapsed(), 45)

    def test_a_game_that_never_started_cannot_be_stopped(self):
        self.game.stop_clock()

        self.assertIsNone(self.game.stopped)


class TestMoveCounter(unittest.TestCase):
    def setUp(self):
        self.game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))

    def test_a_new_game_has_taken_no_moves(self):
        self.assertEqual(self.game.moves, 0)

    def test_each_step_counts(self):
        self.game.move_player(0, 1)
        self.game.move_player(1, 0)

        self.assertEqual(self.game.moves, 2)

    def test_walking_into_a_wall_is_not_a_move(self):
        self.game.move_player(0, 1)
        self.assertFalse(self.game.move_player(-1, 0))

        self.assertEqual(self.game.moves, 1)

    def test_stepping_outside_the_grid_is_not_a_move(self):
        self.assertFalse(self.game.move_player(0, -1))

        self.assertEqual(self.game.moves, 0)

    def test_a_hint_is_not_a_move(self):
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(time, 'sleep'), \
                contextlib.redirect_stdout(io.StringIO()):
            self.game.show_hint()

        self.assertEqual(self.game.moves, 0)


class TestCollectiblePlacement(unittest.TestCase):
    def grid(self):
        return py_maze.MazeGenerator(5, 6, seed=2024).generate()

    def test_no_collectibles_are_placed_when_none_are_asked_for(self):
        self.assertEqual(py_maze.place_collectibles(self.grid(), 0), set())
        self.assertEqual(py_maze.place_collectibles(self.grid(), -3), set())

    def test_the_number_asked_for_is_placed(self):
        placed = py_maze.place_collectibles(self.grid(), 7, random.Random(1))

        self.assertEqual(len(placed), 7)

    def test_they_land_on_cells_the_player_can_stand_on(self):
        grid = self.grid()
        placed = py_maze.place_collectibles(grid, 10, random.Random(1))

        for x, y in placed:
            self.assertFalse(grid[y][x], "a collectible landed in a wall")

    def test_the_entrance_and_exit_are_left_clear(self):
        grid = self.grid()
        # ask for one on every open cell, so only the excluded ones are left
        placed = py_maze.place_collectibles(grid, 10000, random.Random(1))

        self.assertNotIn(py_maze.find_entrance(grid), placed)
        self.assertNotIn(py_maze.find_exit(grid), placed)

    def test_asking_for_more_than_there_is_room_for_fills_the_maze(self):
        grid = self.grid()
        spots = len(list(py_maze.open_cells(grid))) - 2
        placed = py_maze.place_collectibles(grid, 10000, random.Random(1))

        self.assertEqual(len(placed), spots)

    def test_the_same_seed_scatters_them_the_same_way(self):
        def scatter():
            generator = py_maze.MazeGenerator(5, 6, seed=2024)
            grid = generator.generate()
            return py_maze.place_collectibles(grid, 5, generator.random)

        self.assertEqual(scatter(), scatter())

    def test_a_different_seed_scatters_them_differently(self):
        def scatter(seed):
            generator = py_maze.MazeGenerator(8, 8, seed=seed)
            grid = generator.generate()
            return py_maze.place_collectibles(grid, 6, generator.random)

        self.assertNotEqual(scatter(2024), scatter(2025))


class TestOpenCells(unittest.TestCase):
    def test_only_the_open_cells_are_listed(self):
        grid = grid_from_strings(["* ***", "*   *", "*** *"])

        self.assertEqual(
            list(py_maze.open_cells(grid)),
            [(1, 0), (1, 1), (2, 1), (3, 1), (3, 2)])

    def test_a_solid_grid_has_none(self):
        self.assertEqual(list(py_maze.open_cells(grid_from_strings(["***"]))),
                         [])


class TestCollectingThem(unittest.TestCase):
    # the hand-built maze runs (1,0) (1,1) (2,1) (3,1) (3,2) (3,3) (3,4)

    def game(self, collectibles):
        return py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE),
                                collectibles)

    def test_a_new_game_has_collected_nothing(self):
        game = self.game({(2, 1), (3, 3)})

        self.assertEqual((game.collected, game.total_collectibles), (0, 2))

    def test_stepping_onto_one_picks_it_up(self):
        game = self.game({(1, 1)})
        game.move_player(0, 1)

        self.assertEqual(game.collected, 1)
        self.assertEqual(game.collectibles, set())

    def test_walking_past_an_empty_cell_collects_nothing(self):
        game = self.game({(3, 3)})
        game.move_player(0, 1)

        self.assertEqual(game.collected, 0)

    def test_each_one_is_only_collected_once(self):
        game = self.game({(1, 1)})
        game.move_player(0, 1)
        game.move_player(0, -1)
        game.move_player(0, 1)

        self.assertEqual(game.collected, 1)

    def test_one_on_the_entrance_is_picked_up_at_the_start(self):
        # place_collectibles never does this, but a hand-edited save can
        game = self.game({(1, 0)})

        self.assertEqual(game.collected, 1)
        self.assertEqual(game.collectibles, set())

    def test_walking_the_maze_collects_every_one_on_the_route(self):
        game = self.game({(1, 1), (3, 1), (3, 4)})
        for dx, dy in [(0, 1), (1, 0), (1, 0), (0, 1), (0, 1), (0, 1)]:
            game.move_player(dx, dy)

        self.assertEqual(game.collected, 3)
        self.assertTrue(game.check_win())

    def test_they_are_drawn_on_the_maze(self):
        game = self.game({(2, 1)})
        stdout = io.StringIO()
        with mock.patch.object(game, 'clear_screen'), \
                contextlib.redirect_stdout(stdout):
            game.render()

        self.assertIn("* %s *" % py_maze.COLLECTIBLE_MARKER,
                      stdout.getvalue())

    def test_a_collected_one_stops_being_drawn(self):
        game = self.game({(1, 1)})
        game.move_player(0, 1)
        stdout = io.StringIO()
        with mock.patch.object(game, 'clear_screen'), \
                contextlib.redirect_stdout(stdout):
            game.render()

        self.assertNotIn(py_maze.COLLECTIBLE_MARKER, stdout.getvalue())

    def test_the_player_is_drawn_over_a_collectible(self):
        # the player has to stay visible, and stepping on one takes it
        game = self.game({(1, 1)})
        game.player_x, game.player_y = 1, 1
        stdout = io.StringIO()
        with mock.patch.object(game, 'clear_screen'), \
                contextlib.redirect_stdout(stdout):
            game.render()

        self.assertIn("*o  *", stdout.getvalue())

    def test_the_game_does_not_empty_the_set_it_was_given(self):
        collectibles = {(1, 1)}
        game = self.game(collectibles)
        game.move_player(0, 1)

        self.assertEqual(collectibles, {(1, 1)},
                         "the caller's collectibles should not be emptied")


class TestEndOfGameSummary(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def play(self, keys, collectibles=()):
        # run the game loop against a scripted sequence of keypresses,
        # with the clock ticking a second per keypress
        #
        # Returns:
        #     tuple: (everything the game printed, the game)

        game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE),
                                collectibles, clock=self.clock)

        def key(timeout=None):
            self.clock.advance(1)
            return keys.pop(0)

        stdout = io.StringIO()
        with mock.patch.object(game, 'clear_screen'), \
                mock.patch.object(game, 'get_key', side_effect=key), \
                contextlib.redirect_stdout(stdout):
            game.play()

        return stdout.getvalue(), game

    def win(self, collectibles=()):
        # the only route out, then the keypress the win screen waits on
        return self.play(['s', 'd', 'd', 's', 's', 's', 'x'], collectibles)

    def test_the_win_screen_summarizes_the_time_and_the_moves(self):
        output, _ = self.win()

        self.assertIn('Congratulations', output)
        self.assertIn('Time:  0:06', output)
        self.assertIn('Moves: 6', output)

    def test_the_win_screen_tallies_the_collectibles(self):
        output, _ = self.win({(2, 1), (3, 3), (1, 1)})

        self.assertIn('Collected: 3 of 3', output)

    def test_collectibles_left_behind_are_still_tallied(self):
        # (1, 3) sits in the dead end the winning route never enters
        output, _ = self.win({(2, 1), (1, 3)})

        self.assertIn('Collected: 1 of 2', output)

    def test_quitting_summarizes_the_game_so_far(self):
        output, _ = self.play(['s', 'd', 'q'])

        self.assertIn('Thanks for playing', output)
        self.assertIn('Time:  0:03', output)
        self.assertIn('Moves: 2', output)

    def test_the_summary_does_not_mention_a_maze_without_collectibles(self):
        output, _ = self.win()

        self.assertNotIn('Collected', output)

    def test_the_clock_stops_at_the_win_rather_than_at_the_last_key(self):
        # the win screen waits for a keypress, which must not be timed
        _, game = self.win()

        self.assertEqual(game.elapsed(), 6)

    def test_the_status_line_is_drawn_under_the_maze_while_playing(self):
        output, _ = self.play(['s', 'q'])

        self.assertIn('time 0:', output)
        self.assertIn('moves 1', output)

    def test_the_status_line_counts_the_collectibles(self):
        output, _ = self.play(['s', 'q'], {(1, 1), (3, 3)})

        self.assertIn('collected 1/2', output)


class TestWinBanner(unittest.TestCase):
    def banner(self, encoding):
        # Returns:
        #     str: The banner a console with that encoding is given

        stream = mock.Mock()
        stream.encoding = encoding
        return py_maze.win_banner(stream)

    def test_a_console_that_can_carry_the_emoji_gets_it(self):
        self.assertEqual(self.banner('utf-8'), py_maze.WIN_BANNER)

    def test_a_legacy_code_page_gets_the_plain_banner(self):
        for encoding in ('cp437', 'cp1252', 'ascii', 'latin-1'):
            self.assertEqual(self.banner(encoding), py_maze.PLAIN_WIN_BANNER)

    def test_an_encoding_python_does_not_know_is_not_risked(self):
        self.assertEqual(self.banner('no-such-encoding'),
                         py_maze.PLAIN_WIN_BANNER)

    def test_a_stream_that_names_no_encoding_takes_anything(self):
        self.assertEqual(py_maze.win_banner(io.StringIO()),
                         py_maze.WIN_BANNER)

    def test_both_banners_congratulate_the_player(self):
        self.assertIn('Congratulations', py_maze.WIN_BANNER)
        self.assertIn('Congratulations', py_maze.PLAIN_WIN_BANNER)

    def test_the_plain_banner_is_plain_ascii(self):
        # the point of it: every code page can carry every character
        self.assertEqual(
            py_maze.PLAIN_WIN_BANNER.encode('ascii').decode('ascii'),
            py_maze.PLAIN_WIN_BANNER)

    def test_the_emoji_banner_is_what_a_legacy_console_choked_on(self):
        # without the fallback this is the UnicodeEncodeError the player
        # was handed instead of the congratulations
        with self.assertRaises(UnicodeEncodeError):
            py_maze.WIN_BANNER.encode('cp437')

    def test_winning_on_a_legacy_console_prints_the_congratulations(self):
        game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))
        console = LegacyConsole()
        with mock.patch.object(game, 'clear_screen'), \
                mock.patch.object(game, 'get_key',
                                  side_effect=['s', 'd', 'd', 's', 's', 's',
                                               'x']), \
                contextlib.redirect_stdout(console):
            game.play()

        self.assertIn(py_maze.PLAIN_WIN_BANNER, console.getvalue())
        self.assertNotIn(py_maze.WIN_BANNER, console.getvalue())


class TestCanEncode(unittest.TestCase):
    def stream_with(self, encoding):
        stream = mock.Mock()
        stream.encoding = encoding
        return stream

    def test_text_the_encoding_carries_is_allowed(self):
        self.assertTrue(py_maze.can_encode('plain text',
                                           self.stream_with('ascii')))

    def test_text_the_encoding_cannot_carry_is_refused(self):
        self.assertFalse(py_maze.can_encode('\N{PARTY POPPER}',
                                            self.stream_with('ascii')))

    def test_an_unknown_encoding_is_refused(self):
        self.assertFalse(py_maze.can_encode('plain text',
                                            self.stream_with('not-real')))

    def test_a_stream_with_no_encoding_takes_anything(self):
        self.assertTrue(py_maze.can_encode('\N{PARTY POPPER}', io.StringIO()))

    def test_standard_output_is_the_default_stream(self):
        with mock.patch.object(sys, 'stdout', io.StringIO()):
            self.assertTrue(py_maze.can_encode('\N{PARTY POPPER}'))


class TestCanDisplay(unittest.TestCase):
    # a console cell is not the same question as a code page. The cell
    # holds one UCS-2 code unit, so a character above the basic
    # multilingual plane is stored as U+FFFD and drawn as a replacement
    # character on a console reporting utf-8, which encodes it happily.
    # Measured 09.14.2026 on a console allocated with AllocConsole and
    # read back with ReadConsoleOutputCharacterW: two replacement cells
    # where the party poppers were written, with PYTHONIOENCODING forced
    # to utf-8 and with it removed alike

    POPPER = '\N{PARTY POPPER}'

    def console(self, encoding='utf-8'):
        # Returns:
        #     A stream standing in for a console screen buffer: it names
        #     an encoding and answers as a terminal

        stream = mock.Mock()
        stream.encoding = encoding
        return stream

    def on_windows(self, stream, terminal=True, windows_terminal=False):
        # the console host the glyph is written to, as the three things
        # can_display reads it off: the platform, whether the stream is
        # a terminal at all, and whether Windows Terminal announced
        # itself in the environment
        #
        # Returns:
        #     A context manager holding all three in place

        environment = dict(os.environ)
        environment.pop(py_maze.WINDOWS_TERMINAL_VARIABLE, None)
        if windows_terminal:
            environment[py_maze.WINDOWS_TERMINAL_VARIABLE] = '1'

        stack = contextlib.ExitStack()
        stack.enter_context(mock.patch.object(sys, 'platform', 'win32'))
        stack.enter_context(mock.patch.dict(os.environ, environment,
                                            clear=True))
        stack.enter_context(mock.patch.object(py_maze.rendering,
                                              'is_a_terminal',
                                              return_value=terminal))
        return stack

    def test_a_console_cell_cannot_hold_a_character_above_the_plane(self):
        with self.on_windows(self.console()):
            self.assertFalse(py_maze.can_display(self.POPPER, self.console()))

    def test_the_same_console_takes_a_character_inside_it(self):
        with self.on_windows(self.console()):
            self.assertTrue(py_maze.can_display('Solved!', self.console()))

    def test_windows_terminal_draws_what_the_console_host_cannot(self):
        with self.on_windows(self.console(), windows_terminal=True):
            self.assertTrue(py_maze.can_display(self.POPPER, self.console()))

    def test_a_redirected_stream_is_a_file_rather_than_a_buffer(self):
        with self.on_windows(self.console(), terminal=False):
            self.assertTrue(py_maze.can_display(self.POPPER, self.console()))

    def test_no_other_platform_draws_a_cell_at_a_time(self):
        with mock.patch.object(sys, 'platform', 'linux'), \
                mock.patch.object(py_maze.rendering, 'is_a_terminal',
                                  return_value=True):
            self.assertTrue(py_maze.can_display(self.POPPER, self.console()))

    def test_the_encoding_is_still_asked_first(self):
        # the older half of the question, which every platform answers:
        # a code page that cannot carry the glyph refuses it wherever
        # the text was going
        with mock.patch.object(sys, 'platform', 'linux'):
            self.assertFalse(py_maze.can_display(self.POPPER,
                                                 self.console('cp437')))

    def test_a_stream_with_no_encoding_takes_anything(self):
        self.assertTrue(py_maze.can_display(self.POPPER, io.StringIO()))

    def test_standard_output_is_the_default_stream(self):
        with mock.patch.object(sys, 'stdout', io.StringIO()):
            self.assertTrue(py_maze.can_display(self.POPPER))

    def test_the_plane_it_names_is_the_one_the_cell_holds(self):
        # a UCS-2 cell holds a code unit, so the boundary is the last
        # code point that fits in one
        self.assertEqual(py_maze.LAST_BMP_CODE_POINT, 0xFFFF)
        self.assertGreater(ord(self.POPPER), py_maze.LAST_BMP_CODE_POINT)
        self.assertGreater(ord('\N{SKULL}'), py_maze.LAST_BMP_CODE_POINT)


class TestBannersOnAConsoleThatCannotDrawThem(unittest.TestCase):
    # what the defect looked like to a player: a console reporting
    # utf-8, which the encoding question passes, and a pair of
    # replacement characters where the glyphs were promised

    def console(self):
        stream = mock.Mock()
        stream.encoding = 'utf-8'
        return stream

    def on_a_console_host(self):
        stack = contextlib.ExitStack()
        environment = dict(os.environ)
        environment.pop(py_maze.WINDOWS_TERMINAL_VARIABLE, None)
        stack.enter_context(mock.patch.object(sys, 'platform', 'win32'))
        stack.enter_context(mock.patch.dict(os.environ, environment,
                                            clear=True))
        stack.enter_context(mock.patch.object(py_maze.rendering,
                                              'is_a_terminal',
                                              return_value=True))
        return stack

    def test_the_win_banner_falls_back_to_the_plain_wording(self):
        with self.on_a_console_host():
            self.assertEqual(py_maze.win_banner(self.console()),
                             py_maze.PLAIN_WIN_BANNER)

    def test_the_caught_banner_falls_back_as_well(self):
        with self.on_a_console_host():
            self.assertEqual(py_maze.caught_banner(self.console()),
                             py_maze.PLAIN_CAUGHT_BANNER)

    def test_the_encoding_alone_would_have_passed_both(self):
        # the reason the fallback never fired: utf-8 encodes both
        # glyphs, so the older question answers yes to each
        self.assertTrue(py_maze.can_encode(py_maze.WIN_BANNER,
                                           self.console()))
        self.assertTrue(py_maze.can_encode(py_maze.CAUGHT_BANNER,
                                           self.console()))


class TestChaser(unittest.TestCase):
    # the antagonist is a cell and a clock: where it steps comes from
    # the solver the game already runs, when it steps from a preset
    # number of moves a second

    def setUp(self):
        self.grid = grid_from_strings(TestMazeGame.MAZE)
        self.path = py_maze.solve_maze(self.grid)
        self.chaser = py_maze.Chaser(py_maze.find_entrance(self.grid))

    def run_for(self, steps, target):
        # let the clock pass one interval at a time, so the chaser takes
        # a step at a time rather than a stall's worth at once
        now = 0.0
        for _ in range(steps):
            now += self.chaser.interval
            self.chaser.advance(now, self.grid, target)

    def test_it_waits_on_the_cell_it_was_placed_on(self):
        self.assertEqual(self.chaser.cell(), (1, 0))
        self.assertFalse(self.chaser.started)
        self.assertEqual(self.chaser.moves, 0)

    def test_the_reasonable_point_is_past_halfway_and_inside_the_range(self):
        self.assertEqual(self.chaser.point, py_maze.DEFAULT_CHASE_POINT)
        self.assertGreater(py_maze.DEFAULT_CHASE_POINT, 50)
        self.assertGreaterEqual(py_maze.DEFAULT_CHASE_POINT,
                                py_maze.MIN_CHASE_POINT)
        self.assertLessEqual(py_maze.DEFAULT_CHASE_POINT,
                             py_maze.MAX_CHASE_POINT)

    def test_the_presets_run_from_the_slowest_to_the_fastest(self):
        self.assertEqual(py_maze.CHASE_SPEEDS, (1, 2, 3, 4, 5, 6))
        self.assertEqual(py_maze.MIN_CHASE_SPEED, 0)
        self.assertEqual(py_maze.MAX_CHASE_SPEED,
                         len(py_maze.CHASE_SPEEDS) - 1)

    def test_a_preset_is_the_moves_it_makes_in_a_second(self):
        for preset, a_second in enumerate(py_maze.CHASE_SPEEDS):
            with self.subTest(preset=preset):
                chaser = py_maze.Chaser((1, 0), speed=preset)

                self.assertAlmostEqual(chaser.interval, 1.0 / a_second)

    def test_the_reasonable_speed_is_one_a_moving_player_matches(self):
        # slow enough that a player who keeps moving cannot be caught by
        # the chaser alone, which is what the default is for
        self.assertEqual(self.chaser.speed, py_maze.DEFAULT_CHASE_SPEED)
        self.assertLess(py_maze.CHASE_SPEEDS[py_maze.DEFAULT_CHASE_SPEED],
                        py_maze.CHASE_SPEEDS[py_maze.MAX_CHASE_SPEED])

    def test_a_speed_outside_the_presets_is_held_inside_them(self):
        self.assertEqual(py_maze.Chaser((1, 0), speed=-4).speed,
                         py_maze.MIN_CHASE_SPEED)
        self.assertEqual(py_maze.Chaser((1, 0), speed=99).speed,
                         py_maze.MAX_CHASE_SPEED)

    def test_a_point_outside_the_range_is_held_inside_it(self):
        # the point is read the way the speed is, so the range holds for
        # a caller building a game as well as for the option
        self.assertEqual(py_maze.Chaser((1, 0), point=0).point,
                         py_maze.MIN_CHASE_POINT)
        self.assertEqual(
            py_maze.Chaser((1, 0), point=py_maze.MAX_CHASE_POINT + 1).point,
            py_maze.MAX_CHASE_POINT)
        self.assertEqual(py_maze.Chaser((1, 0), point=61.5).point, 62)

    def test_a_point_that_is_no_number_at_all_still_names_a_place(self):
        # a nan names no place on the range in either direction, and
        # progress * 100 >= nan is never true, so an unguarded one left
        # a chase that never began and said nothing about why
        chaser = py_maze.Chaser((1, 0), point=float('nan'))

        self.assertEqual(chaser.point, py_maze.MIN_CHASE_POINT)
        self.assertTrue(chaser.begins(1.0))

    def test_a_point_of_nought_does_not_catch_the_player_where_they_stand(self):
        # the chaser waits on the entrance the player starts on, so a
        # point of 0 would have begins() answering True there and the
        # game caught before the first keypress - the one thing the
        # chaser's own docstring promises cannot happen
        chaser = py_maze.Chaser(py_maze.find_entrance(self.grid), point=0)
        entrance = py_maze.find_entrance(self.grid)

        self.assertFalse(chaser.chasing(0.0, self.grid, entrance, self.path))
        self.assertFalse(chaser.catches(entrance))

    def test_nothing_starts_it_short_of_the_chase_point(self):
        for progress in (None, 0.0, 0.54):
            with self.subTest(progress=progress):
                self.assertFalse(self.chaser.begins(progress))

    def test_reaching_the_chase_point_starts_it(self):
        self.assertTrue(self.chaser.begins(0.55))
        self.assertTrue(self.chaser.begins(1.0))

    def test_a_waiting_chaser_takes_no_step_however_long_it_waits(self):
        self.assertEqual(self.chaser.advance(99, self.grid, (3, 4)), 0)
        self.assertEqual(self.chaser.cell(), (1, 0))

    def test_a_waiting_chaser_catches_nobody_it_is_standing_on(self):
        # it waits on the entrance, which is where the player starts
        self.assertEqual(self.chaser.cell(), (1, 0))
        self.assertFalse(self.chaser.catches((1, 0)))

    def test_the_first_move_falls_a_whole_interval_after_it_starts(self):
        # the player has the frame it appeared on to react to it
        self.chaser.start(10.0)

        self.assertTrue(self.chaser.started)
        self.assertEqual(self.chaser.advance(10.0, self.grid, (3, 4)), 0)
        self.assertEqual(
            self.chaser.advance(10.0 + self.chaser.interval,
                                self.grid, (3, 4)), 1)

    def test_starting_a_chase_twice_does_not_move_its_first_step(self):
        self.chaser.start(10.0)
        due = self.chaser.next_move
        self.chaser.start(90.0)

        self.assertEqual(self.chaser.next_move, due)

    def test_it_steps_along_the_way_to_the_player(self):
        self.chaser.start(0.0)
        self.run_for(1, (3, 4))

        self.assertEqual(self.chaser.cell(), self.path[1])
        self.assertEqual(self.chaser.moves, 1)

    def test_it_never_steps_into_a_wall(self):
        self.chaser.start(0.0)
        now = 0.0
        for _ in range(20):
            now += self.chaser.interval
            self.chaser.advance(now, self.grid, (3, 4))
            x, y = self.chaser.cell()

            self.assertFalse(self.grid[y][x], 'the chaser walked into a wall')

    def test_it_reaches_the_player_and_stays_there(self):
        self.chaser.start(0.0)
        self.run_for(20, (3, 4))

        self.assertEqual(self.chaser.cell(), (3, 4))
        self.assertTrue(self.chaser.catches((3, 4)))

    def test_it_heads_wherever_the_player_went_since_its_last_step(self):
        # the way to the player is solved every step, so nothing has to
        # be recomputed when they turn round
        self.chaser.start(0.0)
        self.run_for(1, (1, 1))

        self.assertEqual(self.chaser.cell(), (1, 1))

    def test_a_stalled_game_does_not_hand_it_the_whole_maze(self):
        self.chaser.start(0.0)

        self.assertEqual(self.chaser.advance(1000.0, self.grid, (3, 4)),
                         py_maze.MAX_CHASE_CATCH_UP)

    def test_a_step_that_moved_nothing_is_not_a_step_it_reports(self):
        # a chaser standing on the player it has caught finds no way to
        # step, and the moves the clock owed it are not moves it made
        self.chaser.start(0.0)
        self.chaser.x, self.chaser.y = (3, 4)

        self.assertEqual(self.chaser.advance(1000.0, self.grid, (3, 4)), 0)
        self.assertEqual(self.chaser.moves, 0)

    def test_what_it_reports_is_what_its_own_tally_counted(self):
        # Chaser.moves only ever rises on a step that moved it, and the
        # count handed back is the number a caller asking how hard the
        # chase was wanted
        self.chaser.start(0.0)
        taken = self.chaser.advance(1000.0, self.grid, (3, 4))

        self.assertEqual(taken, self.chaser.moves)

    def test_a_chaser_with_nowhere_to_go_still_leaves_the_loop(self):
        # the cap counts the moves the clock owed rather than the steps
        # that came of them, so a stall over a chaser that cannot move
        # is not a walk through every move the stall passed over
        self.chaser.start(0.0)
        self.chaser.x, self.chaser.y = (3, 4)
        self.chaser.advance(1000.0, self.grid, (3, 4))

        self.assertGreater(self.chaser.next_move, 1000.0)

    def test_a_speed_that_names_no_preset_is_held_inside_them(self):
        # the speed a library caller hands over is read by the rule
        # --chase-speed reads its number with, so a value that names no
        # preset builds a chaser rather than raising before one can run
        for speed, preset in ((float('inf'), py_maze.MAX_CHASE_SPEED),
                              (float('nan'), py_maze.MIN_CHASE_SPEED),
                              (9, py_maze.MAX_CHASE_SPEED),
                              (-4, py_maze.MIN_CHASE_SPEED)):
            with self.subTest(speed=speed):
                self.assertEqual(py_maze.Chaser((1, 0), speed=speed).speed,
                                 preset)

    def test_a_decimal_speed_rounds_to_the_preset_it_names(self):
        # int() truncated it, so a chaser built with 2.6 moved at the
        # preset below the one --chase-speed 2.6 gives it
        self.assertEqual(py_maze.Chaser((1, 0), speed=2.6).speed, 3)
        self.assertEqual(py_maze.Chaser((1, 0), speed=2.4).speed, 2)

    def test_the_debt_a_stall_left_is_written_off_rather_than_owed(self):
        # the moves the stall passed over are forgiven, so the chaser
        # does not then run flat out until it has worked through them
        self.chaser.start(0.0)
        self.chaser.advance(1000.0, self.grid, (3, 4))

        self.assertEqual(self.chaser.advance(1000.0, self.grid, (3, 4)), 0)

    def test_the_chase_begins_the_first_time_the_point_is_reached(self):
        # halfway is three of the six steps, which is short of 55%
        self.assertFalse(self.chaser.chasing(0.0, self.grid, self.path[3],
                                             self.path))
        self.assertTrue(self.chaser.chasing(0.0, self.grid, self.path[4],
                                            self.path))

    def test_a_chase_once_begun_never_stops(self):
        self.chaser.chasing(0.0, self.grid, self.path[-1], self.path)

        # back at the entrance, with none of the maze walked
        self.assertTrue(self.chaser.chasing(0.0, self.grid, self.path[0],
                                            self.path))


class TestChaseSetting(unittest.TestCase):
    # the rule --chase-point and --chase-speed share

    def test_a_whole_number_inside_the_range_is_left_alone(self):
        self.assertEqual(py_maze.chase_setting(55, 20, 90), 55)

    def test_a_number_under_the_range_resolves_to_the_bottom_of_it(self):
        self.assertEqual(py_maze.chase_setting(5, 20, 90), 20)

    def test_a_number_over_the_range_resolves_to_the_top_of_it(self):
        self.assertEqual(py_maze.chase_setting(200, 20, 90), 90)

    def test_a_decimal_rounds_to_the_nearest_whole_number(self):
        self.assertEqual(py_maze.chase_setting(60.4, 20, 90), 60)
        self.assertEqual(py_maze.chase_setting(60.5, 20, 90), 61)
        self.assertEqual(py_maze.chase_setting(60.6, 20, 90), 61)

    def test_a_half_rounds_away_from_zero_rather_than_to_the_even(self):
        # round() would send 2.5 to 2, which is not the nearest whole
        # number a player means
        self.assertEqual(py_maze.chase_setting(2.5, 0, 5), 3)

    def test_a_negative_decimal_rounds_before_it_is_held(self):
        self.assertEqual(py_maze.chase_setting(-2.5, 0, 5), 0)

    def test_an_infinity_resolves_to_the_end_it_runs_past(self):
        # nothing on the command line reaches this, chase_number naming
        # the value in a notice first, but a front end built on
        # chase_game() and reading its numbers out of a file does, and
        # the range is what it asked to be held inside
        self.assertEqual(py_maze.chase_setting(float('inf'), 20, 90), 90)
        self.assertEqual(py_maze.chase_setting(float('-inf'), 20, 90), 20)

    def test_a_number_that_is_no_number_resolves_to_the_bottom(self):
        # a nan is no place on the range in either direction, so the
        # bottom of it is where it lands rather than the ValueError the
        # rounding used to raise
        self.assertEqual(py_maze.chase_setting(float('nan'), 20, 90), 20)
        self.assertEqual(py_maze.chase_setting(float('nan'), 0, 5), 0)

    def test_every_number_it_is_given_answers_a_whole_one(self):
        # the table promises an int, so the settings a caller cannot
        # round are settled here rather than raising out of it
        for number in (float('inf'), float('-inf'), float('nan'),
                       2.5, 200, -8):
            with self.subTest(number=number):
                self.assertIsInstance(py_maze.chase_setting(number, 0, 5),
                                      int)


class TestChaseMode(unittest.TestCase):
    # the game with a chaser in it: the same grid, the same solver, the
    # same renderer and the same key loop, played with something behind

    def setUp(self):
        self.grid = grid_from_strings(TestMazeGame.MAZE)
        self.path = py_maze.solve_maze(self.grid)
        self.clock = FakeClock()
        self.chaser = py_maze.Chaser(py_maze.find_entrance(self.grid))
        self.game = py_maze.MazeGame(self.grid, chaser=self.chaser,
                                     clock=self.clock)
        self.game.start_clock()

    def walk_to(self, index):
        # move the player along the solution as far as the given cell
        for x, y in self.path[1:index + 1]:
            self.game.move_player(x - self.game.player_x,
                                  y - self.game.player_y)
            self.game.advance_chase()

    def test_the_plain_game_has_nothing_chasing_it(self):
        plain = py_maze.MazeGame(self.grid)

        self.assertIsNone(plain.chaser)
        self.assertIsNone(plain.outcome)
        self.assertIsNone(plain.solution)
        self.assertEqual(plain.advance_chase(), 0)
        self.assertFalse(plain.caught())

    def test_the_plain_game_waits_the_moment_it_always_has(self):
        self.assertEqual(py_maze.MazeGame(self.grid).tick(),
                         py_maze.TICK_SECONDS)

    def test_the_solution_is_solved_once_rather_than_a_step_at_a_time(self):
        self.assertEqual(self.game.solution, self.path)

    def test_a_chase_over_an_unsolvable_maze_pays_for_one_search(self):
        # the game searched when it was built and came back with None,
        # which is an answer rather than the absence of one. Every tick
        # after that forwards the answer and is believed, so ten ticks
        # buy no second search: the chase can never begin, and finding
        # that out again on every tick is what the reading of None costs
        blocked = grid_from_strings([
            "* ***",
            "*   *",
            "*****",
            "*   *",
            "*** *",
        ])

        with mock.patch.object(py_maze.game, 'solve_maze') as built, \
                mock.patch.object(py_maze.solving, 'solve_maze') as ticked:
            built.return_value = None
            ticked.return_value = None
            game = py_maze.MazeGame(
                blocked, clock=FakeClock(),
                chaser=py_maze.Chaser(py_maze.find_entrance(blocked)))
            game.start_clock()
            for _ in range(10):
                self.assertEqual(game.advance_chase(), 0)

        self.assertIsNone(game.solution)
        self.assertEqual(built.call_count, 1)
        self.assertEqual(ticked.call_count, 0)

    def test_the_chaser_is_not_drawn_before_the_chase_begins(self):
        self.assertNotIn(py_maze.CHASER_MARKER, ''.join(self.game.frame()))

    def test_walking_far_enough_in_sets_the_chase_going(self):
        self.walk_to(3)
        self.assertFalse(self.chaser.started)

        self.walk_to(4)
        self.assertTrue(self.chaser.started)

    def test_the_chaser_is_drawn_once_the_chase_has_begun(self):
        self.walk_to(4)

        self.assertIn(py_maze.CHASER_MARKER, ''.join(self.game.frame()))

    def test_the_chaser_is_drawn_over_the_player(self):
        # the step that catches them is a picture of it rather than a
        # frame that looks like every other
        self.walk_to(4)
        self.chaser.x, self.chaser.y = self.game.player_cell()
        drawn = self.game.frame()[1 + self.game.player_y]

        self.assertEqual(drawn[self.game.player_x], py_maze.CHASER_MARKER)

    def test_the_chaser_moves_on_the_clock_rather_than_the_keyboard(self):
        self.walk_to(4)
        where = self.chaser.cell()

        self.clock.advance(self.chaser.interval)
        self.game.advance_chase()

        self.assertNotEqual(self.chaser.cell(), where)

    def test_standing_still_is_what_a_chase_punishes(self):
        self.walk_to(4)
        for _ in range(40):
            self.clock.advance(self.chaser.interval)
            self.game.advance_chase()
            if self.game.caught():
                break

        self.assertTrue(self.game.caught())

    def test_the_tick_is_never_longer_than_the_chaser_step(self):
        for preset in range(py_maze.MIN_CHASE_SPEED,
                            py_maze.MAX_CHASE_SPEED + 1):
            with self.subTest(preset=preset):
                game = py_maze.MazeGame(
                    self.grid, chaser=py_maze.Chaser((1, 0), speed=preset))

                self.assertLessEqual(game.tick(), py_maze.TICK_SECONDS)
                self.assertLessEqual(game.tick(), game.chaser.interval)

    def test_a_built_game_holds_the_point_inside_the_range_too(self):
        # chase_game() is the surface a library caller builds a chase
        # from, and nothing between it and the chaser reads the number:
        # a point of 0 would leave the chase begun on the entrance the
        # player is standing on, caught before the first keypress
        game = py_maze.chase_game(self.grid, chase_point=0)

        self.assertEqual(game.chaser.point, py_maze.MIN_CHASE_POINT)
        self.assertEqual(game.advance_chase(), 0)
        self.assertFalse(game.caught())

    def test_a_built_game_settles_a_point_that_is_no_number(self):
        # the quiet half of the same gap: progress * 100 >= nan is never
        # true, so the chase never began and nothing said why
        game = py_maze.chase_game(self.grid,
                                  chase_point=float('nan'),
                                  chase_speed=float('nan'))

        self.assertEqual(game.chaser.point, py_maze.MIN_CHASE_POINT)
        self.assertEqual(game.chaser.speed, py_maze.MIN_CHASE_SPEED)

    def test_a_built_game_holds_a_point_past_the_top_of_the_range(self):
        game = py_maze.chase_game(self.grid,
                                  chase_point=py_maze.MAX_CHASE_POINT + 1)

        self.assertEqual(game.chaser.point, py_maze.MAX_CHASE_POINT)


class TestCaughtBanner(unittest.TestCase):
    def banner(self, encoding):
        # Returns:
        #     str: The banner a console with that encoding is given

        stream = mock.Mock()
        stream.encoding = encoding
        return py_maze.caught_banner(stream)

    def test_a_console_that_can_carry_the_emoji_gets_it(self):
        self.assertEqual(self.banner('utf-8'), py_maze.CAUGHT_BANNER)

    def test_a_legacy_code_page_gets_the_plain_banner(self):
        for encoding in ('cp437', 'cp1252', 'ascii', 'latin-1'):
            with self.subTest(encoding=encoding):
                self.assertEqual(self.banner(encoding),
                                 py_maze.PLAIN_CAUGHT_BANNER)

    def test_a_stream_that_names_no_encoding_takes_anything(self):
        self.assertEqual(py_maze.caught_banner(io.StringIO()),
                         py_maze.CAUGHT_BANNER)

    def test_both_banners_say_the_same_thing(self):
        self.assertIn('Caught', py_maze.CAUGHT_BANNER)
        self.assertIn('Caught', py_maze.PLAIN_CAUGHT_BANNER)

    def test_the_plain_banner_is_plain_ascii(self):
        # the point of it: every code page can carry every character
        self.assertEqual(
            py_maze.PLAIN_CAUGHT_BANNER.encode('ascii').decode('ascii'),
            py_maze.PLAIN_CAUGHT_BANNER)


class TestChasedGameEnds(unittest.TestCase):
    # being caught ends the run the way the exit does, with a summary
    # saying which of the two happened rather than a second screen

    def chaser(self, **settings):
        return py_maze.Chaser((1, 0), **settings)

    def test_reaching_the_exit_ends_it_as_it_always_did(self):
        # the clock never moves, so the chaser never does either: the
        # player walks out the way they walk out of the plain game
        session = PlaySession(TestMazeGame.ROUTE + ['x'],
                              chaser=self.chaser()).play()
        printed = session.output.getvalue()

        self.assertIn(py_maze.WIN_BANNER, printed)
        self.assertIn(py_maze.ESCAPED_OUTCOME, printed)
        self.assertNotIn(py_maze.CAUGHT_OUTCOME, printed)

    def test_being_caught_ends_it_the_same_way(self):
        session = PlaySession(['s', 'd', 'd', 's'] + [None] * 20,
                              chaser=self.chaser(), ticking=True).play()
        printed = session.output.getvalue()

        self.assertTrue(session.game.caught())
        self.assertIn(py_maze.CAUGHT_BANNER, printed)
        self.assertIn(py_maze.CAUGHT_OUTCOME, printed)
        self.assertNotIn(py_maze.WIN_BANNER, printed)

    def test_a_key_the_game_ignores_does_not_freeze_the_chase(self):
        # the clock ran while the key was held down, so the turn it took
        # is a turn of the loop like the turns nothing was pressed on:
        # a key the game has no use for is not a way to stand still
        session = PlaySession(['s', 'd', 'd', 's'] + ['z'] * 20,
                              chaser=self.chaser(), ticking=True).play()

        self.assertTrue(session.game.caught())
        self.assertIn(py_maze.CAUGHT_OUTCOME, session.output.getvalue())

    def test_a_key_the_game_ignores_still_moves_nobody(self):
        # the chaser advancing on it does not make it a step: the maze
        # is where it was and the move tally with it
        session = PlaySession(['s'] + ['z'] * 5 + ['q'],
                              chaser=self.chaser(), ticking=True).play()

        self.assertEqual(session.game.moves, 1)

    def test_the_caught_screen_lands_under_the_maze(self):
        session = PlaySession(['s', 'd', 'd', 's'] + [None] * 20,
                              chaser=self.chaser(), ticking=True).play()
        lines = session.screen().lines()

        self.assertEqual(lines[:session.rows()], session.game.frame())
        self.assertIn('Time', '\n'.join(lines[session.rows():]))
        self.assertIn('Outcome', '\n'.join(lines[session.rows():]))

    def test_the_summary_names_which_of_the_two_happened(self):
        self.assertEqual(
            py_maze.summary_lines(75, 12, outcome=py_maze.CAUGHT_OUTCOME),
            ["Time:  1:15", "Moves: 12", "Outcome: caught by the chaser"])

    def test_the_plain_game_has_one_way_out_and_names_none(self):
        session = PlaySession(TestMazeGame.ROUTE + ['x']).play()

        self.assertIsNone(session.game.outcome)
        self.assertNotIn('Outcome', session.output.getvalue())

    def test_quitting_a_chase_is_neither_of_them(self):
        session = PlaySession(['s', 'q'], chaser=self.chaser()).play()

        self.assertIsNone(session.game.outcome)
        self.assertNotIn('Outcome', session.output.getvalue())


class TestTheEndingIsGivenRowsOfItsOwn(unittest.TestCase):
    # a chased summary carries one tally the plain one does not - the
    # Outcome line - so a chased ending is a row taller. Nothing
    # reserved rows for what is printed under the frame, so on a console
    # the plain ending exactly fits the chased one took the screen up a
    # row as it went out and the frame's first line, the start marker,
    # went off the top with it. Measured on a real console at 100 by 28
    # with a 9 by 7 maze, walked to the exit and caught alike

    COLUMNS = 100

    def height(self):
        # the console the plain game's ending exactly fills: its frame,
        # the lines printed under it, and the row the cursor is left on
        # by the last of them
        #
        # Returns:
        #     int: Rows the console holds

        game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))
        return (len(game.frame()) +
                len(game.ending(py_maze.WIN_BANNER, py_maze.EXIT_PROMPT)) + 1)

    def frame_height(self):
        # the console the frame alone fills, which is the one an ending
        # too short to need the rows above cannot be printed under: the
        # cursor is already on the bottom row
        #
        # Returns:
        #     int: Rows the console holds

        game = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))
        return len(game.frame())

    def dismissing_heights(self, chased=False):
        # the consoles an interrupt dismissing an ending was read on.
        # The tightest is the one it exactly fits: the frame cut down to
        # its last maze row, the summary already printed under it, the
        # goodbye's two lines, and the row the last newline leaves the
        # cursor on. The sweep counts up from there to the first console
        # that leaves the frame uncut, which is the same three parts
        # measured against the whole frame rather than the row it is cut
        # down to.
        #
        # Both ends are read off the game, so a taller maze widens the
        # sweep rather than leaving its top console still cut - the span
        # between them is len(maze) - 1, which a written-down number
        # matches only by coincidence. On the suite's maze that is 16
        # through 20 rows, which is where the defect was measured: the
        # screen scrolled 2 rows at 16, 17 and 18, 1 at 19 and none by
        # 20. A chased summary carries the Outcome line a plain one does
        # not, so both ends sit a row higher, and a console below the
        # tightest holds the goodbye at no height at all
        #
        # Args:
        #     chased: True for a game played with a chaser, whose
        #         summary is the row taller
        #
        # Returns:
        #     range: Rows each console of the sweep holds

        game = py_maze.MazeGame(
            grid_from_strings(TestMazeGame.MAZE),
            chaser=py_maze.Chaser((1, 0)) if chased else None)
        if chased:
            game.outcome = py_maze.ESCAPED_OUTCOME

        # what sits under the frame at every height of the sweep: the
        # ending, the goodbye's two lines and the row the last newline
        # leaves the cursor on
        under = len(
            game.ending(py_maze.WIN_BANNER, py_maze.EXIT_PROMPT)) + 3

        # the frame cut as far as it goes: the start marker, one maze
        # row and the foot of the screen
        window = len(game.frame()) - len(game.maze) + 1

        return range(window + under, len(game.frame()) + under + 1)

    def play(self, keys, chaser=None, ticking=False, rows=None):
        # play a game out on that console, the ending included
        #
        # Args:
        #     rows: A console of another height, for an ending measured
        #         against a different one. None for the console the
        #         plain game's ending exactly fills
        #
        # Returns:
        #     tuple: (the session, the screen it was played on)

        if rows is None:
            rows = self.height()
        session = PlaySession(keys, chaser=chaser, ticking=ticking)
        session.play(sizes=[terminal_size(self.COLUMNS, rows)])

        return session, session.screen(height=rows, width=self.COLUMNS)

    def ending(self, session, banner):
        # Returns:
        #     list: The lines the game printed under its frame

        return session.game.ending(banner, py_maze.EXIT_PROMPT)

    def frame_foot_at(self, lines, frame):
        # the row the frame's foot starts on, found on the screen
        # rather than counted back from the bottom of it. The foot -
        # the end marker, the tally, the spacer and the controls line -
        # is what the maze window is cut down to, so where it landed is
        # how tall the frame was drawn
        #
        # Args:
        #     lines: The screen, read back a row at a time
        #     frame: The play screen the game would draw in full
        #
        # Returns:
        #     int: Index of the first of the foot's rows

        foot = frame[-py_maze.FRAME_FOOT_ROWS:]
        for index in range(len(lines) - len(foot) + 1):
            row = lines[index:index + len(foot)]
            # the end marker names the maze rows under a cut window, so
            # it is read by what it opens with. Every other line of the
            # foot is matched as it always was
            if marks(row[0], foot[0]) and row[1:] == foot[1:]:
                return index

        self.fail('the frame foot is nowhere on the screen')

    def assert_the_frame_survived(self, session, screen, banner):
        # the frame and the ending are both on the console, in that
        # order, with nothing scrolled off the top to make room
        ending = self.ending(session, banner)
        lines = screen.lines()

        self.assertEqual(screen.scrolls, 0)
        self.assertTrue(marks(lines[0], 'start'),
                        'the top row reads %r' % lines[0])
        self.assertTrue(any(marks(line, 'end') for line in lines),
                        'no row of the screen holds the end marker')
        self.assertIn(session.game.status(), lines)
        self.assertIn(py_maze.CONTROLS_LINE, lines)

        # the ending sits on the rows the frame gave up and the ones
        # below it, and the row the last line's newline left the cursor
        # on is the bottom of the screen
        self.assertEqual(lines[len(lines) - len(ending) - 1:-1], ending)
        self.assertEqual(lines[-1], '')

    def test_a_chased_ending_is_a_row_taller_than_a_plain_one(self):
        # the premise of the tests below, read off the game rather than
        # written down here: the Outcome line is the row the console
        # the plain ending exactly fills does not have
        plain = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE))
        chased = py_maze.MazeGame(grid_from_strings(TestMazeGame.MAZE),
                                  chaser=py_maze.Chaser((1, 0)))
        chased.outcome = py_maze.CAUGHT_OUTCOME

        self.assertEqual(
            len(chased.ending(py_maze.CAUGHT_BANNER, py_maze.EXIT_PROMPT)),
            len(plain.ending(py_maze.WIN_BANNER, py_maze.EXIT_PROMPT)) + 1)

    def test_the_sweep_runs_from_a_cut_frame_to_a_whole_one(self):
        # the other premise of the sweep below, and the one its two
        # ends are derived to hold: the tightest console has the maze
        # window down to a single row, and the tallest leaves the frame
        # uncut. Nothing else asserts what either end is for - each
        # swept test checks only what the height it was handed implies -
        # so a sweep narrowed to one console passes them all.
        #
        # The start marker is checked on each end first, the guard the
        # rest of the class takes before reading an index off the
        # screen: a row index is only where the game drew something
        # while nothing has scrolled off the top. A frame drawn with k
        # maze rows more than the end claims, on a console that scrolls
        # k rows to pay for them, leaves the foot on the same index -
        # and that is the state a frame fit a row too short reaches at
        # the tightest end, which is the defect this class exists to
        # catch
        sweep = self.dismissing_heights()
        keys = TestMazeGame.ROUTE + [KeyboardInterrupt]

        session, screen = self.play(keys, rows=sweep[0])
        frame = session.game.frame()
        lines = screen.lines()
        self.assertTrue(marks(lines[0], 'start'),
                        'the top row reads %r' % lines[0])
        self.assertEqual(self.frame_foot_at(lines, frame),
                         py_maze.FRAME_HEAD_ROWS + 1)

        session, screen = self.play(keys, rows=sweep[-1])
        frame = session.game.frame()
        lines = screen.lines()
        self.assertEqual(lines[0], 'start')
        self.assertEqual(self.frame_foot_at(lines, frame),
                         len(frame) - py_maze.FRAME_FOOT_ROWS)

    def test_the_plain_game_fills_the_console_its_ending_needs(self):
        # the console is sized for this one, so the whole frame is drawn
        # and no row of the maze is given up: what the tests below are
        # measured against
        session, screen = self.play(TestMazeGame.ROUTE + [None])
        frame = session.game.frame()

        self.assert_the_frame_survived(session, screen, py_maze.WIN_BANNER)
        self.assertEqual(screen.lines()[:len(frame)], frame)

    def test_a_chase_played_to_a_catch_keeps_the_start_marker(self):
        session, screen = self.play(['s', 'd', 'd', 's'] + [None] * 20,
                                    chaser=py_maze.Chaser((1, 0)),
                                    ticking=True)

        self.assertTrue(session.game.caught())
        self.assert_the_frame_survived(session, screen, py_maze.CAUGHT_BANNER)

    def test_a_chase_played_to_the_exit_keeps_it_too(self):
        # both endings are a row taller than the plain one, so both
        # scrolled the screen
        session, screen = self.play(TestMazeGame.ROUTE + [None],
                                    chaser=py_maze.Chaser((1, 0)))

        self.assertEqual(session.game.outcome, py_maze.ESCAPED_OUTCOME)
        self.assert_the_frame_survived(session, screen, py_maze.WIN_BANNER)

    def test_the_maze_is_what_the_extra_row_costs(self):
        # the frame is cut the way a shrunken console cuts it: the maze
        # is a window and gives a row up, and the foot of the screen -
        # the end marker, the tally, the spacer and the controls line -
        # stays where it is.
        #
        # How tall it was drawn is measured by finding that foot on the
        # screen, the one idiom this class has for the question: a
        # screen reads back at its full height however little was
        # written on it, so a slice cut by arithmetic is as long as the
        # arithmetic and says nothing about what the game drew.
        #
        # The foot's own contents are asserted by that search rather
        # than below: frame_foot_at matches the foot's rows against the
        # frame and fails the test outright when they are nowhere on
        # the screen, so the length line pins a row the rows were found
        # on. Where the ending landed on this play is the subject of
        # test_a_chase_played_to_a_catch_keeps_the_start_marker, which
        # asserts it through assert_the_frame_survived on the same keys
        # and the same console
        session, screen = self.play(['s', 'd', 'd', 's'] + [None] * 20,
                                    chaser=py_maze.Chaser((1, 0)),
                                    ticking=True)
        frame = session.game.frame()
        lines = screen.lines()
        drawn = lines[:self.frame_foot_at(lines, frame) +
                      py_maze.FRAME_FOOT_ROWS]

        self.assertEqual(screen.scrolls, 0)
        self.assertTrue(marks(drawn[0], 'start'),
                        'the top row reads %r' % drawn[0])
        self.assertEqual(len(drawn), len(frame) - 1)

    def test_the_rows_the_frame_gave_up_are_wiped_before_they_are_used(self):
        # a line printed over a row writes across it rather than
        # clearing it, so the ending's blank lines would read as
        # whatever the maze had on those rows
        session, screen = self.play(['s', 'd', 'd', 's'] + [None] * 20,
                                    chaser=py_maze.Chaser((1, 0)),
                                    ticking=True)
        ending = self.ending(session, py_maze.CAUGHT_BANNER)
        blanks = [index for index, line in enumerate(ending) if not line]
        lines = screen.lines()

        self.assertTrue(blanks, 'the ending prints no blank line at all')
        self.assertEqual(screen.scrolls, 0)
        for index in blanks:
            self.assertEqual(lines[len(lines) - len(ending) - 1 + index], '')

    def test_quitting_prints_its_ending_under_the_frame_as_well(self):
        # the parting message is an ending like any other: it waits for
        # no key and so needs three rows fewer, which this console has,
        # and the frame keeps every row of its maze
        session, screen = self.play(['s', 'q'],
                                    chaser=py_maze.Chaser((1, 0)))
        frame = session.game.frame()
        ending = session.game.ending(py_maze.QUIT_MESSAGE)
        lines = screen.lines()

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(lines[:len(frame)], frame)
        self.assertEqual(lines[len(frame):len(frame) + len(ending)], ending)

    def test_an_interrupt_is_given_rows_of_its_own_as_well(self):
        # Ctrl+C is the third way out of the same maze. Its goodbye is
        # two lines rather than a summary, so the console it shows on is
        # the one the frame alone fills: printed straight under the
        # frame it took the screen up two rows and the start marker went
        # off the top with them. Nothing is drawn afterwards - play()
        # returns and cli() returns EXIT_OK - so the scrolled frame is
        # what the player is left looking at
        session, screen = self.play(['s', KeyboardInterrupt],
                                    rows=self.frame_height())
        lines = screen.lines()

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(lines[0], 'start')
        self.assertEqual(lines[-3:], ['', py_maze.GOODBYE_MESSAGE, ''])

    def test_the_maze_is_what_an_interrupt_costs_too(self):
        # the frame is cut for it the way it is cut for the other two:
        # the maze gives the rows up and the foot of the screen stays.
        # Found on the screen rather than sliced off the bottom of one,
        # for the reason the other two give.
        #
        # The foot's own contents are asserted by that search rather
        # than below: frame_foot_at matches the foot's rows against the
        # frame and fails the test outright when they are nowhere on
        # the screen, so the length line pins a row the rows were found
        # on. Where the goodbye landed on this play is the subject of
        # test_an_interrupt_is_given_rows_of_its_own_as_well, which
        # asserts it on the same keys and the same console
        session, screen = self.play(['s', KeyboardInterrupt],
                                    rows=self.frame_height())
        frame = session.game.frame()
        lines = screen.lines()
        drawn = lines[:self.frame_foot_at(lines, frame) +
                      py_maze.FRAME_FOOT_ROWS]

        self.assertTrue(marks(drawn[0], 'start'),
                        'the top row reads %r' % drawn[0])
        self.assertEqual(len(drawn), len(frame) - 3)

    def assert_the_goodbye_landed_under(self, session, screen, banner):
        # the summary is still where the player was reading it, the
        # goodbye is in rows under it rather than on the one row the
        # summary left over, and nothing went off the top to pay for
        # them
        ending = self.ending(session, banner)
        lines = screen.lines()

        self.assertEqual(screen.scrolls, 0)
        self.assertTrue(marks(lines[0], 'start'),
                        'the top row reads %r' % lines[0])
        self.assertEqual(lines[-len(ending) - 3:-3], ending)
        self.assertEqual(lines[-3:], ['', py_maze.GOODBYE_MESSAGE, ''])

    def test_an_interrupt_dismissing_an_ending_leaves_it_on_screen(self):
        # the win screen is already printed under the frame, and the
        # rows it is on are rows the frame gave up. The goodbye asks for
        # two more, so the frame is cut for the summary and the goodbye
        # together and both are written back: cutting it for the goodbye
        # alone would draw the maze over what the player has just been
        # told, and printing the goodbye onto the one row left would
        # take the start marker off the top.
        #
        # Swept across every console the defect was read on rather than
        # the one the plain ending exactly fills: it scrolled at every
        # one of them but the tallest, those being the heights where the
        # maze window has fewest rows left to give
        for rows in self.dismissing_heights():
            with self.subTest(rows=rows):
                session, screen = self.play(
                    TestMazeGame.ROUTE + [KeyboardInterrupt], rows=rows)

                self.assert_the_goodbye_landed_under(session, screen,
                                                     py_maze.WIN_BANNER)

    def test_an_interrupt_dismissing_a_chased_ending_does_the_same(self):
        # a chased summary is a row taller, so the tightest console of
        # its sweep is a row taller too and each one is that much
        # shorter of the goodbye: the rows are counted rather than
        # assumed
        for rows in self.dismissing_heights(chased=True):
            with self.subTest(rows=rows):
                session, screen = self.play(
                    TestMazeGame.ROUTE + [KeyboardInterrupt],
                    chaser=py_maze.Chaser((1, 0)), rows=rows)

                self.assertEqual(session.game.outcome,
                                 py_maze.ESCAPED_OUTCOME)
                self.assert_the_goodbye_landed_under(session, screen,
                                                     py_maze.WIN_BANNER)

    def test_the_maze_is_what_dismissing_an_ending_costs(self):
        # the frame is cut for it the way it is cut everywhere else: the
        # maze window gives the rows up and the foot of the screen - the
        # end marker, the tally, the spacer and the controls line -
        # stays where it is.
        #
        # What it gives up is whatever the console has left once the
        # summary, the goodbye and the cursor's own row are taken off
        # it, so it is read off the height rather than written down: the
        # window is down to a single maze row on the tightest console of
        # the sweep and the frame is not cut at all on the tallest.
        #
        # How tall the frame was drawn is measured by finding its foot
        # on the screen, not by slicing the ending off the bottom of
        # one: a screen reads back at its full height however little was
        # written on it, so a slice is as long as the arithmetic that
        # cut it and says nothing about what the game drew
        for rows in self.dismissing_heights():
            with self.subTest(rows=rows):
                session, screen = self.play(
                    TestMazeGame.ROUTE + [KeyboardInterrupt], rows=rows)
                ending = self.ending(session, py_maze.WIN_BANNER)
                frame = session.game.frame()
                lines = screen.lines()
                foot = self.frame_foot_at(lines, frame)
                drawn = lines[:foot + py_maze.FRAME_FOOT_ROWS]

                self.assertTrue(marks(drawn[0], 'start'),
                                'the top row reads %r' % drawn[0])
                self.assertEqual(len(drawn),
                                 min(len(frame), rows - len(ending) - 3))
                self.assertEqual(lines[len(drawn):len(drawn) + len(ending)],
                                 ending)

    def test_the_summary_is_written_back_rather_than_left_behind(self):
        # the rows it moves onto held the maze a moment ago, and a line
        # printed over a row writes across it rather than clearing it,
        # so a tally shorter than the banner it replaces would read with
        # the tail of the banner still behind it
        session, screen = self.play(TestMazeGame.ROUTE + [KeyboardInterrupt])
        ending = self.ending(session, py_maze.WIN_BANNER)
        lines = screen.lines()
        blanks = [index for index, line in enumerate(ending) if not line]

        self.assertTrue(blanks, 'the ending prints no blank line at all')
        for index in blanks:
            self.assertEqual(lines[len(lines) - len(ending) - 3 + index], '')

    def grown(self, keys, short, tall):
        # play the game out on a console the player makes taller once
        # the win screen is on it: one render opens the game, one
        # follows each keypress, and one more cuts the frame for the
        # ending finish prints. Every render after those is the
        # interrupt's own
        #
        # Returns:
        #     tuple: (the session, the screen it was left on)

        session = PlaySession(keys)
        before = [terminal_size(self.COLUMNS, short)] * (len(keys) + 1)
        session.play(sizes=before + [terminal_size(self.COLUMNS, tall)])

        return session, session.screen(height=tall, width=self.COLUMNS)

    def test_a_console_grown_between_the_two_keeps_the_frame_whole(self):
        # the rows the first ending was printed on are rows the frame
        # gave up, and a console the player drags taller hands them
        # back: the redraw writes the frame over them again. Wiping
        # the rows that ending was on would then clear rows of the
        # frame just drawn, and the rows at the bottom of it are the
        # foot of the screen - the end marker, the tally, the spacer
        # and the controls line
        session, screen = self.grown(TestMazeGame.ROUTE + [KeyboardInterrupt],
                                     self.height() - 3, self.height() + 10)
        frame = session.game.frame()
        ending = self.ending(session, py_maze.WIN_BANNER)
        lines = screen.lines()

        self.assertEqual(screen.scrolls, 0)
        self.assertEqual(lines[:len(frame)], frame)
        self.assertEqual(lines[len(frame):len(frame) + len(ending)], ending)
        self.assertEqual(lines[len(frame) + len(ending):
                               len(frame) + len(ending) + 2],
                         ['', py_maze.GOODBYE_MESSAGE])


class TestCollectibleCount(unittest.TestCase):
    def test_accepts_nought_and_above(self):
        self.assertEqual(py_maze.collectible_count('0'), 0)
        self.assertEqual(py_maze.collectible_count('12'), 12)

    def test_rejects_negative_counts(self):
        with self.assertRaises(argparse.ArgumentTypeError) as caught:
            py_maze.collectible_count('-1')

        self.assertIn('cannot be negative', str(caught.exception))

    def test_rejects_non_numeric_counts(self):
        with self.assertRaises(argparse.ArgumentTypeError) as caught:
            py_maze.collectible_count('lots')

        self.assertIn('whole number', str(caught.exception))


class TestSaveFile(unittest.TestCase):
    MAZE = [
        "* ***",
        "*   *",
        "*** *",
        "*   *",
        "*** *",
    ]

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def test_a_save_is_the_maze_under_a_header(self):
        lines = py_maze.save_lines(grid_from_strings(self.MAZE))

        self.assertEqual(lines[0], py_maze.SAVE_HEADER)
        self.assertEqual(lines[1:], self.MAZE)

    def test_the_seed_is_recorded_when_it_is_known(self):
        lines = py_maze.save_lines(grid_from_strings(self.MAZE), seed=2024)

        self.assertEqual(lines[1], "# seed: 2024")

    def test_an_unknown_seed_is_left_out(self):
        lines = py_maze.save_lines(grid_from_strings(self.MAZE))

        self.assertNotIn("# seed:", '\n'.join(lines))

    def test_collectibles_are_drawn_into_the_maze(self):
        lines = py_maze.save_lines(grid_from_strings(self.MAZE), {(2, 1)})

        self.assertEqual(lines[2], "* %s *" % py_maze.COLLECTIBLE_MARKER)

    def test_a_maze_survives_a_round_trip(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        collectibles = py_maze.place_collectibles(grid, 5, random.Random(1))
        py_maze.write_save(self.path, grid, collectibles, 2024)

        self.assertEqual(py_maze.read_save(self.path),
                         (grid, collectibles, 2024))

    def test_a_text_seed_survives_a_round_trip(self):
        grid = grid_from_strings(self.MAZE)
        py_maze.write_save(self.path, grid, seed='winter')

        self.assertEqual(py_maze.read_save(self.path), (grid, set(), 'winter'))

    def test_a_save_without_a_seed_loads_without_one(self):
        py_maze.write_save(self.path, grid_from_strings(self.MAZE))
        _, _, seed = py_maze.read_save(self.path)

        self.assertIsNone(seed)

    def test_a_saved_file_ends_with_a_newline(self):
        py_maze.write_save(self.path, grid_from_strings(self.MAZE))
        with open(self.path, encoding='utf-8') as handle:
            self.assertTrue(handle.read().endswith('\n'))

    def test_blank_lines_and_notes_are_ignored(self):
        text = "%s\n# a maze worth keeping\n\n%s\n" % (
            py_maze.SAVE_HEADER, '\n'.join(self.MAZE))
        grid, collectibles, seed = py_maze.parse_save(text)

        self.assertEqual(grid, grid_from_strings(self.MAZE))
        self.assertEqual((collectibles, seed), (set(), None))

    def test_a_saved_maze_is_playable(self):
        grid, collectibles, _ = py_maze.parse_save(
            "%s\n* ***\n*  $*\n*** *\n" % py_maze.SAVE_HEADER)
        game = py_maze.MazeGame(grid, collectibles)

        self.assertEqual((game.player_x, game.player_y), (1, 0))
        self.assertEqual(game.total_collectibles, 1)
        self.assertTrue(game.move_player(0, 1))

    def test_a_file_without_the_header_is_read_as_a_plain_picture(self):
        # a py_maze picture with its header cut off is drawn with the
        # characters the format uses, so it needs no options to load
        grid, _, _ = py_maze.parse_save('\n'.join(self.MAZE), 'maze.txt')

        self.assertEqual(grid, grid_from_strings(self.MAZE))

    def test_a_file_that_is_not_a_maze_at_all_is_rejected(self):
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("just some notes\n", 'notes.txt')

        self.assertIn('not a py_maze save file', str(caught.exception))
        self.assertIn('notes.txt', str(caught.exception))

    def test_a_header_below_the_maze_is_rejected(self):
        # the header has to come first, or a reader cannot know which
        # characters the lines above it were drawn with
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("*   *\n%s\n" % py_maze.SAVE_HEADER)

        self.assertIn('comes after the maze', str(caught.exception))
        self.assertIn('line 2', str(caught.exception))

    def test_an_empty_file_is_rejected(self):
        with self.assertRaises(py_maze.SaveFileError):
            py_maze.parse_save('')

    def test_a_header_with_no_maze_under_it_is_rejected(self):
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("%s\n# seed: 2024\n" % py_maze.SAVE_HEADER)

        self.assertIn('no maze in it', str(caught.exception))

    def test_a_newer_save_format_is_rejected(self):
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("# py_maze save 99\n* *\n")

        self.assertIn('99', str(caught.exception))
        self.assertIn('not supported', str(caught.exception))

    def test_a_ragged_maze_is_rejected(self):
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("%s\n* ***\n*  *\n" % py_maze.SAVE_HEADER)

        self.assertIn('line 3', str(caught.exception))
        self.assertIn('expected 5', str(caught.exception))

    def test_an_unknown_character_is_rejected(self):
        # a solved maze pasted back in, rather than a saved one
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("%s\n*.***\n" % py_maze.SAVE_HEADER)

        self.assertIn("'.'", str(caught.exception))
        self.assertIn('line 2', str(caught.exception))

    def test_a_missing_file_raises_an_os_error(self):
        with self.assertRaises(OSError):
            py_maze.read_save(os.path.join(self.directory.name, 'nowhere'))


# Drives main() end to end, with the keyboard and the animation standing
# in for a real terminal.
class MainRunner:
    def run_main(self, argv=(), response='n', terminal=True, stdin=None):
        # Returns:
        #     tuple: (what main printed, the patched animate_search)

        stdout = io.StringIO()
        size = terminal_size(200, 80) if terminal else None
        with mock.patch.object(sys, 'argv', ['py_maze'] + list(argv)), \
                mock.patch.object(sys, 'stdin', io.StringIO(stdin or '')), \
                measuring(size), \
                mock.patch.object(py_maze.cli, 'read_response',
                                  side_effect=[response]), \
                mock.patch.object(py_maze.cli, 'animate_search',
                                  return_value=[(1, 0)]) as animate, \
                contextlib.redirect_stdout(stdout):
            py_maze.main()

        return stdout.getvalue(), animate

    def run_main_failing(self, argv=(), stdin=None):
        # drive main() through a failure, so the code it exits with and
        # the message it leaves on standard error can both be read
        #
        # Returns:
        #     tuple: (the status code, standard error, standard output)

        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, 'argv', ['py_maze'] + list(argv)), \
                mock.patch.object(sys, 'stdin', io.StringIO(stdin or '')), \
                measuring(terminal_size(200, 80)), \
                contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as caught:
                py_maze.main()

        return caught.exception.code, stderr.getvalue(), stdout.getvalue()

    def maze_of(self, output):
        # Returns:
        #     str: The maze main printed, without the markers around it
        lines = output.splitlines()
        return '\n'.join(
            lines[lines.index('start') + 1:lines.index('end')])

    def grid_of(self, output):
        # Returns:
        #     list: The maze main printed, read back as a grid
        return grid_from_strings(self.maze_of(output).splitlines())


class TestMain(MainRunner, unittest.TestCase):
    def test_a_plain_run_prints_an_unsolved_maze(self):
        output, animate = self.run_main()

        self.assertNotIn(py_maze.SOLUTION_MARKER, self.maze_of(output))
        self.assertEqual(animate.call_count, 0)

    def test_the_default_maze_is_the_normal_preset(self):
        width, height = py_maze.DIFFICULTIES[py_maze.DEFAULT_DIFFICULTY]
        output, _ = self.run_main()

        self.assertEqual(len(self.maze_of(output).splitlines()), height * 2 + 1)
        self.assertEqual(len(self.maze_of(output).splitlines()[0]),
                         width * 2 + 1)

    def test_a_difficulty_sets_the_size(self):
        width, height = py_maze.DIFFICULTIES['easy']
        output, _ = self.run_main(['-d', 'easy'])

        self.assertEqual(len(self.maze_of(output).splitlines()), height * 2 + 1)

    def test_solve_overlays_the_solution(self):
        output, animate = self.run_main(['--solve'])

        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))
        self.assertEqual(animate.call_count, 0)

    def test_animate_runs_the_search_on_a_terminal(self):
        output, animate = self.run_main(['--animate'])

        self.assertEqual(animate.call_count, 1)
        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))

    def test_animate_falls_back_to_solving_when_the_output_is_piped(self):
        # there is no screen to animate over, but the solution is still
        # worth printing
        output, animate = self.run_main(['--animate'], terminal=False)

        self.assertEqual(animate.call_count, 0)
        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))

    def test_the_seed_is_reported_so_the_maze_can_be_replayed(self):
        output, _ = self.run_main(['--seed', '2024'])

        self.assertIn('seed: 2024', output)

    def test_the_same_seed_prints_the_same_maze(self):
        first, _ = self.run_main(['--seed', '2024'])
        second, _ = self.run_main(['--seed', '2024'])

        self.assertEqual(self.maze_of(first), self.maze_of(second))

    def test_an_unseeded_run_reports_the_seed_it_chose(self):
        output, _ = self.run_main()
        reported = re.search(r'^seed: (\d+)$', output, re.MULTILINE)

        self.assertIsNotNone(reported, "every run should report its seed")
        self.assertLess(int(reported.group(1)), py_maze.MAX_SEED)

    def test_answering_yes_starts_the_game(self):
        with mock.patch.object(py_maze.modes, 'MazeGame') as game:
            self.run_main(response='y')

        game.return_value.play.assert_called_once_with()

    def test_answering_no_says_goodbye(self):
        output, _ = self.run_main(response='n')

        self.assertIn(py_maze.GOODBYE_MESSAGE, output)

    def test_collectibles_are_scattered_over_the_maze(self):
        output, _ = self.run_main(['-c', '4', '--seed', '2024'])

        self.assertEqual(self.maze_of(output).count(
            py_maze.COLLECTIBLE_MARKER), 4)

    def test_a_plain_run_scatters_none(self):
        output, _ = self.run_main()

        self.assertNotIn(py_maze.COLLECTIBLE_MARKER, self.maze_of(output))

    def test_the_same_seed_scatters_them_the_same_way(self):
        first, _ = self.run_main(['-c', '4', '--seed', '2024'])
        second, _ = self.run_main(['-c', '4', '--seed', '2024'])

        self.assertEqual(self.maze_of(first), self.maze_of(second))

    def test_collectibles_are_still_visible_on_a_solved_maze(self):
        output, _ = self.run_main(['-c', '4', '--seed', '2024', '--solve'])
        maze = self.maze_of(output)

        self.assertEqual(maze.count(py_maze.COLLECTIBLE_MARKER), 4)
        self.assertIn(py_maze.SOLUTION_MARKER, maze)

    def test_the_game_is_handed_the_collectibles(self):
        with mock.patch.object(py_maze.modes, 'MazeGame') as game:
            self.run_main(['-c', '3', '--seed', '2024'], response='y')

        _, collectibles = game.call_args[0]
        self.assertEqual(len(collectibles), 3)


class TestMainSaveAndLoad(MainRunner, unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def test_save_writes_a_file_and_says_so(self):
        output, _ = self.run_main(['--save', self.path, '--seed', '2024'])

        self.assertIn('saved: %s' % self.path, output)
        self.assertTrue(os.path.exists(self.path))

    def test_a_saved_maze_loads_back_exactly(self):
        saved, _ = self.run_main(
            ['-o', self.path, '-c', '4', '--seed', '2024'])
        loaded, _ = self.run_main(['--load', self.path])

        self.assertEqual(self.maze_of(loaded), self.maze_of(saved))

    def test_a_loaded_maze_reports_the_seed_it_was_saved_from(self):
        self.run_main(['--save', self.path, '--seed', '2024'])
        output, _ = self.run_main(['-l', self.path])

        self.assertIn('Loading maze...', output)
        self.assertIn('seed: 2024', output)

    def test_a_loaded_maze_ignores_the_generation_options(self):
        # the maze is 6 by 7 whatever --difficulty and --width ask for
        self.run_main(['--save', self.path, '-w', '6', '-H', '7'])
        output, _ = self.run_main(['--load', self.path, '-d', 'hard',
                                   '-w', '20'])

        self.assertEqual(len(self.maze_of(output).splitlines()), 7 * 2 + 1)

    def test_a_loaded_maze_ignores_the_carving_options(self):
        # build_maze hands back the saved grid before --algorithm and
        # --braid are read, so the file is played back exactly as it stands
        self.run_main(['--save', self.path, '--seed', '2024'])
        plain, _ = self.run_main(['--load', self.path])
        carved, _ = self.run_main(['--load', self.path, '-A', 'division',
                                   '--braid', '1'])

        self.assertEqual(self.maze_of(carved), self.maze_of(plain))

    def test_the_load_help_names_the_options_it_ignores(self):
        # a help that names only some of them reads as though the rest
        # applied, which is the whole of what the option is being asked
        help_text = ' '.join(py_maze.build_parser().format_help().split())

        self.assertIn('the size, seed, algorithm, braid and collectible '
                      'options do not apply', help_text)

    def test_a_loaded_maze_can_be_solved(self):
        self.run_main(['--save', self.path, '--seed', '2024'])
        output, _ = self.run_main(['--load', self.path, '--solve'])

        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))

    def test_a_loaded_maze_keeps_its_collectibles(self):
        self.run_main(['--save', self.path, '-c', '4', '--seed', '2024'])
        with mock.patch.object(py_maze.modes, 'MazeGame') as game:
            self.run_main(['--load', self.path], response='y')

        _, collectibles = game.call_args[0]
        self.assertEqual(len(collectibles), 4)

    def test_a_maze_with_no_seed_to_report_says_nothing_about_one(self):
        py_maze.write_save(self.path,
                           py_maze.MazeGenerator(3, 3, seed=1).generate())
        output, _ = self.run_main(['--load', self.path])

        self.assertNotIn('seed:', output)

    def test_loading_a_missing_file_exits_with_a_message(self):
        missing = os.path.join(self.directory.name, 'nowhere.txt')
        code, message, _ = self.run_main_failing(['--load', missing])

        self.assertEqual(code, py_maze.EXIT_FILE_ERROR)
        self.assertIn('py_maze:', message)
        self.assertIn('nowhere.txt', message)

    def test_loading_something_that_is_not_a_maze_exits_with_a_message(self):
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write("just some notes\n")

        code, message, _ = self.run_main_failing(['--load', self.path])

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
        self.assertIn('not a py_maze save file', message)

    def test_saving_somewhere_unwritable_exits_with_a_message(self):
        unwritable = os.path.join(self.directory.name, 'no', 'such', 'dir.txt')
        code, message, _ = self.run_main_failing(['--save', unwritable])

        self.assertEqual(code, py_maze.EXIT_FILE_ERROR)
        self.assertIn('py_maze:', message)


class TestMainAlgorithmAndBraid(MainRunner, unittest.TestCase):
    # the two options end to end, against the maze the library carves for
    # the same seed, so the command line and the package cannot disagree

    def carved(self, algorithm=None, seed=2024):
        # Returns:
        #     str: The maze py_maze.MazeGenerator carves for that seed
        generator = py_maze.MazeGenerator(
            6, 6, seed=seed,
            algorithm=algorithm or py_maze.DEFAULT_ALGORITHM)
        return '\n'.join(py_maze.maze_lines(generator.generate()))

    def test_a_bare_run_still_carves_by_backtracking(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024'])

        self.assertEqual(self.maze_of(output), self.carved())

    def test_each_algorithm_prints_the_maze_it_carves(self):
        for name in py_maze.ALGORITHMS:
            with self.subTest(algorithm=name):
                output, _ = self.run_main(
                    ['-d', 'easy', '--seed', '2024', '--algorithm', name])

                self.assertEqual(self.maze_of(output), self.carved(name))

    def test_the_short_flag_carves_the_same_maze_as_the_long_one(self):
        short, _ = self.run_main(['-d', 'easy', '-s', '2024', '-A', 'prim'])
        long, _ = self.run_main(
            ['-d', 'easy', '-s', '2024', '--algorithm', 'prim'])

        self.assertEqual(self.maze_of(short), self.maze_of(long))

    def test_braiding_opens_the_dead_ends_of_the_printed_maze(self):
        plain, _ = self.run_main(['--seed', '2024'])
        braided, _ = self.run_main(['--seed', '2024', '--braid'])

        self.assertEqual(dead_end_count(self.grid_of(braided)), 0)
        self.assertGreater(dead_end_count(self.grid_of(plain)), 0)

    def test_a_braided_run_is_repeatable_from_its_seed(self):
        first, _ = self.run_main(['--seed', '2024', '--braid', '0.5'])
        second, _ = self.run_main(['--seed', '2024', '--braid', '0.5'])

        self.assertEqual(self.maze_of(first), self.maze_of(second))

    def test_braiding_leaves_the_pickups_alone_when_it_is_not_asked_for(self):
        # braiding draws no random numbers at a share of none, so the
        # pickups fall where the seed has always put them
        without, _ = self.run_main(['--seed', '2024', '-c', '5'])
        generator = py_maze.MazeGenerator(9, 11, seed=2024)
        grid = generator.generate()
        expected = py_maze.place_collectibles(grid, 5, generator.random)

        self.assertEqual(
            self.maze_of(without),
            '\n'.join(py_maze.maze_lines(
                grid, py_maze.collectible_overlay(expected))))

    def test_a_braided_maze_can_be_solved_from_the_command_line(self):
        output, _ = self.run_main(['--seed', '2024', '--braid', '-S'])

        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))

    def test_a_braided_maze_saves_and_loads_as_it_stands(self):
        # the save file is the picture of the maze, so nothing about it
        # has to know the maze was braided or which algorithm carved it
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = os.path.join(directory.name, 'braided.txt')

        saved, _ = self.run_main(
            ['--seed', '2024', '-A', 'prim', '--braid', '-o', path])
        loaded, _ = self.run_main(['--load', path])

        self.assertEqual(self.maze_of(loaded), self.maze_of(saved))


# A maze whose exit cannot be reached, for the runs that have to notice
UNSOLVABLE_SAVE = "# py_maze save 1\n* *\n***\n* *\n"


class TestQuietOption(MainRunner, unittest.TestCase):
    # --quiet keeps standard output to the maze alone, so a run being
    # read by another program carries nothing it did not ask for

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def test_it_is_off_until_it_is_asked_for(self):
        self.assertFalse(py_maze.build_parser().parse_args([]).quiet)

    def test_either_flag_turns_it_on(self):
        for flag in ['--quiet', '-q']:
            self.assertTrue(py_maze.build_parser().parse_args([flag]).quiet)

    def test_a_quiet_run_prints_the_maze_and_nothing_else(self):
        drawn = py_maze.maze_lines(
            py_maze.MazeGenerator(6, 6, seed=2024).generate())
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '--quiet'])

        self.assertEqual(output, "start\n%s\nend\n" % '\n'.join(drawn))

    def test_the_maze_is_the_one_a_loud_run_prints(self):
        loud, _ = self.run_main(['-d', 'easy', '--seed', '2024'])
        quiet, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q'])

        self.assertEqual(self.maze_of(quiet), self.maze_of(loud))

    def test_it_says_nothing_about_the_banner_or_the_seed(self):
        output, _ = self.run_main(['--seed', '2024', '-q'])

        self.assertNotIn('Generating maze...', output)
        self.assertNotIn('seed:', output)

    def test_a_quiet_load_says_nothing_about_loading(self):
        self.run_main(['--save', self.path, '--seed', '2024'])
        output, _ = self.run_main(['--load', self.path, '-q'])

        self.assertNotIn('Loading maze...', output)
        self.assertNotIn('seed:', output)

    def test_a_quiet_save_says_nothing_about_saving(self):
        output, _ = self.run_main(['--save', self.path, '-q'])

        self.assertNotIn('saved:', output)
        self.assertTrue(os.path.exists(self.path))

    def test_a_quiet_run_does_not_ask_whether_to_play(self):
        with mock.patch.object(py_maze.modes, 'MazeGame') as game:
            output, _ = self.run_main(['-q'], response='y')

        self.assertNotIn('Would you like to play', output)
        self.assertEqual(game.call_count, 0)

    def test_a_solved_quiet_run_still_draws_the_solution(self):
        output, _ = self.run_main(['-d', 'easy', '-s', '2024', '-q', '-S'])

        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))


class TestStatsOption(MainRunner, unittest.TestCase):
    # --stats reports what the maze measures under the maze itself, in the
    # style of the status line, and changes nothing about the picture

    # the two tallies counted over the drawn picture rather than over the
    # cells --difficulty asks for, which are the two the help line and the
    # options page both undertake to name
    PICTURE_KEYS = ('cells', 'open')

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def write(self, text):
        # Returns:
        #     str: The path a file of that text was written to
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(text)
        return self.path

    def measured(self, output):
        # the tally lines the run printed under the maze
        #
        # Returns:
        #     list: The lines after the end marker that read as tallies

        lines = output.splitlines()
        after = lines[lines.index('end') + 1:]
        return [line for line in after if line.startswith(('cells ',
                                                           'longest '))]

    def test_it_is_off_until_it_is_asked_for(self):
        self.assertFalse(py_maze.build_parser().parse_args([]).stats)
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q'])

        self.assertEqual(self.measured(output), [])

    def test_it_prints_the_measurements_under_the_maze(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--stats'])
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        self.assertEqual(self.measured(output),
                         py_maze.stats_lines(py_maze.maze_stats(grid)))

    def test_the_maze_itself_is_the_one_a_run_without_it_prints(self):
        plain, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q'])
        measured, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                     '--stats'])

        self.assertEqual(self.maze_of(measured), self.maze_of(plain))

    def test_a_quiet_run_still_reports_them(self):
        # --quiet drops what was never asked for, and this was asked for,
        # which is how --solve is already read
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--stats'])

        self.assertEqual(len(self.measured(output)), 2)

    def test_they_sit_above_the_seed_line_a_loud_run_prints(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '--stats'])
        lines = output.splitlines()

        self.assertLess(lines.index(self.measured(output)[0]),
                        lines.index('seed: 2024'))

    def test_a_document_run_prints_the_document_alone(self):
        # the run's whole standard output is read by a program, so a tally
        # printed into it would be a tally the program has to parse past.
        # The numbers are not dropped, only moved: they go under the
        # document's own `stats` key, which is where a program reads them
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '--stats',
                                   '-f', 'json'])

        self.assertNotIn('longest corridor', output)
        self.assertEqual(json.loads(output)['stats'],
                         py_maze.maze_stats(
                             py_maze.MazeGenerator(6, 6, seed=2024)
                             .generate()))

    def test_a_solved_run_does_not_search_a_second_time(self):
        # the route --solve found is handed to the measurement rather than
        # the maze being solved again for it
        with mock.patch.object(py_maze.analysis, 'solve_maze') as solve:
            output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                       '-S', '--stats'])

        self.assertEqual(solve.call_count, 0)
        self.assertEqual(len(self.measured(output)), 2)

    def test_an_unsolved_run_searches_once_for_the_route_it_reports(self):
        with mock.patch.object(py_maze.analysis, 'solve_maze') as solve:
            solve.return_value = None
            self.run_main(['-d', 'easy', '--seed', '2024', '-q', '--stats'])

        self.assertEqual(solve.call_count, 1)

    def test_a_maze_with_no_way_through_is_still_measured(self):
        # nothing here asks for a solution, so an unsolvable maze is
        # reported rather than refused
        output, _ = self.run_main(['--load', self.write(UNSOLVABLE_SAVE),
                                   '-q', '--stats'])

        self.assertIn('solution none', self.measured(output)[-1])

    def test_a_run_reporting_no_route_does_not_search_a_second_time(self):
        # --solve searched and came back with nothing, which is an answer
        # rather than a gap: the measurement takes it as one instead of
        # crossing the same maze again on the way out of
        # EXIT_NO_WAY_THROUGH
        with mock.patch.object(py_maze.analysis, 'solve_maze') as solve:
            solve.return_value = None
            code, _, output = self.run_main_failing(
                ['--load', self.write(UNSOLVABLE_SAVE), '-q', '-S',
                 '--stats'])

        self.assertEqual(code, py_maze.EXIT_NO_WAY_THROUGH)
        self.assertEqual(solve.call_count, 0)
        self.assertIn('solution none', self.measured(output)[-1])

    def test_a_braided_run_says_how_many_dead_ends_were_opened(self):
        # the item's own example: the tally is what the braid did rather
        # than what it left behind
        plain = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        before = sum(1 for _ in py_maze.dead_ends(plain))
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--braid', '0.25', '--stats'])

        opened = re.search(r'opened (\d+)', self.measured(output)[0])
        self.assertIsNotNone(opened,
                             'a braided run tallies nothing it opened')
        left = re.search(r'dead ends (\d+)', self.measured(output)[0])
        self.assertEqual(int(opened.group(1)) + int(left.group(1)), before)

    def test_an_unbraided_run_tallies_no_braid(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--stats'])

        self.assertNotIn('opened', self.measured(output)[0])

    def test_a_loaded_maze_tallies_no_braid_either(self):
        # --braid does not apply to a loaded maze, so there is no before
        # to compare the file against
        drawn = py_maze.maze_lines(
            py_maze.MazeGenerator(6, 6, seed=2024).generate())
        saved = "%s\n%s\n" % (py_maze.SAVE_HEADER, '\n'.join(drawn))
        output, _ = self.run_main(['--load', self.write(saved), '-q',
                                   '--braid', '1.0', '--stats'])

        self.assertNotIn('opened', self.measured(output)[0])

    def test_the_whole_braid_opens_every_dead_end_it_tallies(self):
        # --braid with no share is all of them, so what is opened is
        # what the carver left and nothing is left behind
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--braid', '--stats'])
        made_of = self.measured(output)[0]
        plain = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        self.assertIn('dead ends 0', made_of)
        self.assertIn('opened %d' % sum(1 for _ in py_maze.dead_ends(plain)),
                      made_of)

    def test_it_reports_the_share_and_the_difficulty_of_the_maze(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--stats'])
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        measured = py_maze.maze_stats(grid)

        self.assertIn('solution share %d%%'
                      % round(measured['solution_share'] * 100),
                      self.measured(output)[-1])
        self.assertIn('difficulty %d' % measured['difficulty'],
                      self.measured(output)[-1])

    def test_neither_line_runs_past_a_narrow_terminal(self):
        # the braided run is the long one, carrying a tally the others do
        # not, and the lines are what a player reads under the maze
        for argv in (['-d', 'hard', '--seed', '2024', '-q', '--stats'],
                     ['-d', 'hard', '--seed', '2024', '-q', '--braid',
                      '--stats', '-S']):
            output, _ = self.run_main(argv)
            for line in self.measured(output):
                with self.subTest(line=line):
                    self.assertLessEqual(len(line), 80, line)

    def help_block(self):
        # what --help says about --stats, as one line rather than as
        # argparse wrapped it across the width of a terminal
        #
        # Returns:
        #     str: The option's help, with its line breaks closed up

        block = re.search(r'^  --stats\s+(.*?)(?=^  -|\Z)',
                          py_maze.build_parser().format_help(),
                          re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(block, '--help says nothing about --stats')
        return ' '.join(block.group(1).split())

    def options_row(self):
        # the --stats row of the options table the site publishes
        #
        # Returns:
        #     str: The row, as docs/options.md writes it

        for line in read_project_file(OPTIONS_PATH).splitlines():
            if line.startswith('| `--stats`'):
                return line

        self.fail('docs/options.md tables no --stats row')

    def test_the_help_line_names_the_keys_it_sets_out_to_explain(self):
        # a run prints "cells 169   open 73", and this is the line a
        # reader of those two words goes to. It drifted away from naming
        # them once already and read perfectly well doing it, because
        # "the cells --difficulty asks for" is still a "cells": the pair
        # has to be named together to have been named at all
        block = self.help_block()

        for key in self.PICTURE_KEYS:
            with self.subTest(key=key):
                self.assertIn(key, block,
                              '--help does not name %s under --stats' % key)

        self.assertRegex(block, r'\bcells\b[^.]{0,12}?\bopen\b',
                         'the --stats help line names the two keys apart '
                         'rather than as the pair it is introducing')

    def test_the_options_page_names_them_in_the_row_it_tables(self):
        # the other place that reader looks, and the one the help line
        # drifted away from. A third reader comparing the two by hand is
        # what caught the drift both times
        row = self.options_row()

        for key in self.PICTURE_KEYS:
            with self.subTest(key=key):
                self.assertIn('`%s`' % key, row,
                              'the docs/options.md row does not name %s'
                              % key)


class TestFormatOption(MainRunner, unittest.TestCase):
    # --format json is the maze as a program reads it, beside the picture
    # a person does

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.json')

    def document(self, argv):
        # Returns:
        #     dict: The JSON document a run printed
        output, _ = self.run_main(list(argv) + ['--format', 'json'])
        return json.loads(output)

    def test_it_defaults_to_the_picture_py_maze_has_always_printed(self):
        self.assertEqual(py_maze.build_parser().parse_args([]).format,
                         py_maze.DEFAULT_FORMAT)
        self.assertEqual(py_maze.DEFAULT_FORMAT, py_maze.TEXT_FORMAT)

    def test_either_flag_chooses_a_format(self):
        for flag in ['--format', '-f']:
            for name in py_maze.FORMATS:
                self.assertEqual(
                    py_maze.build_parser().parse_args([flag, name]).format,
                    name)

    def test_an_unknown_format_is_rejected(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit):
                py_maze.build_parser().parse_args(['-f', 'yaml'])

        self.assertIn('yaml', stderr.getvalue())

    def test_asking_for_text_prints_what_a_bare_run_prints(self):
        plain, _ = self.run_main(['-d', 'easy', '--seed', '2024'])
        asked, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                  '--format', 'text'])

        self.assertEqual(asked, plain)

    def test_the_document_carries_the_grid_the_picture_draws(self):
        document = self.document(['-d', 'easy', '--seed', '2024'])
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        self.assertEqual(document['grid'], grid)

    def test_the_document_carries_the_entrance_and_the_exit(self):
        document = self.document(['-d', 'easy', '--seed', '2024'])
        grid = document['grid']

        self.assertEqual(tuple(document['entrance']),
                         py_maze.find_entrance(grid))
        self.assertEqual(tuple(document['exit']), py_maze.find_exit(grid))

    def test_the_document_carries_the_seed_and_the_format_number(self):
        document = self.document(['--seed', '2024'])

        self.assertEqual(document['seed'], 2024)
        self.assertEqual(document[py_maze.JSON_FORMAT_KEY],
                         py_maze.SAVE_FORMAT)

    def test_the_document_carries_the_collectibles(self):
        document = self.document(['-d', 'easy', '--seed', '2024', '-c', '4'])

        self.assertEqual(len(document['collectibles']), 4)
        for x, y in document['collectibles']:
            self.assertFalse(document['grid'][y][x],
                             "a pickup should sit on a cell, not in a wall")

    def test_the_collectibles_are_written_in_reading_order(self):
        # a set has no order of its own, so the same maze would otherwise
        # write a different document from one run to the next
        cells = self.document(['--seed', '2024', '-c', '6'])['collectibles']

        self.assertEqual(cells, sorted(cells, key=lambda cell: cell[::-1]))

    def test_there_is_no_solution_until_one_is_asked_for(self):
        self.assertIsNone(self.document(['--seed', '2024'])['solution'])

    def test_asking_for_a_solution_records_it(self):
        document = self.document(['-d', 'easy', '--seed', '2024', '--solve'])
        path = py_maze.solve_maze(document['grid'])

        self.assertEqual([tuple(cell) for cell in document['solution']], path)

    def test_a_json_run_is_quiet(self):
        # a document with "Generating maze..." in front of it is not a
        # document any more
        output, _ = self.run_main(['--seed', '2024', '-f', 'json'])

        self.assertTrue(py_maze.is_quiet(
            py_maze.build_parser().parse_args(['-f', 'json'])))
        self.assertEqual(len(output.splitlines()), 1)

    def test_the_document_is_written_to_a_file_as_it_is_printed(self):
        printed, _ = self.run_main(['--seed', '2024', '-f', 'json',
                                    '-o', self.path])

        with open(self.path, encoding='utf-8') as handle:
            self.assertEqual(handle.read(), printed)

    def test_a_written_document_loads_back(self):
        self.run_main(['-d', 'easy', '--seed', '2024', '-c', '4',
                       '-f', 'json', '-o', self.path])
        loaded, _ = self.run_main(['--load', self.path, '-q'])
        saved, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-c', '4',
                                  '-q'])

        self.assertEqual(self.maze_of(loaded), self.maze_of(saved))

    def test_write_save_refuses_a_format_it_does_not_know(self):
        grid = py_maze.MazeGenerator(3, 3, seed=1).generate()

        with self.assertRaises(ValueError):
            py_maze.write_save(self.path, grid, form='yaml')

    def test_a_document_whose_format_is_a_word_says_so(self):
        # "1" is not 1, and a message reporting it as 1 tells the reader
        # that format 1 is not supported by the build that reads 1
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_json_save('{"py_maze": "1", "grid": [[true]]}')

        self.assertIn('save format "1" is not supported',
                      str(caught.exception))

    def test_a_document_whose_format_is_true_is_refused(self):
        # a boolean is a whole number in Python, so true would otherwise
        # read as the format this build carries
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_json_save('{"py_maze": true, "grid": [[true]]}')

        self.assertIn('save format true is not supported',
                      str(caught.exception))

    def test_the_format_this_build_reads_is_reported_as_the_document_wrote_it(
            self):
        # the number a document carries is shown the way the save-format
        # document tables it, so the fix above changes no message it names
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_json_save('{"py_maze": 2, "grid": [[true]]}')

        self.assertEqual(str(caught.exception),
                         'save format 2 is not supported, this build reads 1')

    def test_a_document_may_not_put_a_pickup_outside_the_maze(self):
        # the picture cannot express one, a '$' always being drawn inside
        # the maze. Off the grid it is drawn by nothing and reached by
        # nobody, and MazeGame tallies it all the same, so the summary
        # reads "Collected: 0 of 1" however well the maze is played
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_json_save(
                '{"py_maze": 1, "grid": [[true, false, true]], '
                '"collectibles": [[99, 99]]}', 'maze.json')

        self.assertEqual(str(caught.exception),
                         'maze.json: collectibles holds [99, 99], which is '
                         'outside the maze')

    def test_a_pickup_before_the_first_cell_is_outside_it_too(self):
        # a negative coordinate indexes a row from its end in Python, so
        # it is off the maze without being out of range of it
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_json_save('{"py_maze": 1, "grid": [[true, false]], '
                                    '"collectibles": [[-1, 0]]}')

        self.assertIn('[-1, 0], which is outside the maze',
                      str(caught.exception))

    def test_a_pickup_in_the_corner_of_the_maze_is_inside_it(self):
        # the edge of the grid is the edge of the maze, not a cell short
        _, collectibles, _ = py_maze.parse_json_save(
            '{"py_maze": 1, "grid": [[false, false], [false, false]], '
            '"collectibles": [[0, 0], [1, 1]]}')

        self.assertEqual(sorted(collectibles), [(0, 0), (1, 1)])

    def test_a_document_may_not_put_a_pickup_on_a_wall(self):
        # inside the maze is not enough: open_cells never yields a wall,
        # so the player cannot stand on one, and MazeGame counts it in
        # the tally all the same
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_json_save(
                '{"py_maze": 1, "grid": [[true, false, true]], '
                '"collectibles": [[0, 0]]}', 'maze.json')

        self.assertEqual(str(caught.exception),
                         'maze.json: collectibles holds [0, 0], which is '
                         'a wall')

    def test_a_pickup_on_a_wall_would_not_survive_the_round_trip(self):
        # save_lines draws the marker over the wall and parse_save reads
        # that marker back as an open cell, so a document the reader let
        # through would come back as a picture with a path where the
        # wall was. The document is refused instead
        document = ('{"py_maze": 1, "grid": [[true, false, true]], '
                    '"collectibles": [[0, 0]]}')
        drawn = py_maze.save_lines([[True, False, True]], [(0, 0)])
        grid, _, _ = py_maze.parse_save('\n'.join(drawn))

        self.assertEqual(grid, [[False, False, True]])
        with self.assertRaises(py_maze.SaveFileError):
            py_maze.parse_json_save(document)

    def test_every_pickup_a_document_hands_back_is_one_that_can_be_had(self):
        # the tally MazeGame keeps is the count of what the reader
        # handed it, so a cell it can never reach leaves the summary
        # unwinnable. The document here is written by hand rather than by
        # place_collectibles, which only ever picks an open cell: what is
        # checked is the reader, not the placer
        grid = [[True, False, True],
                [True, False, True],
                [True, False, True]]
        document = ('{"py_maze": 1, "grid": '
                    '[[true, false, true], [true, false, true], '
                    '[true, false, true]], "collectibles": %s}')

        _, collectibles, _ = py_maze.parse_json_save(document % '[[1, 1]]')
        self.assertEqual(py_maze.MazeGame(grid, collectibles)
                         .total_collectibles, 1)
        for cell in collectibles:
            self.assertIn(cell, set(py_maze.open_cells(grid)))

        # and every cell of that grid the reader turns down is one
        # open_cells does not yield either, so the two agree
        for cell in [[0, 0], [2, 2], [0, 1], [3, 1], [1, 3]]:
            with self.subTest(cell=tuple(cell)):
                self.assertNotIn(tuple(cell), set(py_maze.open_cells(grid)))
                with self.assertRaises(py_maze.SaveFileError):
                    py_maze.parse_json_save(document % json.dumps([cell]))

    def test_a_document_carries_no_measurements_until_they_are_asked_for(
            self):
        # every key but `grid` is optional, and an absent one says the run
        # never measured the maze. A key holding null would say the maze
        # measured nothing, which is a different claim and a false one
        self.assertNotIn('stats', self.document(['-d', 'easy', '--seed',
                                                 '2024']))

    def test_the_stats_option_puts_them_under_a_key_of_their_own(self):
        # the numbers a text run prints under the maze, in the document a
        # program reads, so nothing has to parse the printed lines
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        document = self.document(['-d', 'easy', '--seed', '2024', '--stats'])

        self.assertEqual(document['stats'], py_maze.maze_stats(grid))

    def test_the_key_carries_what_the_printed_lines_carry(self):
        # the two reports are the one measurement, so a number a reader
        # of the document acts on is the number a player was shown
        printed, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                    '--stats'])
        document = self.document(['-d', 'easy', '--seed', '2024', '--stats'])

        tallied = [line for line in printed.splitlines()
                   if line.startswith(('cells ', 'longest '))]
        self.assertEqual(tallied, py_maze.stats_lines(document['stats']))

    def test_a_saved_document_carries_them_too(self):
        # --save writes the same document the run would print, so a file
        # kept for later holds what the run measured
        self.run_main(['-d', 'easy', '--seed', '2024', '--stats', '-f',
                       'json', '--save', self.path])

        with open(self.path, encoding='utf-8') as handle:
            saved = json.load(handle)

        self.assertEqual(
            saved['stats'],
            py_maze.maze_stats(py_maze.MazeGenerator(6, 6, seed=2024)
                               .generate()))

    def test_a_saved_picture_records_no_measurements(self):
        # the picture a text save draws has no room for them, which is
        # the reason it has no room for a solution either
        self.run_main(['-d', 'easy', '--seed', '2024', '--stats', '--save',
                       self.path])

        with open(self.path, encoding='utf-8') as handle:
            self.assertNotIn('stats', handle.read())

    def test_the_library_writes_them_where_a_caller_asks_for_them(self):
        grid = py_maze.MazeGenerator(4, 4, seed=7).generate()
        measured = py_maze.maze_stats(grid)

        self.assertEqual(
            json.loads(py_maze.save_json(grid, stats=measured))['stats'],
            measured)
        self.assertNotIn('stats', json.loads(py_maze.save_json(grid)))

    def test_write_save_passes_them_to_the_document_form_alone(self):
        grid = py_maze.MazeGenerator(4, 4, seed=7).generate()
        measured = py_maze.maze_stats(grid)

        for form, carried in ((py_maze.JSON_FORMAT, True),
                              (py_maze.TEXT_FORMAT, False)):
            with self.subTest(form=form):
                py_maze.write_save(self.path, grid, form=form,
                                   stats=measured)
                with open(self.path, encoding='utf-8') as handle:
                    written = handle.read()

                self.assertEqual('stats' in written, carried)

    def test_a_document_that_carries_them_is_still_one_the_reader_takes(
            self):
        # the key is written for a reader rather than read back, as the
        # entrance, the exit and the solution already are
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        text = py_maze.save_json(grid, (), 2024, py_maze.solve_maze(grid),
                                 py_maze.maze_stats(grid))

        self.assertEqual(py_maze.parse_json_save(text), (grid, set(), 2024))

    def test_the_measurements_are_taken_once_for_both_reports(self):
        # the document and the printed lines come out of one call, so a
        # run reporting both pays for one measurement rather than two
        with mock.patch.object(py_maze.cli, 'maze_stats') as measure:
            measure.return_value = {'cells': 1, 'open': 1, 'dead_ends': 0,
                                    'junctions': 0, 'longest_corridor': 1,
                                    'solution': 0}
            self.run_main(['-d', 'easy', '--seed', '2024', '--stats', '-f',
                           'json'])

        self.assertEqual(measure.call_count, 1)

    def test_the_document_says_which_style_the_run_drew_the_maze_in(self):
        # the document stands in place of the picture, so what the
        # picture was made of is the one thing a reader of it cannot
        # work out from the grid. Both halves are read together: the
        # name the run was given, and the wall the picture of that same
        # run is actually drawn with
        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                argv = ['-d', 'easy', '--seed', '2024', '-q',
                        '--style', name]
                drawn, _ = self.run_main(argv)
                document = self.document(argv)

                self.assertEqual(document['style']['name'], name)
                self.assertEqual(document['style']['wall'], style.wall)
                self.assertIn(document['style']['wall'],
                              self.maze_of(drawn))

    def test_the_style_key_holds_one_character_to_a_field(self):
        # the keys are MazeStyle's own field names, read off the object
        # rather than written out again, so a style that grows a field
        # carries it here the same run
        document = self.document(['-d', 'easy', '--seed', '2024', '-q'])
        style = document['style']

        self.assertEqual(sorted(style),
                         sorted(('name',) + py_maze.MazeStyle._fields))
        for field in py_maze.MazeStyle._fields:
            with self.subTest(field=field):
                self.assertEqual(style[field],
                                 getattr(py_maze.ASCII_STYLE, field))

    def test_a_caller_naming_no_style_writes_the_default_one(self):
        # a maze is drawn in some style or other whether or not a
        # caller named one, so there is no question here for an absent
        # key to answer and the key is always written
        grid = py_maze.MazeGenerator(4, 4, seed=7).generate()
        style = json.loads(py_maze.save_json(grid))['style']

        self.assertEqual(style['name'], py_maze.DEFAULT_STYLE)
        self.assertEqual(style, py_maze.style_document(py_maze.ASCII_STYLE))

    def test_a_style_the_registry_does_not_hold_is_written_unnamed(self):
        # a caller may build a MazeStyle of its own, and it has no name
        # to give. The characters are what a reader draws from, so they
        # go in whether a name was found or not
        grid = py_maze.MazeGenerator(4, 4, seed=7).generate()
        own = py_maze.ASCII_STYLE._replace(wall='#', player='@')
        style = json.loads(py_maze.save_json(grid, style=own))['style']

        self.assertIsNone(style['name'])
        self.assertEqual(style['wall'], '#')
        self.assertEqual(style['player'], '@')

    def test_write_save_records_the_style_in_the_document_alone(self):
        # a picture is written with the characters the format fixes
        # whatever a run is drawing in, so the style it was drawn in is
        # a thing the document says and the picture has no room to
        grid = py_maze.MazeGenerator(4, 4, seed=7).generate()

        for form, carried in ((py_maze.JSON_FORMAT, True),
                              (py_maze.TEXT_FORMAT, False)):
            with self.subTest(form=form):
                py_maze.write_save(self.path, grid, form=form,
                                   style=py_maze.BLOCK_STYLE)
                with open(self.path, encoding='utf-8') as handle:
                    written = handle.read()

                self.assertEqual('style' in written, carried)
                if carried:
                    # the document escapes what it cannot write as
                    # ASCII, so the wall is read back rather than
                    # looked for in the text
                    self.assertEqual(
                        json.loads(written)['style']['wall'],
                        py_maze.BLOCK_STYLE.wall)

    def test_a_document_carrying_a_style_is_still_one_the_reader_takes(
            self):
        # the key is written for a reader rather than read back, as the
        # entrance, the exit and the solution already are
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        text = py_maze.save_json(grid, (), 2024, style=py_maze.BLOCK_STYLE)

        self.assertEqual(py_maze.parse_json_save(text), (grid, set(), 2024))

    def test_a_document_round_trips_through_the_library(self):
        generator = py_maze.MazeGenerator(6, 6, seed=2024)
        grid = generator.generate()
        collectibles = py_maze.place_collectibles(grid, 4, generator.random)
        text = py_maze.save_json(grid, collectibles, 2024,
                                 py_maze.solve_maze(grid))

        self.assertEqual(py_maze.parse_json_save(text),
                         (grid, collectibles, 2024))

    def test_a_loaded_document_is_the_grid_the_package_passes_around(self):
        grid = py_maze.MazeGenerator(4, 5, seed=7).generate()
        loaded, _, _ = py_maze.parse_save(py_maze.save_json(grid))

        self.assertEqual(loaded, grid)
        for row in loaded:
            for cell in row:
                self.assertIsInstance(cell, bool)


class TestStandardInputAndOutput(MainRunner, unittest.TestCase):
    # '-' is standard input to a reader and standard output to a writer,
    # so py_maze can sit in the middle of a shell pipeline

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def test_the_name_is_the_one_every_other_tool_uses(self):
        self.assertEqual(py_maze.STDIO_PATH, '-')

    def test_saving_to_it_puts_the_file_on_standard_output(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                   '--save', py_maze.STDIO_PATH])
        self.run_main(['-d', 'easy', '--seed', '2024', '-o', self.path])

        with open(self.path, encoding='utf-8') as handle:
            self.assertEqual(output, handle.read())

    def test_the_file_is_the_whole_of_what_it_prints(self):
        # the maze is not drawn over the top of the file just written to
        # the same stream, and nothing announces either of them
        output, _ = self.run_main(['--seed', '2024', '-o',
                                   py_maze.STDIO_PATH])

        self.assertTrue(output.startswith(py_maze.SAVE_HEADER))
        self.assertNotIn('start', output)
        self.assertNotIn('saved:', output)

    def test_loading_from_it_reads_the_maze_off_standard_input(self):
        grid = py_maze.MazeGenerator(4, 5, seed=7).generate()
        saved = '\n'.join(py_maze.save_lines(grid, seed=7)) + '\n'
        output, _ = self.run_main(['--load', py_maze.STDIO_PATH, '-q'],
                                  stdin=saved)

        self.assertEqual(self.maze_of(output),
                         '\n'.join(py_maze.maze_lines(grid)))

    def test_a_maze_written_to_the_stream_reads_back_off_it(self):
        written, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-c', '3',
                                    '-o', py_maze.STDIO_PATH])
        read, _ = self.run_main(['--load', py_maze.STDIO_PATH, '-q'],
                                stdin=written)
        plain, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-c', '3',
                                  '-q'])

        self.assertEqual(self.maze_of(read), self.maze_of(plain))

    def test_a_maze_read_from_the_stream_is_not_offered_to_play(self):
        # standard input is the maze, not the keypress a prompt reads
        grid = py_maze.MazeGenerator(3, 3, seed=1).generate()
        saved = '\n'.join(py_maze.save_lines(grid)) + '\n'

        with mock.patch.object(py_maze.modes, 'MazeGame') as game:
            output, _ = self.run_main(['--load', py_maze.STDIO_PATH],
                                      response='y', stdin=saved)

        self.assertNotIn('Would you like to play', output)
        self.assertEqual(game.call_count, 0)
        self.assertIn('Loading maze...', output)

    def test_a_refused_stream_is_named_rather_than_left_unnamed(self):
        code, message, _ = self.run_main_failing(
            ['--load', py_maze.STDIO_PATH], stdin="just some notes\n")

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
        self.assertIn('not a py_maze save file', message)
        self.assertIn('stdin', message)

    def test_the_library_writes_and_reads_a_stream_of_its_own(self):
        grid = py_maze.MazeGenerator(4, 4, seed=3).generate()
        written = io.StringIO()
        py_maze.write_save(py_maze.STDIO_PATH, grid, seed=3, stream=written)
        loaded, _, seed = py_maze.read_save(
            py_maze.STDIO_PATH, stream=io.StringIO(written.getvalue()))

        self.assertEqual(loaded, grid)
        self.assertEqual(seed, 3)


class TestExitCodes(MainRunner, unittest.TestCase):
    # a script reads the status code rather than the message, so the
    # three things that can go wrong have three codes

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def write(self, text):
        # Returns:
        #     str: The path a file of that text was written to
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(text)
        return self.path

    def test_every_code_is_its_own_number(self):
        codes = (py_maze.EXIT_OK, py_maze.EXIT_USAGE, py_maze.EXIT_SAVE_FILE,
                 py_maze.EXIT_FILE_ERROR, py_maze.EXIT_NO_WAY_THROUGH)

        self.assertEqual(len(set(codes)), len(codes))
        self.assertEqual(py_maze.EXIT_OK, 0)

    def test_a_refused_save_file_has_its_own_code(self):
        code, _, _ = self.run_main_failing(
            ['--load', self.write("# py_maze save 2\n*   *\n")])

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)

    def test_a_file_that_cannot_be_read_has_another(self):
        code, _, _ = self.run_main_failing(
            ['--load', os.path.join(self.directory.name, 'nowhere')])

        self.assertEqual(code, py_maze.EXIT_FILE_ERROR)

    def test_a_file_that_cannot_be_written_has_the_same_one(self):
        code, _, _ = self.run_main_failing(
            ['--save', os.path.join(self.directory.name, 'no', 'dir.txt')])

        self.assertEqual(code, py_maze.EXIT_FILE_ERROR)

    def test_a_maze_with_no_way_through_has_a_third(self):
        code, message, _ = self.run_main_failing(
            ['--load', self.write(UNSOLVABLE_SAVE), '--solve'])

        self.assertEqual(code, py_maze.EXIT_NO_WAY_THROUGH)
        self.assertIn('no way through', message)

    def test_the_maze_is_still_printed_before_that_code(self):
        # the run answers the question it was asked, and says on standard
        # error that there was nothing to solve
        _, _, output = self.run_main_failing(
            ['--load', self.write(UNSOLVABLE_SAVE), '--solve', '-q'])

        self.assertEqual(self.maze_of(output), "* *\n***\n* *")

    def test_an_animated_run_reports_it_too(self):
        code, _, _ = self.run_main_failing(
            ['--load', self.write(UNSOLVABLE_SAVE), '--animate'])

        self.assertEqual(code, py_maze.EXIT_NO_WAY_THROUGH)

    def test_a_run_that_asked_for_no_solution_reports_nothing(self):
        # the reader checks the file, not the maze: an unsolvable maze
        # loads and is printed, as it always has been
        output, _ = self.run_main(
            ['--load', self.write(UNSOLVABLE_SAVE), '-q'])

        self.assertEqual(self.maze_of(output), "* *\n***\n* *")

    def test_a_run_that_worked_hands_back_the_code_that_says_so(self):
        with mock.patch.object(sys, 'argv', ['py_maze', '-q']), \
                measuring(terminal_size(200, 80)), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(py_maze.main(), py_maze.EXIT_OK)

    def test_the_module_entry_point_exits_with_what_main_returns(self):
        result = run_python(
            "import runpy, sys\n"
            "sys.argv = ['py_maze', '-q', '-d', 'easy']\n"
            "runpy.run_module('py_maze', run_name='__main__')")

        self.assertEqual(result.returncode, py_maze.EXIT_OK, result.stderr)


class TestMazeWithNoEnds(MainRunner, unittest.TestCase):
    # find_entrance reads column 1 and find_exit the column before the
    # last, so a picture too narrow to hold the two faults in whichever
    # reader of them the run happens to reach first. The maze is refused
    # once, where it is settled on, instead

    # a maze one character wide: the entrance column is off it
    NARROW = "# py_maze save 1\n*\n*\n*\n"

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'tiny.txt')

    def write(self, text):
        # Returns:
        #     str: The path a file of that text was written to
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(text)
        return self.path

    def test_has_ends_measures_the_columns_the_two_are_cut_in(self):
        self.assertEqual(py_maze.MIN_GRID_WIDTH, 3)
        self.assertFalse(py_maze.has_ends([]))
        self.assertFalse(py_maze.has_ends([[True]]))
        self.assertFalse(py_maze.has_ends([[True, False]]))
        self.assertTrue(py_maze.has_ends([[True, False, True]]))

    def test_the_two_columns_are_what_the_width_is_measured_against(self):
        # what MIN_GRID_WIDTH is the narrowest of, read off the two
        # finders rather than off the reason given for the constant: the
        # exit column is len(row) - 2, so it climbs towards the entrance
        # column as the maze narrows and passes it at two
        for width, entrance, exit_column in ((2, 1, 0), (3, 1, 1),
                                             (4, 1, 2), (5, 1, 3)):
            with self.subTest(width=width):
                row = [False] * width

                self.assertEqual(py_maze.find_entrance([row])[0], entrance)
                self.assertEqual(py_maze.find_exit([row])[0], exit_column)
                self.assertEqual(py_maze.has_ends([row]),
                                 exit_column >= entrance)

        # one column short of that the entrance runs off the row, which
        # is the only width either finder faults on
        with self.assertRaises(IndexError):
            py_maze.find_entrance([[False]])

    def test_a_generated_maze_always_has_room_for_them(self):
        grid = py_maze.MazeGenerator(py_maze.MIN_DIMENSION,
                                     py_maze.MIN_DIMENSION).generate()

        self.assertTrue(py_maze.has_ends(grid))

    def test_the_reader_loads_it_as_the_format_says_it_does(self):
        # the refusal belongs where the maze is used, not where the file
        # is read: docs/save-format.md promises that any rectangle of the
        # allowed characters loads, and it still does
        grid, _, _ = py_maze.parse_save(self.NARROW)

        self.assertEqual(grid, [[True], [True], [True]])
        self.assertFalse(py_maze.has_ends(grid))

    def test_it_is_refused_rather_than_traced_back_from(self):
        code, message, _ = self.run_main_failing(
            ['--load', self.write(self.NARROW)])

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
        self.assertIn('too narrow for an entrance and an exit', message)
        self.assertIn(self.path, message)

    def test_every_run_that_reads_the_two_ends_is_refused_the_same_way(self):
        # the solver, the document and the game each read them, and one
        # check in front of all three is what covers them
        for argv in ([], ['--solve'], ['--animate'], ['--format', 'json'],
                     ['--format', 'json', '--save', py_maze.STDIO_PATH]):
            with self.subTest(run=argv):
                code, _, output = self.run_main_failing(
                    ['--load', self.write(self.NARROW)] + argv)

                self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
                self.assertNotIn('{', output)

    def test_a_document_too_narrow_for_them_is_refused_as_well(self):
        # a document says outright where the two ends are, and the reader
        # works them out again, so it reaches the same fault a picture did
        code, message, _ = self.run_main_failing(
            ['--load', self.write('{"py_maze": 1, "grid": [[true]]}\n')])

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
        self.assertIn('too narrow', message)

    def test_a_maze_read_from_the_stream_is_named_the_way_the_reader_names_it(
            self):
        code, message, _ = self.run_main_failing(
            ['--load', py_maze.STDIO_PATH], stdin=self.NARROW)

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
        self.assertIn(py_maze.STDIN_NAME, message)
        self.assertNotIn("%s:" % py_maze.STDIO_PATH, message)

    def test_the_narrowest_maze_that_has_both_ends_is_played_as_ever(self):
        # three characters is the width the entrance and the exit need,
        # and a maze of exactly that is not refused
        output, _ = self.run_main(
            ['--load', self.write(UNSOLVABLE_SAVE), '-q'])

        self.assertEqual(self.maze_of(output), "* *\n***\n* *")

    def test_a_wall_char_picture_of_the_same_width_is_refused_too(self):
        # the refusal measures the maze, not the characters it was drawn
        # with, so a headerless picture reaches it as well
        code, _, _ = self.run_main_failing(
            ['--load', self.write("#\n#\n"), '--wall-char', '#',
             '--open-char', '.'])

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)


class TestPlainPicture(MainRunner, unittest.TestCase):
    # a maze drawn by another tool carries no py_maze save header, and
    # --wall-char and --open-char are what say how it was drawn

    PLAIN = "#.#####\n#.....#\n#####.#\n"

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'plain.txt')
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(self.PLAIN)

    def test_the_options_default_to_the_characters_py_maze_draws_with(self):
        args = py_maze.build_parser().parse_args([])

        self.assertEqual(args.wall_char, py_maze.WALL_MARKER)
        self.assertEqual(args.open_char, py_maze.OPEN_MARKER)

    def test_a_character_option_takes_one_character(self):
        self.assertEqual(py_maze.maze_char('#'), '#')

        with self.assertRaises(argparse.ArgumentTypeError):
            py_maze.maze_char('##')

    def test_one_character_cannot_stand_for_both(self):
        code, message, _ = self.run_main_failing(
            ['--wall-char', '#', '--open-char', '#'])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        self.assertIn('--wall-char and --open-char', message)

    def test_picture_chars_maps_the_two_and_the_pickup(self):
        chars = py_maze.picture_chars('#', '.')

        self.assertEqual(chars['#'], True)
        self.assertEqual(chars['.'], False)
        self.assertEqual(chars[py_maze.COLLECTIBLE_MARKER], False)

    def test_picture_chars_refuses_one_character_for_both(self):
        with self.assertRaises(ValueError):
            py_maze.picture_chars('#', '#')

    def test_a_headerless_py_maze_picture_needs_no_options(self):
        grid = py_maze.MazeGenerator(4, 5, seed=7).generate()
        drawn = '\n'.join(py_maze.maze_lines(grid))
        loaded, _, _ = py_maze.parse_save(drawn)

        self.assertEqual(loaded, grid)

    def test_a_headerless_picture_keeps_its_seed_comment(self):
        _, _, seed = py_maze.parse_save("# seed: 2024\n* ***\n*   *\n*** *\n")

        self.assertEqual(seed, 2024)

    def test_a_picture_drawn_another_way_loads_once_it_is_named(self):
        output, _ = self.run_main(['--load', self.path, '-q',
                                   '--wall-char', '#', '--open-char', '.'])

        self.assertEqual(self.maze_of(output), "* *****\n*     *\n***** *")

    def test_a_row_starting_with_a_hash_is_a_row_and_not_a_comment(self):
        # '#' is the comment marker, so a picture drawn with it would
        # otherwise read as a file of comments with no maze in it
        grid, _, _ = py_maze.parse_save(self.PLAIN,
                                        chars=py_maze.picture_chars('#', '.'))

        self.assertEqual(len(grid), 3)

    def test_the_same_picture_is_refused_without_them(self):
        # with the default characters every line of it opens with the
        # comment marker, so the file reads as notes and no maze at all
        code, message, _ = self.run_main_failing(['--load', self.path])

        self.assertEqual(code, py_maze.EXIT_SAVE_FILE)
        self.assertIn('no maze in it', message)

    def test_a_plain_picture_can_be_solved(self):
        output, _ = self.run_main(['--load', self.path, '-q', '--solve',
                                   '--wall-char', '#', '--open-char', '.'])

        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(output))

    def test_a_plain_picture_goes_back_out_as_it_came_in(self):
        # the two characters name what a picture is written with as
        # well as what it is read with, so a maze loaded as this one
        # was is saved as this one was - and carries no save header,
        # the header being what says the format fixes a file's
        # characters. TestWritingThePictureBack covers that pair of
        # claims; this is the one run that reads and writes in a row
        output, _ = self.run_main(['--load', self.path, '--wall-char', '#',
                                   '--open-char', '.', '-o',
                                   py_maze.STDIO_PATH])

        self.assertEqual(output.splitlines(),
                         ["#.#####", "#.....#", "#####.#"])

    def test_the_header_fixes_the_characters_whatever_is_asked_for(self):
        # a file that says it is a py_maze save file is read as one
        saved = "%s\n* ***\n*   *\n*** *\n" % py_maze.SAVE_HEADER
        grid, _, _ = py_maze.parse_save(saved,
                                        chars=py_maze.picture_chars('#', '.'))

        self.assertEqual(grid, grid_from_strings(["* ***", "*   *", "*** *"]))

    def test_a_stray_character_further_down_is_named(self):
        # the first row read as a maze, so this is a maze with something
        # wrong in it rather than a file that was never a maze
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("* ***\n*.  *\n")

        self.assertIn("'.'", str(caught.exception))
        self.assertIn('line 2', str(caught.exception))


class TestWritingThePictureBack(MainRunner, unittest.TestCase):
    # --wall-char and --open-char name the characters a picture is
    # written with as well as the ones it is read with, so a maze can
    # go out in the characters it will come back in. The header is what
    # the pair costs: it says the format decides a file's characters,
    # so it can only ever stand over the format's own pair, and a
    # picture drawn with any other is a picture rather than a save file

    PLAIN = "#.#####\n#.....#\n#####.#\n"

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'plain.txt')
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(self.PLAIN)

    def written(self, path):
        # Returns:
        #     list: The lines of the file at that path
        with open(path, encoding='utf-8') as handle:
            return handle.read().splitlines()

    def maze(self, width=4, height=4, seed=7):
        # Returns:
        #     list: A grid to draw, the same one every time it is asked
        #     for, so a picture of it can be compared with a picture of
        #     it
        return py_maze.MazeGenerator(width, height, seed=seed).generate()

    def test_the_format_s_own_pair_still_writes_a_save_file(self):
        # the pair a run naming neither option draws with, which is the
        # whole of what py_maze wrote before either option reached the
        # writer
        lines = py_maze.save_lines(self.maze(), seed=7)

        self.assertEqual(lines[0], py_maze.SAVE_HEADER)
        self.assertEqual(lines[1], '# seed: 7')

    def test_another_pair_draws_the_picture_with_it(self):
        lines = py_maze.save_lines(self.maze(), wall='#', open_cell='.')

        self.assertEqual(set(''.join(lines)), {'#', '.'})

    def test_another_pair_carries_no_save_header(self):
        # the header says the format fixes the characters, so a header
        # over a picture drawn with something else names a file the
        # reader would turn down
        lines = py_maze.save_lines(self.maze(), seed=7, wall='#',
                                   open_cell='.')

        self.assertNotIn(py_maze.SAVE_HEADER, lines)

    def test_the_picture_reads_back_as_the_maze_that_was_drawn(self):
        grid = self.maze()
        lines = py_maze.save_lines(grid, wall='#', open_cell='.')

        read, _, _ = py_maze.parse_save('\n'.join(lines),
                                        chars=py_maze.picture_chars('#', '.'))

        self.assertEqual(read, grid)

    def test_the_seed_is_recorded_where_the_picture_leaves_room(self):
        # a comment is a line the maze could not have drawn, and a maze
        # drawn with '+' and '.' could not have drawn one
        lines = py_maze.save_lines(self.maze(), seed=11, wall='+',
                                   open_cell='.')

        self.assertEqual(lines[0], '# seed: 11')
        self.assertEqual(
            py_maze.parse_save('\n'.join(lines),
                               chars=py_maze.picture_chars('+', '.')).seed, 11)

    def test_the_seed_is_left_out_where_the_maze_draws_with_the_marker(self):
        # '#' is the comment marker, so a picture drawn with it has no
        # comment lines in it: the reader would read the seed line as a
        # row of the maze, and the file would be refused over a line
        # that was only ever a note
        lines = py_maze.save_lines(self.maze(), seed=11, wall='#',
                                   open_cell='.')

        self.assertNotIn('# seed: 11', lines)
        self.assertIsNone(
            py_maze.parse_save('\n'.join(lines),
                               chars=py_maze.picture_chars('#', '.')).seed)

    def test_a_pickup_is_drawn_with_the_character_the_reader_looks_for(self):
        # the two options name the lattice; everything else a picture
        # carries is the format's own, the pickup included
        lines = py_maze.save_lines(self.maze(), collectibles=[(1, 1)],
                                   wall='#', open_cell='.')

        self.assertIn(py_maze.COLLECTIBLE_MARKER, ''.join(lines))

    def test_a_run_writes_the_picture_in_the_characters_it_named(self):
        output, _ = self.run_main(['--load', self.path, '--wall-char', '#',
                                   '--open-char', '.', '-o',
                                   py_maze.STDIO_PATH])

        self.assertEqual(output.splitlines(),
                         ['#.#####', '#.....#', '#####.#'])

    def test_a_written_picture_loads_back_with_the_same_two_options(self):
        # the round trip the pair exists for: out in one run and back
        # in the next, with neither run naming a header it could not
        # have written
        written = os.path.join(self.directory.name, 'out.txt')
        self.run_main(['--load', self.path, '-q', '--wall-char', '#',
                       '--open-char', '.', '-o', written])

        output, _ = self.run_main(['--load', written, '-q', '--wall-char',
                                   '#', '--open-char', '.'])

        self.assertEqual(self.maze_of(output), "* *****\n*     *\n***** *")

    def test_a_run_naming_neither_option_writes_a_save_file(self):
        written = os.path.join(self.directory.name, 'save.txt')
        self.run_main(['--load', self.path, '-q', '--wall-char', '#',
                       '--open-char', '.', '-o', written])
        plain = self.written(written)

        self.run_main(['--width', '4', '--height', '4', '--seed', '7', '-q',
                       '-o', written])

        self.assertNotIn(py_maze.SAVE_HEADER, plain)
        self.assertEqual(self.written(written)[0], py_maze.SAVE_HEADER)

    def test_a_document_is_the_same_document_whatever_the_pair(self):
        # the two options are about a picture: a document carries the
        # grid as JSON, which has no characters to change
        written = os.path.join(self.directory.name, 'maze.json')
        self.run_main(['--width', '4', '--height', '4', '--seed', '7', '-q',
                       '-f', 'json', '-o', written])
        plain = self.written(written)

        self.run_main(['--width', '4', '--height', '4', '--seed', '7', '-q',
                       '-f', 'json', '--wall-char', '#', '--open-char', '.',
                       '-o', written])

        self.assertEqual(self.written(written), plain)


class TestAPairTheReaderWouldTurnDown(MainRunner, unittest.TestCase):
    # the other half of writing in a named pair: some pairs draw a
    # picture the reader cannot make this maze out of again, and the
    # answer is to refuse the pair rather than to write a file --load
    # turns down

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def maze(self, width=4, height=4, seed=7):
        # Returns:
        #     list: A grid to draw
        return py_maze.MazeGenerator(width, height, seed=seed).generate()

    def test_a_wall_drawn_with_the_pickup_marker_is_refused(self):
        # the pickup is drawn with the format's own marker, so a wall
        # drawn with it reads back as a wall where a pickup was
        with self.assertRaises(ValueError) as caught:
            py_maze.save_lines(self.maze(), collectibles=[(1, 1)],
                               wall=py_maze.COLLECTIBLE_MARKER,
                               open_cell='.')

        self.assertIn('different maze', str(caught.exception))
        self.assertIn(py_maze.COLLECTIBLE_MARKER, str(caught.exception))

    def test_a_cell_drawn_with_the_pickup_marker_is_refused(self):
        # read back, every open cell of it is a pickup
        with self.assertRaises(ValueError) as caught:
            py_maze.save_lines(self.maze(), collectibles=[(1, 1)], wall='#',
                               open_cell=py_maze.COLLECTIBLE_MARKER)

        self.assertIn('collectible', str(caught.exception))

    def test_a_row_the_reader_would_read_as_blank_is_refused(self):
        # a row drawn entirely in a whitespace wall is a blank line,
        # which the reader skips, so the maze comes back a row short.
        # The refusal is blank_drawn_row's rather than the reading's -
        # the row that draws as whitespace is the one thing both pairs
        # lose, so it is answered before a named pair is read back
        walled = grid_from_strings(['*****', '*   *', '*****'])

        with self.assertRaises(ValueError) as caught:
            py_maze.save_lines(walled, wall=' ', open_cell='.')

        self.assertIn('row 1', str(caught.exception))
        self.assertIn('a row short', str(caught.exception))

    def test_the_same_pair_is_written_for_a_maze_it_reads_back(self):
        # the refusal is about this maze and this pair together, not
        # about the pair: a maze with no row the reader would lose
        # round trips through the very pair the maze above is refused
        # for, and refusing it would be refusing a file that works
        opened = grid_from_strings([' ****', '*   *', '**** '])
        lines = py_maze.save_lines(opened, wall=' ', open_cell='.')

        read, _, _ = py_maze.parse_save('\n'.join(lines),
                                        chars=py_maze.picture_chars(' ', '.'))

        self.assertEqual(read, opened)

    def test_one_character_cannot_stand_for_both_in_the_writer_either(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.save_lines(self.maze(), wall='#', open_cell='#')

        self.assertIn("both '#'", str(caught.exception))

    def test_a_run_is_refused_before_the_file_is_written(self):
        # the whole of what the refusal buys: nothing on disk for
        # --load to turn down later
        path = os.path.join(self.directory.name, 'refused.txt')
        code, message, _ = self.run_main_failing(
            ['--width', '4', '--height', '4', '--seed', '7',
             '--collectibles', '3', '--wall-char',
             py_maze.COLLECTIBLE_MARKER, '--open-char', '.', '-o', path])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        self.assertIn('--wall-char and --open-char', message)
        self.assertFalse(os.path.exists(path))

    def test_write_save_refuses_before_it_opens_the_file(self):
        path = os.path.join(self.directory.name, 'refused.txt')

        with self.assertRaises(ValueError):
            py_maze.write_save(path, self.maze(), collectibles=[(1, 1)],
                               wall=py_maze.COLLECTIBLE_MARKER,
                               open_cell='.')

        self.assertFalse(os.path.exists(path))

    def test_the_format_s_own_pair_is_never_read_back(self):
        # a save file is read with the characters the format fixes, so
        # the pair that writes one is readable by construction and the
        # reading is never asked for. It was named for the refusal
        # until the one shape that pair does lose turned up - a row
        # drawing as nothing but whitespace, refused off the drawn
        # lines and without a reading, by the test above
        with mock.patch.object(py_maze.saves, 'parse_save') as reader:
            py_maze.save_lines(self.maze(), collectibles=[(1, 1)], seed=7)

        self.assertEqual(reader.call_count, 0)

    # the format's own pair is refused for one thing and one thing
    # only, and it is the thing no reading would have to be paid for:
    # a row that draws as nothing but whitespace. The header is the
    # claim that the format decides the file's characters, and a file
    # written under it that comes back a row short makes that claim
    # false on the one path the reading is not asked about

    FLAT = ['*****', '     ', '*****']

    def test_a_row_of_all_open_cells_has_no_picture_form(self):
        # the row draws as five spaces, which the reader skips as a
        # blank line, so the picture would come back two rows
        with self.assertRaises(ValueError) as caught:
            py_maze.save_lines(grid_from_strings(self.FLAT))

        self.assertIn('row 2', str(caught.exception))
        self.assertIn('a row short', str(caught.exception))

    def test_the_format_s_own_pair_is_refused_without_a_reading(self):
        # what "readable by construction" costs, which is nothing: the
        # one shape that breaks is read off the drawn lines rather than
        # out of parse_save, so a save still pays for no reading
        with mock.patch.object(py_maze.saves, 'parse_save') as reader:
            with self.assertRaises(ValueError):
                py_maze.save_lines(grid_from_strings(self.FLAT))

        self.assertEqual(reader.call_count, 0)

    def test_the_header_never_stands_over_a_file_a_row_short(self):
        # the defect itself, end to end: a document carrying such a
        # maze used to be written out as a picture under the header
        # and read back two rows, both runs exiting 0
        document = os.path.join(self.directory.name, 'flat.json')
        with open(document, 'w', encoding='utf-8') as handle:
            handle.write(py_maze.save_json(grid_from_strings(self.FLAT)))

        picture = os.path.join(self.directory.name, 'flat.txt')
        code, message, _ = self.run_main_failing(
            ['--load', document, '-q', '-o', picture])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        self.assertIn('a row short', message)
        self.assertFalse(os.path.exists(picture))

    def test_the_refusal_names_no_option_the_run_never_passed(self):
        # a run drawing in the format's own pair named neither
        # character option, so the message that sends a reader to
        # --wall-char and --open-char would send them nowhere
        document = os.path.join(self.directory.name, 'flat.json')
        with open(document, 'w', encoding='utf-8') as handle:
            handle.write(py_maze.save_json(grid_from_strings(self.FLAT)))

        _, message, _ = self.run_main_failing(
            ['--load', document, '-q', '-o',
             os.path.join(self.directory.name, 'flat.txt')])
        said = message.strip().splitlines()[-1]

        self.assertIn('--save:', said)
        self.assertNotIn('--wall-char', said)

    def test_the_document_form_still_carries_such_a_maze(self):
        # the refusal is the picture's, not the format's: the row the
        # picture cannot carry is a grid entry like any other, which is
        # what the message sends a reader to
        flat = grid_from_strings(self.FLAT)
        document = os.path.join(self.directory.name, 'flat.json')

        py_maze.write_save(document, flat, form=py_maze.JSON_FORMAT)

        self.assertEqual(py_maze.read_save(document).grid, flat)

    # the refusal above is the one ValueError the run reports as an
    # option error, and write_save raises others: a format no form
    # answers to, and whatever json.dumps raises over a document. The
    # three below are what keeps the message from naming two options a
    # reader would then go and look up for nothing

    def test_a_document_s_value_error_is_not_reported_as_an_option_error(self):
        # a document is drawn with neither of the two options, so a
        # ValueError from a JSON save goes up as it is - the way a
        # TypeError out of the same call already does
        path = os.path.join(self.directory.name, 'document.json')
        with mock.patch.object(py_maze.cli, 'write_save',
                               side_effect=ValueError('circular reference')):
            with self.assertRaises(ValueError) as caught:
                self.run_main(['-w', '2', '-H', '2', '--seed', '7', '-q',
                               '--format', 'json', '-o', path])

        self.assertIn('circular reference', str(caught.exception))

    def test_a_picture_s_value_error_is_still_the_option_error(self):
        # the other side of the same handler: the text form is the one
        # the two options draw, so its refusal is still reported as the
        # option error it is rather than being let through
        path = os.path.join(self.directory.name, 'picture.txt')
        with mock.patch.object(py_maze.cli, 'write_save',
                               side_effect=ValueError('a different maze')):
            code, message, _ = self.run_main_failing(
                ['-w', '2', '-H', '2', '--seed', '7', '-q',
                 '--wall-char', '#', '--open-char', '.', '-o', path])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        self.assertIn('--wall-char and --open-char', message)
        self.assertIn('a different maze', message)

    def test_a_format_no_form_answers_to_is_named_as_the_format(self):
        # argparse's choices make this unreachable from the command
        # line, and the run says so where the handler can see it: the
        # unknown-format ValueError write_save raises would otherwise
        # be reported under two options that had nothing to do with it
        path = os.path.join(self.directory.name, 'maze.txt')
        with mock.patch.object(py_maze.cli, 'FORMATS',
                               (py_maze.JSON_FORMAT,)):
            code, message, _ = self.run_main_failing(
                ['-w', '2', '-H', '2', '--seed', '7', '-q', '-o', path])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        # the usage argparse prints above its message names every
        # option there is, so the message itself is what is read
        said = message.strip().splitlines()[-1]

        self.assertIn('--format: no such format: text', said)
        self.assertNotIn('--wall-char', said)
        self.assertFalse(os.path.exists(path))


class TestMainInterrupt(unittest.TestCase):
    def test_an_interrupt_at_the_prompt_says_goodbye(self):
        stdout = io.StringIO()
        with mock.patch.object(sys, 'argv', ['py_maze']), \
                measuring(terminal_size(200, 80)), \
                mock.patch.object(py_maze.cli, 'read_response',
                                  side_effect=KeyboardInterrupt), \
                contextlib.redirect_stdout(stdout):
            py_maze.main()

        self.assertIn(py_maze.GOODBYE_MESSAGE, stdout.getvalue())


def public_members(namespace):
    # the functions and classes of a namespace a caller can reach
    #
    # Args:
    #     namespace: A module carrying an __all__
    #
    # Yields:
    #     tuple: (name, member) for each public function and class. The
    #     constants in __all__ are skipped, having nothing to document

    for name in namespace.__all__:
        member = getattr(namespace, name)
        if inspect.isfunction(member) or inspect.isclass(member):
            yield name, member


def run_python(code):
    # run a snippet in a fresh interpreter against this checkout
    #
    # Args:
    #     code: Source for the interpreter to run with -c
    #
    # Returns:
    #     subprocess.CompletedProcess: The finished run, with its output
    #     decoded as text

    return subprocess.run(
        [sys.executable, '-c', code], cwd=PROJECT_ROOT,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True)


class TestPackageSurface(unittest.TestCase):
    def modules(self):
        # Yields:
        #     tuple: (name, module) for every module of the package
        for name in PACKAGE_MODULES:
            yield name, importlib.import_module('py_maze.%s' % name)

    def test_every_module_declares_what_it_exports(self):
        # __all__ is what help() and "from py_maze.x import *" read
        for name, module in self.modules():
            if name == 'version':
                # the version module holds one string and no surface
                continue

            self.assertTrue(getattr(module, '__all__', None),
                            "py_maze.%s declares no __all__" % name)

    def test_every_module_has_a_docstring(self):
        for name, module in self.modules():
            self.assertTrue((module.__doc__ or '').strip(),
                            "py_maze.%s has no docstring" % name)

    def test_the_package_has_a_docstring(self):
        self.assertTrue((py_maze.__doc__ or '').strip())

    def test_the_package_re_exports_every_module_surface(self):
        # import py_maze has to keep reaching everything the split moved
        for name, module in self.modules():
            missing = set(getattr(module, '__all__', ())) - set(py_maze.__all__)

            self.assertEqual(missing, set(),
                             "py_maze does not re-export %s from py_maze.%s"
                             % (sorted(missing), name))

    def test_the_unsearched_sentinel_is_one_object_on_every_path(self):
        # 3.0.0 moved UNSEARCHED into py_maze.solving and promised the
        # import path it first shipped under still reaches the same
        # object. The comparison above passes on names, so an analysis
        # module that built its own _Unsearched() again would satisfy it
        # while the two sentinels compared unequal under "is": the module
        # that did not make the one it was handed would read it as a real
        # route and raise TypeError out of solution_runs
        #
        # the local import is the only one in this file, and it is a form
        # rather than a third path: "from py_maze.analysis import
        # UNSEARCHED" is the line code written against 2.9.0 carries, and
        # the form 3.0.1 undertook to keep working, so it is asserted as
        # it was written. The name it binds is the attribute the third
        # assert reads, and the two cannot disagree
        from py_maze.analysis import UNSEARCHED

        self.assertIs(UNSEARCHED, py_maze.UNSEARCHED)
        self.assertIs(py_maze.solving.UNSEARCHED, py_maze.UNSEARCHED)
        self.assertIs(py_maze.analysis.UNSEARCHED, py_maze.UNSEARCHED)

    def test_every_exported_name_is_reachable(self):
        for name in py_maze.__all__:
            self.assertTrue(hasattr(py_maze, name),
                            "py_maze.__all__ names %s, which is not there"
                            % name)

    def test_the_export_list_has_no_duplicates(self):
        self.assertEqual(sorted(py_maze.__all__),
                         sorted(set(py_maze.__all__)))

    def test_every_public_function_and_class_has_a_docstring(self):
        # help(py_maze.solve_maze) is the point of the exercise
        for name, member in public_members(py_maze):
            self.assertTrue((member.__doc__ or '').strip(),
                            "py_maze.%s has no docstring" % name)

    def test_every_public_method_has_a_docstring(self):
        for name, member in public_members(py_maze):
            if not inspect.isclass(member):
                continue

            for method_name, method in vars(member).items():
                if not inspect.isfunction(method):
                    continue
                if method_name.startswith('_') and method_name != '__init__':
                    continue

                self.assertTrue(
                    (method.__doc__ or '').strip(),
                    "py_maze.%s.%s has no docstring" % (name, method_name))

    def test_the_flat_module_is_gone(self):
        # the package replaces it, and leaving both behind would make
        # which one runs depend on the import machinery
        self.assertFalse(os.path.exists(os.path.join(PROJECT_ROOT,
                                                     'py_maze.py')))


class TestTerminalImports(unittest.TestCase):
    # the generator and the solver are worth importing on their own, and
    # a program that only wants a maze should not be handed a terminal

    def terminal_modules_after(self, imports):
        # load package modules with the re-exporting __init__ left out
        #
        # A stub package with nothing but a __path__ is enough for the
        # import machinery to find the modules under it, which is what
        # measures their own dependencies rather than the package's.
        #
        # Args:
        #     imports: Modules to import, without the package prefix
        #
        # Returns:
        #     set: Which of TERMINAL_MODULES the imports pulled in

        result = run_python(
            "import sys, types\n"
            "stub = types.ModuleType('py_maze')\n"
            "stub.__path__ = ['py_maze']\n"
            "sys.modules['py_maze'] = stub\n"
            "import %s\n"
            "print(' '.join(sorted(m for m in %r if m in sys.modules)))"
            % (', '.join('py_maze.%s' % name for name in imports),
               TERMINAL_MODULES))

        self.assertEqual(result.returncode, 0, result.stderr)
        return set(result.stdout.split())

    def test_the_generator_and_the_solver_leave_the_terminal_alone(self):
        self.assertEqual(
            self.terminal_modules_after(TERMINAL_FREE_MODULES), set())

    def test_the_key_reader_is_where_the_terminal_is_imported(self):
        loaded = self.terminal_modules_after(['keys'])

        if sys.platform == 'win32':
            self.assertEqual(loaded, {'msvcrt'})
        else:
            self.assertEqual(loaded, {'termios', 'tty'})

    def test_no_other_module_imports_the_terminal_itself(self):
        # game and cli reach the keyboard through py_maze.keys, so the
        # imports stay in one file however the package grows
        for name in TERMINAL_FREE_MODULES + ('game', 'modes', 'cli'):
            module = importlib.import_module('py_maze.%s' % name)
            source = inspect.getsource(module)

            for terminal in TERMINAL_MODULES:
                self.assertNotIn(
                    'import %s' % terminal, source,
                    "py_maze.%s imports %s itself" % (name, terminal))


class TestModuleEntryPoint(unittest.TestCase):
    # python -m py_maze is how a source checkout is run now that the
    # flat py_maze.py is gone

    def test_the_package_runs_as_a_module(self):
        result = run_python(
            "import runpy, sys\n"
            "sys.argv = ['py_maze', '--version']\n"
            "runpy.run_module('py_maze', run_name='__main__')")

        self.assertIn(py_maze.__version__, result.stdout)

    def test_the_main_module_calls_the_command_line(self):
        entry = importlib.import_module('py_maze.__main__')

        self.assertIs(entry.main, py_maze.cli.main)

    def test_the_windows_launcher_runs_the_module(self):
        with open(os.path.join(PROJECT_ROOT, 'py_maze.bat'),
                  encoding='utf-8') as launcher:
            script = launcher.read()

        self.assertIn('-m py_maze', script)
        self.assertNotIn('py_maze.py', script)

    def test_the_posix_launcher_runs_the_module(self):
        with open(os.path.join(PROJECT_ROOT, 'py_maze.sh'),
                  encoding='utf-8') as launcher:
            script = launcher.read()

        self.assertIn('-m py_maze', script)
        self.assertNotIn('py_maze.py', script)

    def test_the_console_script_points_at_the_command_line(self):
        with open(os.path.join(PROJECT_ROOT, 'pyproject.toml'),
                  encoding='utf-8') as manifest:
            content = manifest.read()

        self.assertIn('py_maze = "py_maze.cli:main"', content)
        # the algorithms are a subpackage, which setuptools installs only
        # when it is listed beside the package itself
        self.assertIn('packages = ["py_maze", "py_maze.algorithms"]', content)


class TestGridInterchange(unittest.TestCase):
    # the grid - a list of rows of booleans, True for a wall - is the one
    # type every module passes around. These pin it, so the package can
    # be reorganized later without the format moving with it

    MAZE = [
        "* ***",
        "*   *",
        "*** *",
        "*   *",
        "*** *",
    ]

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'maze.txt')

    def assert_is_a_grid(self, grid, where):
        # every row is a list of booleans, and they are all the same length
        self.assertIsInstance(grid, list, "%s is not a list of rows" % where)
        self.assertTrue(grid, "%s is empty" % where)

        for y, row in enumerate(grid):
            self.assertIsInstance(row, list,
                                  "%s row %d is not a list" % (where, y))
            self.assertEqual(len(row), len(grid[0]),
                             "%s row %d is a different length" % (where, y))
            for x, cell in enumerate(row):
                self.assertIsInstance(
                    cell, bool,
                    "%s cell (%d, %d) is %r, not a boolean" % (where, x, y,
                                                               cell))

    def test_the_generator_hands_back_a_grid(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()

        self.assert_is_a_grid(grid, "a generated maze")

    def test_a_loaded_maze_is_the_same_type(self):
        grid, _, _ = py_maze.parse_save(
            "%s\n%s\n" % (py_maze.SAVE_HEADER, '\n'.join(self.MAZE)))

        self.assert_is_a_grid(grid, "a loaded maze")

    def test_true_is_a_wall_and_false_is_a_path(self):
        grid = py_maze.MazeGenerator(5, 5, seed=2024).generate()
        entrance_x, entrance_y = py_maze.find_entrance(grid)

        self.assertTrue(grid[1][0], "the left border should be a wall")
        self.assertFalse(grid[entrance_y][entrance_x],
                         "the entrance should be a path")

    def test_a_maze_of_w_by_h_cells_is_a_grid_of_w2_plus_1_by_h2_plus_1(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()

        self.assertEqual(len(grid), 7 * 2 + 1)
        self.assertEqual(len(grid[0]), 6 * 2 + 1)

    def test_a_grid_survives_the_picture_it_is_drawn_as(self):
        # maze_lines writes the picture and parse_save reads it back, so
        # the two have to agree on every character
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        text = "%s\n%s\n" % (py_maze.SAVE_HEADER,
                             '\n'.join(py_maze.maze_lines(grid)))
        loaded, _, _ = py_maze.parse_save(text)

        self.assertEqual(loaded, grid)
        self.assert_is_a_grid(loaded, "a maze read back from its picture")

    def test_a_grid_survives_a_file(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        collectibles = py_maze.place_collectibles(grid, 5, random.Random(1))
        py_maze.write_save(self.path, grid, collectibles, 2024)
        loaded, loaded_collectibles, seed = py_maze.read_save(self.path)

        self.assertEqual(loaded, grid)
        self.assertEqual(loaded_collectibles, collectibles)
        self.assertEqual(seed, 2024)

    def test_a_grid_survives_a_second_round_trip_unchanged(self):
        # saving what was loaded has to produce the file it was loaded
        # from, or a maze passed between tools would drift
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        collectibles = py_maze.place_collectibles(grid, 5, random.Random(1))

        first = py_maze.save_lines(grid, collectibles, 2024)
        loaded, loaded_collectibles, seed = py_maze.parse_save(
            '\n'.join(first))
        second = py_maze.save_lines(loaded, loaded_collectibles, seed)

        self.assertEqual(second, first)

    def test_a_loaded_grid_solves_to_the_same_path(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        py_maze.write_save(self.path, grid)
        loaded, _, _ = py_maze.read_save(self.path)

        self.assertEqual(py_maze.solve_maze(loaded), py_maze.solve_maze(grid))

    def test_a_loaded_grid_draws_the_same_picture(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        py_maze.write_save(self.path, grid)
        loaded, _, _ = py_maze.read_save(self.path)

        self.assertEqual(py_maze.maze_lines(loaded), py_maze.maze_lines(grid))

    def test_the_entrance_and_the_exit_are_where_they_were(self):
        grid = py_maze.MazeGenerator(6, 7, seed=2024).generate()
        py_maze.write_save(self.path, grid)
        loaded, _, _ = py_maze.read_save(self.path)

        self.assertEqual(py_maze.find_entrance(loaded),
                         py_maze.find_entrance(grid))
        self.assertEqual(py_maze.find_exit(loaded), py_maze.find_exit(grid))

    def test_the_game_leaves_the_grid_it_was_handed_alone(self):
        # MazeGame copies, so a caller can play a maze and still save the
        # one it started from
        grid = py_maze.MazeGenerator(4, 4, seed=2024).generate()
        before = [row[:] for row in grid]
        game = py_maze.MazeGame(grid)
        game.move_player(0, 1)

        self.assertEqual(grid, before)
        self.assert_is_a_grid(game.maze, "the grid the game plays on")

    def test_a_hand_written_grid_is_accepted_everywhere(self):
        # nothing in the package requires a maze to have come from the
        # generator, which is what makes the grid an interchange type
        grid = grid_from_strings(self.MAZE)

        self.assert_is_a_grid(grid, "a hand-written maze")
        self.assertEqual(py_maze.solve_maze(grid)[0],
                         py_maze.find_entrance(grid))
        self.assertEqual(py_maze.save_lines(grid)[1:], self.MAZE)


class TestSupportedPythonVersions(unittest.TestCase):
    # the manifest is the one place the supported versions are declared,
    # and the CI matrix and the README both have to agree with it

    # Python 3.6 reached end of life in December 2021, and the floor sat
    # there until the versions were reviewed
    END_OF_LIFE_FLOOR = (3, 6)

    def test_requires_python_is_off_the_end_of_life_release(self):
        self.assertGreater(manifest_python_floor(), self.END_OF_LIFE_FLOOR)

    def test_the_classifiers_cover_the_newer_releases(self):
        versions = manifest_python_versions()

        self.assertIn((3, 12), versions)
        self.assertIn((3, 13), versions)

    def test_no_classifier_claims_a_version_below_the_floor(self):
        # a classifier under requires-python promises an install that pip
        # would refuse
        floor = manifest_python_floor()
        for version in manifest_python_versions():
            self.assertGreaterEqual(
                version, floor,
                "Python %d.%d is classified but below requires-python"
                % version)

    def test_the_classifiers_start_at_the_floor(self):
        self.assertEqual(min(manifest_python_versions()),
                         manifest_python_floor())

    def test_the_classifiers_run_without_a_gap(self):
        # a missing version between two listed ones would be supported
        # without being tested
        versions = sorted(manifest_python_versions())
        for earlier, later in zip(versions, versions[1:]):
            self.assertEqual(later, (earlier[0], earlier[1] + 1),
                             "nothing is claimed between %d.%d and %d.%d"
                             % (earlier + later))

    def test_the_suite_is_running_on_a_supported_interpreter(self):
        self.assertGreaterEqual(sys.version_info[:2], manifest_python_floor())

    def test_the_readme_states_the_same_floor(self):
        self.assertIn("Python %d.%d or higher" % manifest_python_floor(),
                      read_project_file(README_PATH))


class TestContinuousIntegration(unittest.TestCase):
    # the workflow is what turns "the suite runs on any platform" into
    # something checked rather than asserted

    def workflow(self):
        return read_project_file(WORKFLOW_PATH)

    def test_the_workflow_is_where_actions_looks_for_it(self):
        self.assertTrue(os.path.isfile(WORKFLOW_PATH),
                        ".github/workflows/tests.yml is missing")

    def test_the_workflow_runs_the_documented_test_command(self):
        self.assertIn('python -m unittest discover', self.workflow())

    def test_the_workflow_runs_on_the_three_platforms(self):
        systems = ' '.join(workflow_matrix('os'))
        for platform in ('ubuntu', 'windows', 'macos'):
            self.assertIn(platform, systems)

    def test_the_matrix_is_the_versions_the_manifest_claims(self):
        tested = [version_pair(value)
                  for value in workflow_matrix('python-version')]

        self.assertEqual(sorted(tested), sorted(manifest_python_versions()))

    def test_the_workflow_runs_on_a_push_and_a_pull_request(self):
        self.assertIn('push:', self.workflow())
        self.assertIn('pull_request:', self.workflow())

    def test_one_failing_combination_does_not_cancel_the_others(self):
        self.assertIn('fail-fast: false', self.workflow())

    def test_the_workflow_installs_nothing(self):
        # the suite is standard library only, so an install step in the
        # workflow would mean that had stopped being true
        self.assertNotIn('pip install', self.workflow())


class TestLicenseFile(unittest.TestCase):
    # README.md and pyproject.toml both declare MIT, so the repository
    # has to carry the text they are declaring

    def test_the_license_file_is_there(self):
        self.assertTrue(os.path.isfile(LICENSE_PATH), 'LICENSE is missing')

    def test_the_license_is_the_mit_text(self):
        license_text = read_project_file(LICENSE_PATH)

        self.assertIn('MIT License', license_text)
        self.assertIn('Permission is hereby granted, free of charge',
                      license_text)
        self.assertIn('THE SOFTWARE IS PROVIDED "AS IS"', license_text)
        self.assertIn('WITHOUT WARRANTY OF ANY KIND', license_text)

    def test_the_license_carries_a_copyright_line(self):
        self.assertRegex(read_project_file(LICENSE_PATH),
                         r'Copyright \(c\) \d{4}')

    def test_the_manifest_declares_the_same_licence(self):
        manifest = read_project_file(MANIFEST_PATH)

        self.assertIn('license = { text = "MIT" }', manifest)
        self.assertIn('License :: OSI Approved :: MIT License', manifest)

    def test_the_readme_points_at_the_file(self):
        self.assertIn('[LICENSE](LICENSE)', read_project_file(README_PATH))


class TestContributingGuide(unittest.TestCase):
    # what a contributor is told has to be what the project does

    def guide(self):
        return read_project_file(CONTRIBUTING_PATH)

    def test_the_guide_is_there(self):
        self.assertTrue(os.path.isfile(CONTRIBUTING_PATH),
                        'CONTRIBUTING.md is missing')

    def test_the_guide_gives_the_test_command(self):
        self.assertIn('python -m unittest discover', self.guide())

    def test_the_guide_covers_the_docstring_convention(self):
        guide = self.guide()

        self.assertIn('docstring', guide.lower())
        self.assertIn('__all__', guide)

    def test_the_guide_explains_the_single_sourced_version(self):
        guide = self.guide()

        self.assertIn('py_maze/version.py', guide)
        self.assertIn('version = { attr = "py_maze.__version__" }', guide)

    def test_the_guide_names_the_supported_floor(self):
        self.assertIn("Python %d.%d and newer" % manifest_python_floor(),
                      self.guide())

    def test_the_readme_points_at_the_guide(self):
        self.assertIn('[CONTRIBUTING.md](CONTRIBUTING.md)',
                      read_project_file(README_PATH))


class TestSaveFormatDocument(unittest.TestCase):
    # docs/save-format.md specifies the file another tool has to write,
    # so everything it specifies is checked against the reader itself

    # every refusal the document tables, as the file that causes it and
    # the message the reader gives for it
    REFUSALS = (
        ('nothing a maze could be drawn as', "just some notes\n"),
        ('a maze above the header', "*   *\n# py_maze save 1\n"),
        ('a format this build does not read', "# py_maze save 2\n*   *\n"),
        ('a marker only drawn on screen', "# py_maze save 1\n*.*\n"),
        ('a ragged maze', "# py_maze save 1\n*****\n*  *\n"),
        ('a header and nothing else', "# py_maze save 1\n"),
        ('a document that is not a maze', '{"notes": "hello"}\n'),
        ('a document with no grid in it', '{"py_maze": 1}\n'),
        ('a document whose grid is not booleans',
         '{"py_maze": 1, "grid": [[1, 0]]}\n'),
        ('a document with a ragged grid',
         '{"py_maze": 1, "grid": [[true, true], [true]]}\n'),
        ('a document whose collectibles are not cells',
         '{"py_maze": 1, "grid": [[true]], "collectibles": [[1]]}\n'),
        ('a document with a collectible off the maze',
         '{"py_maze": 1, "grid": [[true]], "collectibles": [[9, 9]]}\n'),
        ('a document with a collectible on a wall',
         '{"py_maze": 1, "grid": [[true]], "collectibles": [[0, 0]]}\n'),
        ('a document whose seed is neither a number nor a word',
         '{"py_maze": 1, "grid": [[true]], "seed": {}}\n'),
        ('a document whose quest is not a set of doors and boxes',
         '{"py_maze": 1, "grid": [[true]], "quest": 5}\n'),
        ('a document whose door is not a cell and an item',
         '{"py_maze": 1, "grid": [[true]], "quest": {"doors": [[1, 5]]}}\n'),
        ('a document with a box off the maze',
         '{"py_maze": 1, "grid": [[true, false]],'
         ' "quest": {"boxes": [[9, 9, 1]]}}\n'),
        ('a document with a door on a wall',
         '{"py_maze": 1, "grid": [[true, false]],'
         ' "quest": {"doors": [[0, 0, 1]]}}\n'),
        ('a document whose item is below the first stage',
         '{"py_maze": 1, "grid": [[true, false]],'
         ' "quest": {"boxes": [[1, 0, 0]]}}\n'),
        ('a document with its guide off the maze',
         '{"py_maze": 1, "grid": [[true, false]],'
         ' "quest": {"guide": [9, 9]}}\n'),
    )

    # the one refusal the page cannot show in full, and so cannot be one
    # of the rows above: the JSON parser's own account of what it choked
    # on follows the message, and that text belongs to the standard
    # library rather than to py_maze. The page tables the part py_maze
    # writes and says the rest is appended
    PART_REFUSALS = (
        ('a document the JSON parser cannot read', '{"py_maze": 1,\n'),
    )

    def tabled_refusals(self):
        # every message the "What a Reader Must Refuse" section tables,
        # taken from the second column of both of its tables. A row
        # names one message, in backticks, whatever prose follows it
        #
        # Returns:
        #     list: The messages, in the order the section lists them

        section = self.document().split('## What a Reader Must Refuse', 1)
        self.assertEqual(len(section), 2,
                         'the document tables no refusals')
        return re.findall(r'^\|[^|]+\|\s*`([^`]+)`',
                          section[1].split('\n## ')[0], re.MULTILINE)

    def document(self):
        return read_project_file(SAVE_FORMAT_PATH)

    def documented_save(self):
        # the whole example save file, out of the fenced block that draws
        # it
        #
        # Returns:
        #     str: The file exactly as the document shows it

        shown = re.search(r'^```\n(#\s*py_maze save.*?)^```$',
                          self.document(), re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(shown, 'the document shows no example file')
        return shown.group(1)

    def test_the_document_is_there(self):
        self.assertTrue(os.path.isfile(SAVE_FORMAT_PATH),
                        'docs/save-format.md is missing')

    def test_the_example_is_a_file_the_reader_accepts(self):
        grid, collectibles, seed = py_maze.parse_save(self.documented_save())

        self.assertEqual((len(grid), len(grid[0])), (13, 13))
        self.assertEqual(seed, 2024)
        self.assertEqual(sorted(collectibles),
                         [(5, 7), (6, 9), (7, 7), (7, 9)])

    def test_the_example_is_what_the_command_above_it_writes(self):
        # the document draws the output of a --save run, so the run has
        # to still produce it
        generator = py_maze.MazeGenerator(6, 6, seed=2024)
        grid = generator.generate()
        collectibles = py_maze.place_collectibles(grid, 4, generator.random)

        self.assertEqual(py_maze.save_lines(grid, collectibles, 2024),
                         self.documented_save().splitlines())

    def test_the_document_names_the_format_this_build_reads(self):
        document = self.document()

        self.assertIn(py_maze.SAVE_HEADER, document)
        self.assertIn('this build reads %d' % py_maze.SAVE_FORMAT, document)

    def test_the_document_lists_every_marker_a_file_may_carry(self):
        document = self.document()
        for marker in py_maze.SAVE_CHARS:
            if marker == py_maze.OPEN_MARKER:
                # a space is described in words, there being nothing to
                # draw between the backticks
                continue
            self.assertIn('`%s`' % marker, document)

    def test_the_document_rules_out_the_markers_drawn_on_screen(self):
        document = self.document()
        for marker in (py_maze.PLAYER_MARKER, py_maze.SOLUTION_MARKER,
                       py_maze.CHASER_MARKER, py_maze.DOOR_MARKER,
                       py_maze.BOX_MARKER, py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertIn('`%s`' % marker, document)

    def test_every_documented_refusal_is_one_the_reader_makes(self):
        document = self.document()
        for description, text in self.REFUSALS:
            with self.subTest(refusal=description):
                with self.assertRaises(py_maze.SaveFileError) as caught:
                    py_maze.parse_save(text)

                self.assertIn(str(caught.exception), document)

    def test_the_refusal_the_page_shows_in_part_is_one_too(self):
        # the parser's account of the JSON is appended to a message the
        # page can only show the front of, so the front is what is
        # checked and the appendix is only checked to be there
        document = self.document()
        for description, text in self.PART_REFUSALS:
            with self.subTest(refusal=description):
                with self.assertRaises(py_maze.SaveFileError) as caught:
                    py_maze.parse_save(text)

                message = str(caught.exception)
                stem, _, appended = message.partition(': ')
                self.assertIn(stem, document)
                self.assertTrue(appended,
                                'the page says the parser adds its own '
                                'account and nothing was added')

    def test_every_refusal_it_tables_is_one_some_file_produces(self):
        # the direction the missing wall row slipped through: a row can
        # be added to the page, or a message reworded on it, and every
        # test above still passes because nothing reads the page back
        # against the reader. Each row here has to be a message some file
        # in REFUSALS or PART_REFUSALS actually raises
        produced = []
        for _, text in self.REFUSALS + self.PART_REFUSALS:
            with self.assertRaises(py_maze.SaveFileError) as caught:
                py_maze.parse_save(text)
            produced.append(str(caught.exception))

        tabled = self.tabled_refusals()
        self.assertTrue(tabled, 'the section tables no messages')
        for message in tabled:
            with self.subTest(refusal=message):
                self.assertTrue(
                    any(raised.startswith(message) for raised in produced),
                    'the page tables "%s" and no file the suite reads '
                    'raises it' % message)

    def test_the_line_numbers_count_the_comments_and_the_blanks(self):
        text = "# py_maze save 1\n# seed: 2024\n\n***\n*.*\n"

        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save(text)

        self.assertIn('on line 5', str(caught.exception))

    def test_a_maze_with_no_way_through_is_loaded_all_the_same(self):
        # the document says the reader checks the file, not the maze
        grid, _, _ = py_maze.parse_save("# py_maze save 1\n* *\n***\n* *\n")

        self.assertIsNone(py_maze.solve_maze(grid))

    def test_a_line_of_open_cells_is_read_as_a_blank_line(self):
        # the document warns that a row of nothing but open cells
        # disappears, a whitespace-only line being skipped
        grid, _, _ = py_maze.parse_save("# py_maze save 1\n***\n   \n***\n")

        self.assertEqual(len(grid), 2)

    def test_a_stripped_trailing_space_leaves_a_ragged_file(self):
        # the document warns that trailing spaces are open cells, so an
        # editor that strips them breaks the file
        py_maze.parse_save("# py_maze save 1\n****\n*   \n****\n")

        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save("# py_maze save 1\n****\n*\n****\n")

        self.assertIn('expected 4', str(caught.exception))

    def test_the_document_names_the_public_reader_and_writer(self):
        document = self.document()
        for name in ('read_save', 'parse_save', 'parse_json_save',
                     'write_save', 'save_lines', 'save_json', 'picture_chars',
                     'SaveFileError', 'SAVE_CHARS', 'SAVE_FORMAT',
                     'SAVE_HEADER', 'JSON_FORMAT_KEY', 'FORMATS',
                     'STDIO_PATH'):
            self.assertIn('py_maze.%s' % name, document)
            self.assertIn(name, py_maze.__all__)

    def documented_json(self):
        # the example document, out of the fenced block that lays it out
        #
        # Returns:
        #     dict: The document as the reader would parse it

        shown = re.search(r'^```json\n(.*?)^```$', self.document(),
                          re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(shown, 'the document shows no example document')
        return json.loads(shown.group(1))

    def test_the_example_document_is_what_its_command_writes(self):
        # the document is drawn laid out and written on one line, so the
        # two are compared as documents rather than as text
        generator = py_maze.MazeGenerator(2, 3, seed=2024)
        grid = generator.generate()
        collectibles = py_maze.place_collectibles(grid, 2, generator.random)
        written = py_maze.save_json(grid, collectibles, 2024,
                                    py_maze.solve_maze(grid))

        self.assertEqual(self.documented_json(), json.loads(written))

    def test_the_example_document_is_one_the_reader_accepts(self):
        loaded, collectibles, seed = py_maze.parse_save(
            json.dumps(self.documented_json()))

        self.assertEqual(loaded, self.documented_json()['grid'])
        self.assertEqual(sorted(collectibles), [(1, 3), (1, 5)])
        self.assertEqual(seed, 2024)

    def test_the_document_names_every_key_a_document_carries(self):
        shown = self.document()
        for key in self.documented_json():
            self.assertIn('`%s`' % key, shown)

    def test_unreadable_json_says_so_and_names_what_went_wrong(self):
        # the parser's own complaint is worth passing on, but its wording
        # is the interpreter's rather than this project's, so only the
        # opening of the message is documented
        with self.assertRaises(py_maze.SaveFileError) as caught:
            py_maze.parse_save('{"py_maze"\n')

        self.assertIn('the JSON could not be read', str(caught.exception))
        self.assertIn('the JSON could not be read', self.document())

    def test_the_documented_plain_picture_loads_the_way_it_is_shown(self):
        drawn = re.search(r'\*\*`drawn\.txt`:\*\*\n\n```\n(.*?)^```$',
                          self.document(), re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(drawn, 'the document draws no plain picture')

        grid, _, _ = py_maze.parse_save(drawn.group(1),
                                        chars=py_maze.picture_chars('#', '.'))

        self.assertEqual(py_maze.maze_lines(grid),
                         ["* *****", "*     *", "***** *"])

    def test_the_readme_points_at_the_document(self):
        self.assertIn('docs/save-format.md', read_project_file(README_PATH))


class TestLibrarySection(unittest.TestCase):
    # docs/library.md is what a caller reads before importing the package,
    # so everything it shows is checked against the package

    # the modules whose whole public surface the page tables, so a name
    # added to one of them is a name the page has to grow a row for
    TABLED_MODULES = ('algorithms', 'algorithms.backtracker',
                      'algorithms.division', 'algorithms.prim', 'analysis',
                      'generation', 'grid', 'quest', 'saves', 'solving')

    def section(self):
        # the library page, which is the whole of the file now that the
        # section has a page of its own
        #
        # Returns:
        #     str: The page, front matter included

        self.assertTrue(os.path.isfile(LIBRARY_PATH),
                        'docs/library.md is missing')
        return read_project_file(LIBRARY_PATH)

    def tabled_names(self):
        # every name the section's tables give a row of their own, taken
        # from the first column of each row
        #
        # Returns:
        #     set: The names, without the arguments each is shown with

        names = set()
        for row in re.findall(r'^\|(.+?)\|', self.section(), re.MULTILINE):
            for shown in re.findall(r'`([^`]+)`', row):
                # a row shows the call, so the name is what comes before
                # the arguments
                name = shown.split('(')[0].strip()
                if name.isidentifier():
                    names.add(name)

        return names

    def prompt_examples(self):
        # every >>> block on the page, each taken out of the fence drawing
        # it so the fence is not read as part of the output
        #
        # Returns:
        #     list: The blocks, each ready for doctest

        shown = re.findall(r'```python\n(>>>.*?)```', self.section(),
                           re.DOTALL)
        self.assertTrue(shown, 'the section shows no >>> example')
        return shown

    def worked_example(self):
        # the code under "A Worked Example", and the output it shows
        #
        # Returns:
        #     tuple: (code, output) exactly as the page writes them

        shown = re.search(r'## A Worked Example\n.*?```python\n(.*?)```'
                          r'.*?\*\*Output:\*\*\n\n```\n(.*?)```',
                          self.section(), re.DOTALL)
        self.assertIsNotNone(shown, 'the page shows no worked example')
        return shown.group(1), shown.group(2)

    def test_the_section_is_there(self):
        # the page exists, and the front door points a reader at it
        self.assertTrue(os.path.isfile(LIBRARY_PATH),
                        'docs/library.md is missing')
        self.assertIn('docs/library.md', read_project_file(README_PATH))

    def test_the_worked_example_prints_what_the_readme_shows(self):
        # the example is run as it is written, so prose that drifts from
        # the package fails here rather than in a reader's terminal
        code, shown = self.worked_example()

        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(compile(code, LIBRARY_PATH, 'exec'), {})

        self.assertEqual(printed.getvalue(), shown)

    def test_the_worked_example_needs_no_terminal(self):
        # the section promises an example with no game and no keyboard in
        # it, so every name it reaches for has to be one the modules that
        # leave the terminal alone export
        code, _ = self.worked_example()

        terminal_free = set()
        for module in TERMINAL_FREE_MODULES:
            terminal_free.update(
                importlib.import_module('py_maze.%s' % module).__all__)

        reached = set(re.findall(r'py_maze\.(\w+)', code))
        self.assertTrue(reached, 'the worked example calls nothing')
        for name in sorted(reached):
            self.assertIn(name, terminal_free,
                          '%s is not one of the names that leave the '
                          'terminal alone' % name)

    def test_every_prompt_example_holds(self):
        # each >>> block is run as it is written, so prose that drifts from
        # the package fails here rather than in a reader's terminal. Every
        # block rather than the first: a page that checked only its opening
        # example would let every later one rot unread
        for number, block in enumerate(self.prompt_examples()):
            with self.subTest(block=number):
                parsed = doctest.DocTestParser().get_doctest(
                    block, {'py_maze': py_maze}, 'library', LIBRARY_PATH, 0)
                self.assertTrue(parsed.examples,
                                'block %d shows no example' % number)

                reported = io.StringIO()
                result = doctest.DocTestRunner(verbose=False).run(
                    parsed, out=reported.write)

                self.assertEqual(result.failed, 0, reported.getvalue())

    def test_every_name_it_tables_is_one_the_package_exports(self):
        tabled = self.tabled_names()

        self.assertTrue(tabled, 'the section tables no names')
        for name in sorted(tabled):
            self.assertIn(name, py_maze.__all__,
                          '%s is on the library page but not exported' % name)
            self.assertTrue(hasattr(py_maze, name))

    def test_it_tables_the_whole_surface_of_the_modules_it_covers(self):
        tabled = self.tabled_names()

        for module in self.TABLED_MODULES:
            imported = importlib.import_module('py_maze.%s' % module)
            for name in imported.__all__:
                self.assertIn(name, tabled,
                              '%s is exported by py_maze.%s but the library '
                              'page does not table it' % (name, module))

    def test_it_names_every_marker_a_maze_is_drawn_with(self):
        section = self.section()

        markers = [name for name in py_maze.__all__ if name.endswith('MARKER')]
        self.assertTrue(markers, 'the package exports no markers')
        for name in markers:
            self.assertIn('`%s`' % name, section)


class TestCarvingSectionExamples(MainRunner, unittest.TestCase):
    # the documentation shows the maze each of these options prints. Every
    # one of those is run as it is written, so a page that drifts from the
    # package fails here rather than in a reader's terminal

    # the page the example is on, the heading it sits under, and the
    # command it shows
    EXAMPLES = (
        (GENERATING_PATH, '## Carving Algorithms',
         'python -m py_maze -d easy --seed 2024 --algorithm prim'),
        (GENERATING_PATH, '## Carving Algorithms',
         'python -m py_maze -d easy --seed 2024 --algorithm division'),
        (GENERATING_PATH, '## Braiding',
         'python -m py_maze -d easy --seed 2024 --braid --solve'),
        (SCRIPTING_PATH, '## A Quiet Run',
         'python -m py_maze -d easy --seed 2024 --quiet'),
        (OPTIONS_PATH, '## Drawing Styles',
         'python -m py_maze -d easy --seed 2024 -q --style ascii'),
        (OPTIONS_PATH, '## Drawing Styles',
         'python -m py_maze -d easy --seed 2024 -q --style box'),
        (OPTIONS_PATH, '## Drawing Styles',
         'python -m py_maze -d easy --seed 2024 -q --style block'),
    )

    def shown(self, path, heading, command):
        # the maze the documentation shows the command printing
        #
        # Args:
        #     path: The page the example is on
        #     heading: The section the example sits under
        #     command: The command line the example runs
        #
        # Returns:
        #     str: The maze, without the start and end markers round it

        self.assertTrue(os.path.isfile(path), '%s is missing' % path)
        page = read_project_file(path)

        start = page.find(heading)
        self.assertNotEqual(start, -1,
                            '%s has no %s section'
                            % (os.path.basename(path), heading))

        # the picture is a fenced block on most of the pages and a
        # <pre> inside a folded block on the two the site draws as
        # pictures instead, so both forms are read. What is held to
        # either way is that the maze stands under the command's own
        # **Output:** label rather than somewhere further down the page
        at = page.find('```bash\n%s\n```' % command, start)
        self.assertNotEqual(at, -1,
                            '%s shows no %s command'
                            % (os.path.basename(path), command))

        labelled = page.find('**Output:**', at)
        self.assertNotEqual(labelled, -1,
                            '%s labels no output for %s'
                            % (os.path.basename(path), command))

        drawn = re.search(
            r'(?:```\n|<pre><code>)start\n(.*?)end\n(?:```|</code></pre>)',
            page[labelled:], re.DOTALL)
        self.assertIsNotNone(drawn,
                             '%s shows no output for %s'
                             % (os.path.basename(path), command))

        return drawn.group(1).rstrip('\n')

    def test_each_example_prints_the_maze_the_readme_shows(self):
        for path, heading, command in self.EXAMPLES:
            with self.subTest(command=command):
                argv = command.split()[3:]
                output, _ = self.run_main(argv)

                self.assertEqual(self.maze_of(output),
                                 self.shown(path, heading, command))

    def test_every_style_there_is_has_a_picture_among_them(self):
        # the three above are read as the examples they are, so a
        # fourth style shipped with no picture on the page is a style
        # the loop above never draws - and the page's own table would
        # go on naming it as though it were shown. The commands are
        # what is read rather than the pictures: a style named in a
        # command the loop runs has its picture compared by the check
        # above, which is the half this one cannot do twice
        drawn = {command.split('--style')[1].strip()
                 for _, _, command in self.EXAMPLES if '--style' in command}

        self.assertEqual(drawn, set(py_maze.STYLES))


class TestScriptingSection(MainRunner, unittest.TestCase):
    # docs/scripting.md is what a script is written against, so every
    # example on it is run and every code it tables is checked

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def section(self):
        # the scripting page, which is the whole of the file now that the
        # section has a page of its own
        #
        # Returns:
        #     str: The page, front matter included

        self.assertTrue(os.path.isfile(SCRIPTING_PATH),
                        'docs/scripting.md is missing')
        return read_project_file(SCRIPTING_PATH)

    def fenced(self, pattern):
        # one fenced block of the section, by whatever introduces it
        #
        # Args:
        #     pattern: Expression matching up to the block, capturing it
        #
        # Returns:
        #     str: The block, without the fences around it

        shown = re.search(pattern, self.section(), re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(shown, 'the page shows no %s block' % pattern)
        return shown.group(1)

    def test_the_section_is_there(self):
        # the page exists, and the front door points a reader at it
        self.assertTrue(os.path.isfile(SCRIPTING_PATH),
                        'docs/scripting.md is missing')
        self.assertIn('docs/scripting.md', read_project_file(README_PATH))

    def test_the_documented_json_is_what_its_command_writes(self):
        # laid out in the README and written on one line, so the two are
        # compared as documents rather than as text
        grid = py_maze.MazeGenerator(2, 2, seed=2024).generate()
        written = py_maze.save_json(grid, seed=2024,
                                    solution=py_maze.solve_maze(grid))

        self.assertEqual(json.loads(self.fenced(r'^```json\n(.*?)^```$')),
                         json.loads(written))

    def test_the_documented_json_run_prints_that_document(self):
        output, _ = self.run_main(['-w', '2', '-H', '2', '--seed', '2024',
                                   '--solve', '--format', 'json'])

        self.assertEqual(json.loads(output),
                         json.loads(self.fenced(r'^```json\n(.*?)^```$')))

    def test_the_documented_plain_picture_loads_as_it_is_shown(self):
        # the file and the maze it comes back as are read together, so
        # the output block matched is the one below that file
        example = re.search(
            r'\*\*`drawn\.txt`:\*\*\n\n```\n(.*?)^```\n'
            r'.*?\*\*Output:\*\*\n\n```\nstart\n(.*?)end\n```',
            self.section(), re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(example, 'the section draws no plain picture')

        path = os.path.join(self.directory.name, 'drawn.txt')
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(example.group(1))

        output, _ = self.run_main(['--load', path, '--wall-char', '#',
                                   '--open-char', '.', '--quiet'])

        self.assertEqual(self.maze_of(output), example.group(2).rstrip('\n'))

    def test_the_documented_write_command_writes_the_picture_it_shows(self):
        # the page's own command, run as written but for the path it
        # saves to, so a size or a seed edited on the page without the
        # picture under it fails here rather than in front of a reader
        command = self.fenced(
            r'```bash\n(python -m py_maze [^\n]*--save handoff\.txt[^\n]*)\n')
        shown = self.fenced(r'\*\*`handoff\.txt`:\*\*\n\n```\n(.*?)^```$')

        written = os.path.join(self.directory.name, 'handoff.txt')
        argv = [part.strip("'") for part in command.split()[3:]]
        argv[argv.index('--save') + 1] = written

        self.run_main(argv)

        self.assertEqual(read_project_file(written), shown)

    def test_the_written_picture_is_not_shown_under_the_loaded_one_s_name(self):
        # the two sections sat under one file name, so the page read as
        # though the write had produced the file the read consumed
        page = self.section()

        self.assertEqual(page.count('**`drawn.txt`:**'), 1)
        self.assertEqual(page.count('**`handoff.txt`:**'), 1)
        self.assertNotIn('--save drawn.txt', page)

    def test_the_pipeline_it_shows_runs_end_to_end(self):
        command = self.fenced(r'```bash\n(python -m py_maze [^\n]*\|[^\n]*)\n')
        first, second = [half.split()[3:] for half in command.split('|')]

        written, _ = self.run_main(first)
        read, _ = self.run_main(second, stdin=written)

        self.assertIn(py_maze.SOLUTION_MARKER, self.maze_of(read))

    def test_it_tables_the_code_for_everything_that_can_go_wrong(self):
        codes = {
            'The run finished': py_maze.EXIT_OK,
            'An option the command line will not take': py_maze.EXIT_USAGE,
            'A file that is not a maze this build can read':
                py_maze.EXIT_SAVE_FILE,
            'A file that could not be read, or written':
                py_maze.EXIT_FILE_ERROR,
            'A maze with no way from the entrance to the exit':
                py_maze.EXIT_NO_WAY_THROUGH,
        }
        section = self.section()

        for description, code in codes.items():
            self.assertIn('| `%d` | %s |' % (code, description), section)

    def test_it_names_every_code_the_command_line_exports(self):
        section = self.section()

        for name in py_maze.cli.__all__:
            if name.startswith('EXIT_'):
                self.assertIn('`py_maze.%s`' % name, section)


class TestAnalysisPage(MainRunner, unittest.TestCase):
    # docs/analysis.md is what a reader of the measurements goes to, so
    # every number it prints is one a run still prints and every call it
    # tables is one the package still exports

    def page(self):
        self.assertTrue(os.path.isfile(ANALYSIS_PATH),
                        'docs/analysis.md is missing')
        return read_project_file(ANALYSIS_PATH)

    def shown_tallies(self):
        # every pair of tally lines the page draws in a fenced block,
        # each the output of a command shown above it
        #
        # Returns:
        #     list: One list of lines per block

        return [block.splitlines() for block in re.findall(
            r'^```\n(cells .*?)^```$', self.page(),
            re.DOTALL | re.MULTILINE)]

    def test_the_page_is_there_and_the_front_door_points_at_it(self):
        self.assertIn('docs/analysis.md', read_project_file(README_PATH))
        self.assertIn('analysis.md', read_project_file(SITE_NAV_PATH))

    def test_every_tally_block_it_draws_is_two_lines(self):
        # the page says two lines rather than one, and shows three blocks
        blocks = self.shown_tallies()

        self.assertEqual(len(blocks), 3,
                         'the page draws %d tally blocks' % len(blocks))
        for block in blocks:
            with self.subTest(block=block[0]):
                self.assertEqual(len(block), 2)

    def test_the_plain_run_it_shows_prints_what_it_draws(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '--quiet',
                                   '--stats'])

        printed = [line for line in output.splitlines()
                   if line.startswith(('cells ', 'longest '))]

        self.assertEqual(self.shown_tallies()[0], printed)

    def test_the_braided_run_it_shows_prints_what_it_draws(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '--braid',
                                   '0.5', '--quiet', '--stats'])
        printed = [line for line in output.splitlines()
                   if line.startswith(('cells ', 'longest '))]

        self.assertEqual(self.shown_tallies()[2], printed)

    def test_the_unsolvable_maze_it_shows_reports_what_it_draws(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        saved = os.path.join(directory.name, 'blocked.txt')
        with open(saved, 'w', encoding='utf-8') as handle:
            handle.write(UNSOLVABLE_SAVE)

        output, _ = self.run_main(['--load', saved, '--quiet', '--stats'])
        printed = [line for line in output.splitlines()
                   if line.startswith(('cells ', 'longest '))]

        self.assertEqual(self.shown_tallies()[1], printed)

    def test_the_document_it_lays_out_is_the_key_its_command_writes(self):
        shown = re.search(r'^```json\n(.*?)^```$', self.page(),
                          re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(shown, 'the page lays out no document')

        output, _ = self.run_main(['-w', '2', '-H', '3', '--seed', '2024',
                                   '--stats', '--format', 'json'])

        self.assertEqual(json.loads(shown.group(1)),
                         json.loads(output)['stats'])

    def test_it_names_every_measurement_maze_stats_takes(self):
        # a key added to the measurements and not to the page is a number
        # a run prints that nothing explains
        page = self.page()
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        for key in py_maze.maze_stats(grid):
            with self.subTest(key=key):
                self.assertIn('`%s`' % key, page,
                              'docs/analysis.md explains no %s' % key)

    def test_it_names_every_part_of_the_difficulty_score(self):
        # the item asks for the score to be published as what it is made
        # of, so the parts are read off the package rather than trusted
        page = self.page()

        for part in py_maze.DIFFICULTY_PARTS:
            with self.subTest(part=part):
                self.assertIn('**%s**' % part, page,
                              'docs/analysis.md does not name the %s part'
                              % part)

    def test_it_names_the_ceiling_the_score_actually_uses(self):
        self.assertIn('`%s`' % py_maze.JUNCTION_CEILING, self.page())
        self.assertIn('JUNCTION_CEILING', self.page())

    def test_every_call_it_tables_is_one_the_package_exports(self):
        tabled = set()
        for row in re.findall(r'^\|(.+?)\|', self.page(), re.MULTILINE):
            for shown in re.findall(r'`([^`]+)`', row):
                name = shown.split('(')[0].strip()
                if name.isidentifier():
                    tabled.add(name)

        self.assertTrue(tabled, 'the page tables no calls')
        for name in sorted(tabled):
            with self.subTest(name=name):
                self.assertIn(name, py_maze.__all__,
                              '%s is on the analysis page but not exported'
                              % name)

    def test_it_tables_the_whole_measuring_surface(self):
        # the page is where a reader of the measurements lands, so a name
        # added to py_maze.analysis has to reach a row here as well
        tabled = self.page()

        for name in py_maze.analysis.__all__:
            if name == 'UNSEARCHED':
                # re-exported from py_maze.solving, and covered by the
                # library page where the sentinel itself is explained
                continue
            with self.subTest(name=name):
                self.assertIn('`%s' % name, tabled,
                              '%s is exported by py_maze.analysis and the '
                              'analysis page does not table it' % name)

    def test_every_prompt_example_it_shows_holds(self):
        blocks = re.findall(r'```python\n(>>>.*?)```', self.page(),
                            re.DOTALL)
        self.assertTrue(blocks, 'the page shows no >>> example')

        for number, block in enumerate(blocks):
            with self.subTest(block=number):
                parsed = doctest.DocTestParser().get_doctest(
                    block, {}, 'analysis', ANALYSIS_PATH, 0)
                self.assertTrue(parsed.examples,
                                'block %d shows no example' % number)

                reported = io.StringIO()
                result = doctest.DocTestRunner(verbose=False).run(
                    parsed, out=reported.write)

                self.assertEqual(result.failed, 0, reported.getvalue())

    def test_every_page_it_links_is_one_the_site_builds(self):
        # the links are written as the .html the build puts there, so a
        # page renamed under docs/ leaves this one pointing at a 404
        for link in re.findall(r'\]\((\S+?\.html)(?:#\S+?)?\)',
                               self.page()):
            with self.subTest(link=link):
                self.assertTrue(
                    os.path.isfile(os.path.join(
                        DOCS_DIR, link[:-len('.html')] + '.md')),
                    'docs/analysis.md links %s, which no page builds'
                    % link)


class TestDevelopmentFileTree(unittest.TestCase):
    # the tree on docs/development.md is the map of the repository: an
    # entry it draws has to exist, and a file the repository carries has to
    # be on it

    # what a reader is expected to find on the map, whether or not the
    # rest of the suite already reads it. The root's own documents are
    # not among these: expected() reads them off the root instead, so a
    # document added there has to go on the map rather than being left
    # off it by a second hand-written list. What is named here is
    # everything in the root that is not prose - the three folders, the
    # two launchers, the suite, the manifest, the ignore file and the
    # licence, none of which root_documents() says anything about
    EXPECTED = ('py_maze/', 'docs/', '.github/', 'py_maze.bat', 'py_maze.sh',
                'test_py_maze.py', 'pyproject.toml', '.gitignore', 'LICENSE')

    def expected(self):
        # every entry the map has to draw
        #
        # Returns:
        #     list: What EXPECTED names, and the Markdown documents the
        #     repository root carries

        return list(self.EXPECTED) + sorted(root_documents())

    def tree(self):
        # the fenced block drawing the project structure
        #
        # Returns:
        #     str: The tree, without the fences around it

        self.assertTrue(os.path.isfile(DEVELOPMENT_PATH),
                        'docs/development.md is missing')

        drawn = re.search(r'The project structure:\n\n```\n(.*?)^```$',
                          read_project_file(DEVELOPMENT_PATH),
                          re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(drawn,
                             'docs/development.md draws no project structure')
        return drawn.group(1)

    def test_it_lists_the_files_the_repository_carries(self):
        tree = self.tree()

        for name in self.expected():
            with self.subTest(entry=name):
                self.assertIn(name, tree,
                              '%s is not on the project structure map'
                              % name)

    def test_every_entry_it_draws_is_really_there(self):
        # each level is indented four characters, either the line running
        # down past an entry or the blank left where that line has ended
        entry = re.compile(r'((?:%s|%s)*)(?:%s|%s)(\S+)'
                           % (re.escape(TREE_TRUNK), TREE_GAP,
                              re.escape(TREE_BRANCH), re.escape(TREE_LAST)))

        parents = []
        drawn = 0
        for line in self.tree().splitlines():
            found = entry.match(line)
            if found is None:
                continue

            # an entry sits under the entry one level shallower than it,
            # so the path to it is every parent above it on the map
            depth = len(found.group(1)) // len(TREE_GAP)
            name = found.group(2).rstrip('/')
            parents = parents[:depth]

            self.assertTrue(
                os.path.exists(os.path.join(PROJECT_ROOT, *parents, name)),
                '%s is on the project structure map but not in the '
                'repository' % '/'.join(parents + [name]))

            parents.append(name)
            drawn += 1

        self.assertGreaterEqual(drawn, len(self.EXPECTED))


class TestDocumentationSite(unittest.TestCase):
    # the documentation is a site built out of docs/ by GitHub Pages, and
    # the README is the front door to it. What is checked here is that the
    # two agree with each other and that nothing published is unreachable

    # every page of the site, and the file it is written in
    PAGES = ('index.md', 'QUICKSTART.md', 'CHEATSHEET.md', 'installation.md',
             'options.md', 'generating.md', 'saving.md', 'solving.md',
             'analysis.md', 'playing.md', 'modes.md', 'scripting.md',
             'examples.md', 'library.md', 'save-format.md',
             'how-it-works.md', 'development.md')

    def nav(self):
        return read_project_file(SITE_NAV_PATH)

    def test_every_page_the_site_publishes_is_there(self):
        for name in self.PAGES:
            self.assertTrue(os.path.isfile(os.path.join(DOCS_DIR, name)),
                            'docs/%s is missing' % name)

    def test_no_page_is_published_without_being_listed_here(self):
        # a page added to docs/ and nowhere else is a page the rest of
        # this class never checks
        self.assertEqual(published_pages(), set(self.PAGES))

    def test_every_page_carries_the_front_matter_the_layout_reads(self):
        # a Markdown file with no front matter is copied out verbatim
        # rather than built, so a reader downloads it instead of reading it
        for name in self.PAGES:
            with self.subTest(page=name):
                page = read_project_file(os.path.join(DOCS_DIR, name))

                self.assertTrue(page.startswith('---\n'),
                                'docs/%s opens with no front matter' % name)
                front = page.split('---\n', 2)[1]
                self.assertIn('title:', front,
                              'docs/%s front matter names no title' % name)

    def test_the_menu_lists_every_page_and_nothing_else(self):
        listed = set(re.findall(r'^\s*file:\s*(\S+)$', self.nav(),
                                re.MULTILINE))

        self.assertEqual(listed, set(self.PAGES),
                         'the side menu and the pages have drifted apart')

    def test_every_menu_link_points_at_the_page_beside_it(self):
        # the menu names a page by its file and links it by its URL, and a
        # mismatch between the two silently unhighlights the current page
        entries = re.findall(r'file:\s*(\S+)\s*\n\s*url:\s*(\S+)', self.nav())

        self.assertEqual(len(entries), len(self.PAGES))
        for name, url in entries:
            with self.subTest(page=name):
                self.assertEqual(url, '/%s.html' % name[:-len('.md')])

    def test_every_link_a_page_writes_as_html_points_at_a_built_page(self):
        # the site rewrites a Markdown link to a .md file into the .html the
        # build writes, but a raw href in a page is left exactly as typed.
        # One ending in .md therefore ships to the site pointing at a file
        # the build never puts there, and 404s where it looked fine locally
        for name in self.PAGES:
            page = read_project_file(os.path.join(DOCS_DIR, name))

            for link in re.findall(r'href="([^"]+)"', page):
                if link.startswith(('http://', 'https://', 'mailto:', '#')):
                    continue
                with self.subTest(page=name, link=link):
                    target = link.split('#', 1)[0]

                    self.assertFalse(
                        target.endswith('.md'),
                        'docs/%s links %s as a raw href, which the site '
                        'leaves pointing at a page it does not build'
                        % (name, target))
                    self.assertFalse(
                        target.startswith('/'),
                        'docs/%s links %s absolutely, which misses the base '
                        'URL a project site is served from' % (name, target))
                    self.assertTrue(
                        os.path.isfile(os.path.join(
                            DOCS_DIR, target[:-len('.html')] + '.md')),
                        'docs/%s links %s, which no page of the site builds'
                        % (name, target))

    def test_the_readme_is_a_front_door_rather_than_a_manual(self):
        readme = read_project_file(README_PATH)

        self.assertLessEqual(len(readme.splitlines()), README_MAX_LINES)
        self.assertLessEqual(len(readme), README_MAX_CHARACTERS)

    def test_the_readme_points_at_every_page_of_the_site(self):
        readme = read_project_file(README_PATH)

        for name in self.PAGES:
            if name == 'index.md':
                continue
            with self.subTest(page=name):
                self.assertIn('docs/%s' % name, readme,
                              'the README links no reader to docs/%s' % name)

    def features(self, markdown):
        # the bullets of a "## Features" list, one string apiece, with a
        # wrapped bullet joined back into the line it reads as and the
        # emoji taken off the front. The site's list carries none, so the
        # emoji is the one difference between the two lists that is a
        # choice rather than a drift
        #
        # Args:
        #     markdown: The whole of a file carrying a Features list
        #
        # Returns:
        #     list: The bullets, in the order they are written

        section = re.search(r'^## Features\n(.*?)(?=^## )', markdown,
                            re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(section, 'no Features list to read')

        bullets = []
        for line in section.group(1).splitlines():
            if line.startswith('- '):
                bullets.append(line[2:].strip())
            elif line.strip() and bullets:
                # a bullet wrapped onto a second line is one bullet
                bullets[-1] += ' ' + line.strip()

        self.assertTrue(bullets, 'the Features list is empty')
        return [re.sub(r'^[^*]*(?=\*\*)', '', bullet) for bullet in bullets]

    def test_the_site_lists_the_features_the_readme_does(self):
        # the front page of the repository and the front page of the site
        # are the one list written twice, so a feature added to only one
        # of them leaves whoever reads the other never told about it.
        # --stats shipped into the README alone, and nothing here caught it
        self.assertEqual(
            self.features(read_project_file(
                os.path.join(DOCS_DIR, 'index.md'))),
            self.features(read_project_file(README_PATH)),
            'the two Features lists have drifted apart')

    def test_the_readme_links_the_site_itself(self):
        # which address that is, and whether the three files naming it
        # agree, is TestTheSiteUrlIsRecordedOnce's; what is read here is
        # that the README links the site at all
        readme = read_project_file(README_PATH)

        self.assertRegex(readme, r'\]\(https://\S+\.github\.io/')

    def test_the_layout_builds_its_links_from_that_base(self):
        # a bare absolute path resolves to the owner's root rather than the
        # repository's, so every link the layout writes to a page of the
        # site goes through relative_url and picks the base URL up
        layout = read_project_file(SITE_LAYOUT_PATH)

        # srcset is read too: a picture picks the mark it draws out of
        # that attribute rather than out of src, so a link written there
        # misses the base URL exactly as one written in an href would.
        # So is data-index, which is the address the script fetches the
        # search index from and is a link in everything but the name
        written = re.findall(
            r'(?:href|src|srcset|data-index)="([^"]+)"', layout)
        self.assertTrue(written, 'the layout writes no links')

        for link in written:
            with self.subTest(link=link):
                if link.startswith('{{'):
                    self.assertRegex(
                        link, r'relative_url|site\.source_url',
                        '%s neither takes the base URL nor leaves the site'
                        % link)
                else:
                    self.assertFalse(
                        link.startswith('/'),
                        '%s is absolute and would miss the base URL' % link)

    def assets(self):
        # the files under docs/assets that are marks rather than code
        #
        # Returns:
        #     list: The file names, without the folder in front of them

        return sorted(name for name in os.listdir(SITE_ASSETS_DIR)
                      if name.endswith('.svg'))

    def test_every_asset_the_layout_draws_is_one_the_site_carries(self):
        # a mark the header points at and the repository does not hold is
        # a broken image on every page, and the build reports nothing
        layout = read_project_file(SITE_LAYOUT_PATH)

        named = re.findall(r"'(/assets/[^']+)'\s*\|\s*relative_url", layout)
        self.assertTrue(named, 'the layout draws nothing out of assets')

        for path in named:
            with self.subTest(asset=path):
                self.assertTrue(
                    os.path.isfile(os.path.join(DOCS_DIR, path.lstrip('/'))),
                    'the layout draws %s, which docs/ does not carry' % path)

    def test_every_mark_the_site_carries_is_one_the_layout_draws(self):
        # the other way round: a mark added to docs/assets and drawn by
        # nothing is a file the site publishes and no page ever shows
        layout = read_project_file(SITE_LAYOUT_PATH)

        self.assertTrue(self.assets(), 'the site carries no marks')
        for name in self.assets():
            with self.subTest(mark=name):
                self.assertIn(
                    '/assets/%s' % name, layout,
                    'docs/assets/%s is published and drawn by nothing'
                    % name)

    def test_the_header_carries_one_mark_for_each_theme(self):
        # an <img> cannot inherit the page's ink, so the dark-ink art and
        # the light-ink art are two files with the stylesheet showing one
        # of them. A mark the layout names and the stylesheet does not is
        # a mark drawn in both themes at once
        layout = read_project_file(SITE_LAYOUT_PATH)
        stylesheet = read_project_file(SITE_CSS_PATH)

        for mark in ('logo-dark', 'logo-light', 'icon-dark', 'icon-light'):
            with self.subTest(mark=mark):
                self.assertIn('/assets/%s.svg' % mark, layout)

        for rule in ('.brand-art.on-light', '.brand-art.on-dark'):
            with self.subTest(rule=rule):
                self.assertIn(rule, stylesheet,
                              '%s draws no mark' % rule)

    def test_the_header_falls_back_to_the_icon_where_the_menu_does(self):
        # the wordmark is 108px of lettering beside a menu button, which
        # is why it gives way to the square icon at the same width the
        # side menu gives way to a drawer
        layout = read_project_file(SITE_LAYOUT_PATH)

        sources = re.findall(r'<source([^>]+)>', layout)
        self.assertEqual(len(sources), 2,
                         'the header draws neither icon, or draws one of '
                         'them unconditionally')

        for source in sources:
            with self.subTest(source=source.strip()):
                self.assertIn('media="(max-width: 900px)"', source)
                self.assertIn('/assets/icon-', source)

    def test_the_brand_link_is_named_where_its_lettering_is_artwork(self):
        # the wordmark carries "py_maze" as vector rather than as text,
        # so the header draws no lettering a reader or a screen reader
        # can pick the link out by
        layout = read_project_file(SITE_LAYOUT_PATH)

        brand = re.search(r'<a class="brand".*?</a>', layout, re.DOTALL)
        self.assertIsNotNone(brand, 'the header carries no brand link')

        for attribute in ('title=', 'aria-label='):
            with self.subTest(attribute=attribute):
                self.assertIn(attribute, brand.group(0))
        self.assertEqual(brand.group(0).count('alt='), 2,
                         'a mark in the header carries no alt text')

    def test_the_favicon_is_the_file_rather_than_a_copy_of_it(self):
        # a data URI is a second drawing of the icon to keep in step with
        # the first, and the repository already carries the icon
        layout = read_project_file(SITE_LAYOUT_PATH)

        self.assertRegex(
            layout,
            r'<link rel="icon"[^>]*\'/assets/favicon\.svg\'[^>]*>')
        self.assertNotIn('data:image/svg+xml', layout,
                         'the tab icon is drawn inline as well as in a file')


class TestOptionsPageTablesEveryOption(unittest.TestCase):
    # the table docs/options.md opens with is the only place a reader is
    # told an option exists, and build_parser() is what decides whether
    # it does. The two are held against each other here, the way the
    # library page's tables are held against __all__, so an option added
    # to the parser and left off the page fails a test rather than
    # shipping with nothing saying it is there

    def tabled(self):
        # the options table at the head of the page
        #
        # Returns:
        #     dict: The long form each row names, against the short form
        #     in the column beside it, which is '' for a row that leaves
        #     that column empty

        lines = read_project_file(OPTIONS_PATH).splitlines()
        heading = '| Option | Short | Default | Description |'
        self.assertIn(heading, lines, 'docs/options.md tables no options')

        rows = {}
        for line in lines[lines.index(heading) + 2:]:
            if not line.startswith('|'):
                break
            cells = [cell.strip() for cell in line.strip('|').split('|')]
            rows[cells[0].strip('`')] = cells[1].strip('`')

        self.assertTrue(rows, 'the options table has no rows')
        return rows

    def defined(self):
        # every option the parser takes, read off the parser itself
        #
        # argparse keeps no public list of its actions, and format_help()
        # is the same list wrapped for a terminal, so the private one is
        # read rather than the help text re-parsed
        #
        # Returns:
        #     dict: The long form of each option, against its short form,
        #     which is '' for an option that has none

        parser = py_maze.cli.build_parser()

        options = {}
        for action in parser._actions:
            if not action.option_strings:
                continue

            long = [name for name in action.option_strings
                    if name.startswith('--')]
            short = [name for name in action.option_strings
                     if not name.startswith('--')]
            self.assertEqual(len(long), 1,
                             '%s names no one long form'
                             % (action.option_strings,))
            options[long[0]] = short[0] if short else ''

        self.assertTrue(options, 'the parser takes no options')
        return options

    def test_the_parser_takes_no_positional_argument(self):
        # the table has a column for an option and none for an argument,
        # so a positional added to the parser would be documented by
        # nothing and skipped by defined() above
        parser = py_maze.cli.build_parser()

        positional = [action.dest for action in parser._actions
                      if not action.option_strings]
        self.assertEqual(positional, [],
                         'py_maze takes an argument the options table has '
                         'no column for')

    def test_every_option_the_parser_defines_is_tabled(self):
        tabled = self.tabled()

        for name in sorted(self.defined()):
            with self.subTest(option=name):
                self.assertIn(name, tabled,
                              '%s is an option py_maze takes and the page '
                              'does not table it' % name)

    def test_every_option_it_tables_is_one_the_parser_defines(self):
        defined = self.defined()

        for name in sorted(self.tabled()):
            with self.subTest(option=name):
                self.assertIn(name, defined,
                              '%s is tabled on the page and py_maze does '
                              'not take it' % name)

    def test_every_short_form_it_tables_is_the_one_the_parser_takes(self):
        # a row naming the wrong letter reads as an option that is there
        # and answers nothing a reader types
        defined = self.defined()

        for name, short in sorted(self.tabled().items()):
            if name not in defined:
                continue
            with self.subTest(option=name):
                self.assertEqual(short, defined[name],
                                 'the page gives %s the short form %r and '
                                 'py_maze takes %r'
                                 % (name, short, defined[name]))


class TestStatusCodesAreTabled(unittest.TestCase):
    # a status code is the one thing a script reads instead of the
    # message, so the codes py_maze.cli exports and the codes
    # docs/scripting.md tables have to be the same list, said the same
    # way. Both sides are read off the files: the comment beside a
    # definition is the wording, and the table is held to it

    def exported(self):
        # Returns:
        #     list: The EXIT_ names py_maze.cli exports, sorted

        names = sorted(name for name in py_maze.cli.__all__
                       if name.startswith('EXIT_'))
        self.assertTrue(names, 'py_maze.cli exports no status codes')
        return names

    def stated(self):
        # what the module says each code means, read from the comment
        # beside the definition rather than from a list written here
        #
        # Returns:
        #     dict: The name of each code, against the sentence beside it

        source = read_project_file(CLI_PATH)

        return {name: comment.strip() for name, comment
                in re.findall(r'^(EXIT_\w+) = \d+\s+# (.+)$', source,
                              re.MULTILINE)}

    def tabled(self):
        # the status-code table on the scripting page
        #
        # Returns:
        #     dict: The code each row gives, against what it says happened

        lines = read_project_file(SCRIPTING_PATH).splitlines()
        heading = '| Code | What happened |'
        self.assertIn(heading, lines,
                      'docs/scripting.md tables no status codes')

        rows = {}
        for line in lines[lines.index(heading) + 2:]:
            if not line.startswith('|'):
                break
            cells = [cell.strip() for cell in line.strip('|').split('|')]
            rows[int(cells[0].strip('`'))] = cells[1]

        self.assertTrue(rows, 'the status-code table has no rows')
        return rows

    def test_every_code_it_exports_is_stated_where_it_is_defined(self):
        stated = self.stated()

        for name in self.exported():
            with self.subTest(code=name):
                self.assertIn(name, stated,
                              '%s is defined with no comment saying what '
                              'it means' % name)

    def test_every_code_it_exports_is_tabled_on_the_scripting_page(self):
        tabled = self.tabled()

        for name in self.exported():
            number = getattr(py_maze.cli, name)
            with self.subTest(code=name):
                self.assertIn(number, tabled,
                              '%s exits %d and docs/scripting.md tables no '
                              'such code' % (name, number))

    def test_every_code_it_tables_is_one_the_module_exports(self):
        numbers = {getattr(py_maze.cli, name) for name in self.exported()}

        for number in sorted(self.tabled()):
            with self.subTest(code=number):
                self.assertIn(number, numbers,
                              'docs/scripting.md tables %d, which py_maze '
                              'never exits with' % number)

    def test_the_table_says_what_the_module_says(self):
        # the same sentence in both places, so a code whose meaning is
        # corrected in one is corrected in the other rather than the two
        # drifting into saying different things about one number
        stated, tabled = self.stated(), self.tabled()

        for name in self.exported():
            number = getattr(py_maze.cli, name)
            with self.subTest(code=name):
                self.assertEqual(tabled.get(number), stated.get(name),
                                 '%s is tabled as %r and defined as %r'
                                 % (name, tabled.get(number),
                                    stated.get(name)))


class TestEveryLinkOnTheSiteLands(unittest.TestCase):
    # a link between two pages of the site is written once and read by
    # everyone, and nothing about the build reports one that lands
    # nowhere: Jekyll rewrites a .md target to the .html it wrote and
    # says nothing about a target it never wrote, and an anchor is never
    # looked at by anything at all. So both are read here, before a
    # reader finds them

    def pages(self):
        # Returns:
        #     list: Every published page, in a settled order

        return sorted(published_pages())

    def body(self, name):
        # one page with its fenced blocks taken out, so the commands and
        # the mazes a page shows are not read as links to check
        #
        # Args:
        #     name: The page's file name, without the folder
        #
        # Returns:
        #     str: What is left of the page

        return strip_fenced_blocks(
            read_project_file(os.path.join(DOCS_DIR, name)))

    def anchors(self, name):
        # every anchor the built page carries, which is one for each of
        # its headings. The front matter title is drawn by the layout
        # rather than by the Markdown, so it carries none
        #
        # Args:
        #     name: The page's file name, without the folder
        #
        # Returns:
        #     list: The anchors, in the order the headings are written

        return [heading_anchor(heading) for heading
                in re.findall(r'^#{1,6}\s+(.+?)\s*$', self.body(name),
                              re.MULTILINE)]

    def links(self, name):
        # every link off one page that is not to another site: the ones
        # written as Markdown and the ones written as a raw href, both
        # of which the build leaves pointing wherever they were aimed
        #
        # Args:
        #     name: The page's file name, without the folder
        #
        # Returns:
        #     list: The targets, each as it is written on the page

        body = self.body(name)
        written = (re.findall(r'\]\(([^)\s]+)\)', body)
                   + re.findall(r'href="([^"]+)"', body))

        return [target for target in written
                if not target.startswith(('http://', 'https://', 'mailto:'))]

    def test_the_pages_carry_links_to_read(self):
        # a walk that found nothing would pass everything below it in
        # silence, which is the shape of a check that has stopped
        # reading rather than one with nothing to report
        found = sum(len(self.links(name)) for name in self.pages())

        self.assertGreater(found, len(self.pages()),
                           'the site is a set of pages that link to '
                           'nothing, or these are not being read')

    def test_every_internal_link_names_a_page_the_site_builds(self):
        # the build writes one .html for each .md under docs/, so a
        # target naming anything else is a 404 whichever way it is
        # written: .md as the pages link each other, or .html as a
        # couple of them do
        missing = []
        for name in self.pages():
            for target in self.links(name):
                page = target.split('#', 1)[0]
                if not page:
                    continue

                source = (page[:-len('.html')] + '.md'
                          if page.endswith('.html') else page)
                if not os.path.isfile(os.path.join(DOCS_DIR, source)):
                    missing.append('docs/%s links %s' % (name, target))

        self.assertEqual(missing, [],
                         'each of these names a page the site does not '
                         'build')

    def test_every_link_between_pages_is_one_the_build_rewrites(self):
        # the walk above reads a .md target as the .html the build wrote
        # for it, which is what jekyll-relative-links does - but its
        # LINK_REGEX reads the text in brackets with a pattern that
        # matches no newline, so a link whose text wraps onto a second
        # line is published with the .md it was written with. Those are
        # the one broken link nothing else here reports: the target is a
        # page the site builds, so the walk above passes, and the
        # published href is a .md the site does not serve. Writing the
        # whole of [text](page.md) on one line is what keeps it rewritten
        wrapped = []
        for name in self.pages():
            for link in re.finditer(r'\[([^\]]+)\]\(([^)\s]+\.md[^)\s]*)\)',
                                    self.body(name)):
                if '\n' in link.group(1):
                    wrapped.append('docs/%s links %s' % (name, link.group(2)))

        self.assertEqual(wrapped, [],
                         'the text of each of these wraps onto a second '
                         'line, so the build publishes the .md it was '
                         'written with rather than the .html it wrote')

    def test_no_page_gives_two_headings_the_same_anchor(self):
        # two headings reading the same way are one anchor each on the
        # page and one anchor between them in a link, and which of the
        # two a link reaches is then the build's choice rather than the
        # writer's
        doubled = []
        for name in self.pages():
            anchors = self.anchors(name)
            doubled += ['docs/%s: #%s' % (name, anchor) for anchor
                        in sorted(set(anchors)) if anchors.count(anchor) > 1]

        self.assertEqual(doubled, [],
                         'each of these is an anchor two headings of one '
                         'page both answer to')

    def test_every_anchor_names_a_heading_on_the_page_it_points_at(self):
        # the one kind of broken link a reader is left on the right page
        # for: the browser finds no such anchor, stays at the top, and
        # says nothing, so the paragraph the link was written for is the
        # one thing they do not reach
        astray = []
        for name in self.pages():
            for target in self.links(name):
                page, _, anchor = target.partition('#')
                if not anchor:
                    continue

                source = page or name
                if source.endswith('.html'):
                    source = source[:-len('.html')] + '.md'
                if not os.path.isfile(os.path.join(DOCS_DIR, source)):
                    # the check above names it, and reading a page that
                    # is not there would fail here as an error instead
                    continue

                if anchor not in self.anchors(source):
                    astray.append('docs/%s links %s' % (name, target))

        self.assertEqual(astray, [],
                         'each of these names an anchor its page carries '
                         'no heading for')


class TestHeadingAnchorReading(unittest.TestCase):
    # heading_anchor() is the one piece of the site's build this suite
    # has to do itself: the anchor a link points at is written by
    # kramdown's GFM parser, out of the heading's raw text, and the
    # check above is worth nothing if it reads a heading differently
    # from the build. Each of these is a shape the site's own pages
    # carry

    def test_a_plain_heading_is_its_words_in_lower_case(self):
        self.assertEqual(heading_anchor('Drawing Styles'), 'drawing-styles')

    def test_the_backticks_around_a_name_come_off(self):
        # the GFM parser reads the raw text of the heading, backticks
        # and all, and drops every character it does not keep
        self.assertEqual(heading_anchor('`cells` and `open`'),
                         'cells-and-open')

    def test_an_underscore_inside_a_name_stays(self):
        # the one place the two kramdown parsers disagree: the GFM
        # parser keeps it, which is also what GitHub's own rendering
        # does, so docs/analysis.md#dead_ends reads the same in both
        self.assertEqual(heading_anchor('`dead_ends`'), 'dead_ends')
        self.assertEqual(heading_anchor('Writing a File py_maze Will Load'),
                         'writing-a-file-py_maze-will-load')

    def test_punctuation_is_dropped_rather_than_hyphenated(self):
        self.assertEqual(heading_anchor("What a named pair costs?"),
                         'what-a-named-pair-costs')

    def test_a_run_of_spaces_is_a_run_of_hyphens(self):
        # whitespace is replaced one character at a time rather than
        # collapsed, so a heading written with two spaces answers to an
        # anchor with two hyphens and the check above says so
        self.assertEqual(heading_anchor('Two  spaces'), 'two--spaces')


class TestTheSiteUrlIsRecordedOnce(unittest.TestCase):
    # the site's address is written in three files - the build reads it
    # out of docs/_config.yml, the manifest publishes it to PyPI as the
    # Documentation URL, and the README links a reader to it - and
    # nothing is downstream of anything else, so the three can disagree
    # without any of them being wrong on its own. docs/_config.yml is
    # the record, being the one of the three the site is actually built
    # from, and the other two are read against it here. The suite is not
    # a fourth copy: it derives the address rather than writing it out

    def config(self):
        return read_project_file(SITE_CONFIG_PATH)

    def setting(self, name):
        # one top-level setting of the site's configuration
        #
        # Args:
        #     name: The key, as the file writes it
        #
        # Returns:
        #     str: Its value, stripped

        found = re.search(r'^%s:\s*(\S+)\s*$' % re.escape(name),
                          self.config(), re.MULTILINE)
        self.assertIsNotNone(found,
                             'docs/_config.yml sets no %s' % name)
        return found.group(1)

    def site_url(self):
        # the address the site is served at, as the build joins it
        #
        # Returns:
        #     str: The URL, ending in a slash the way a folder does

        return '%s%s/' % (self.setting('url').rstrip('/'),
                          self.setting('baseurl').rstrip('/'))

    def test_the_base_path_is_the_repository_the_site_is_built_from(self):
        # a project site is served from /<repo-name>/, so the base path
        # is not a choice: it follows the repository, and a rename that
        # left it behind would take every link on the site with it
        owner, _, repository = self.setting('repository').partition('/')

        self.assertTrue(owner, 'docs/_config.yml names no owner')
        self.assertEqual(self.setting('baseurl'), '/%s' % repository)

    def test_the_address_is_the_one_a_project_site_is_served_at(self):
        # GitHub publishes at <owner>.github.io, with the owner folded
        # to lower case, and a project site under the repository's name
        owner, _, repository = self.setting('repository').partition('/')

        self.assertEqual(
            self.site_url(),
            'https://%s.github.io/%s/' % (owner.lower(), repository))

    def test_the_manifest_publishes_the_address_the_site_is_built_at(self):
        # the Documentation URL is what PyPI sends a reader to, and a
        # stale one sends them to a 404 that nothing in this repository
        # would ever report
        manifest = read_project_file(MANIFEST_PATH)

        found = re.search(r'^Documentation = "([^"]+)"$', manifest,
                          re.MULTILINE)
        self.assertIsNotNone(found,
                             'the manifest publishes no Documentation URL')
        self.assertEqual(found.group(1), self.site_url())

    def test_the_readme_links_the_address_the_site_is_built_at(self):
        # the README is read on GitHub rather than on the site, so its
        # link is the one way in from the repository
        self.assertIn(self.site_url(), read_project_file(README_PATH),
                      'the README links no reader to the site at the '
                      'address the site is built at')


class TestTheContentsPanelIsOnTheLongerPages(unittest.TestCase):
    # a long page's sections are reachable from the side menu only as
    # the one entry naming the page, so past a certain length a reader
    # has nothing to find a section by but scrolling. The pages that get
    # their own contents say so in their front matter, which is read
    # against their length here: a page that grows past the length and
    # does not declare one fails rather than quietly going without

    def pages(self):
        # Returns:
        #     list: Every published page, in a settled order

        return sorted(published_pages())

    def declares_contents(self, name):
        # whether a page asks the layout for its own contents
        #
        # Args:
        #     name: The page's file name, without the folder
        #
        # Returns:
        #     bool: What its front matter says

        page = read_project_file(os.path.join(DOCS_DIR, name))

        return re.search(r'^toc:\s*true\s*$', page.split('---\n', 2)[1],
                         re.MULTILINE) is not None

    def length(self, name):
        # Returns:
        #     int: How many lines the page is written in

        return len(read_project_file(
            os.path.join(DOCS_DIR, name)).splitlines())

    def sections(self, name):
        # Returns:
        #     list: The page's own level 2 headings, which are what the
        #     panel is built out of

        body = strip_fenced_blocks(
            read_project_file(os.path.join(DOCS_DIR, name)))

        return re.findall(r'^##\s+(.+?)\s*$', body, re.MULTILINE)

    def test_every_page_past_the_length_declares_its_own_contents(self):
        missing = [name for name in self.pages()
                   if self.length(name) > SITE_TOC_MIN_LINES
                   and not self.declares_contents(name)]

        self.assertEqual(missing, [],
                         'each of these is over %d lines and asks for no '
                         'contents of its own' % SITE_TOC_MIN_LINES)

    def test_no_page_under_the_length_declares_one(self):
        # the other way round, so the declaration stays a reading of the
        # page rather than a habit: a short page with a panel beside it
        # has a panel longer than the page it indexes
        early = [name for name in self.pages()
                 if self.length(name) <= SITE_TOC_MIN_LINES
                 and self.declares_contents(name)]

        self.assertEqual(early, [],
                         'each of these is %d lines or fewer and asks for '
                         'contents of its own' % SITE_TOC_MIN_LINES)

    def test_every_page_that_declares_one_has_sections_to_list(self):
        # the script builds the panel out of the page's own level 2
        # headings and leaves it unbuilt where there are fewer than two
        # of them, so a page declaring one and carrying none would get
        # nothing and say nothing
        bare = [name for name in self.pages()
                if self.declares_contents(name)
                and len(self.sections(name)) < 2]

        self.assertEqual(bare, [],
                         'each of these asks for contents of its own and '
                         'has fewer than two sections to put in it')

    def test_some_page_declares_one(self):
        # a declaration nothing carries would pass both checks above in
        # silence, the site having quietly stopped offering the panel
        declaring = [name for name in self.pages()
                     if self.declares_contents(name)]

        self.assertTrue(declaring, 'no page of the site carries contents '
                                   'of its own')

    def headings(self, name):
        # Returns:
        #     list: Every heading the page writes, at any level, which
        #     is what "no heading in it at all" is read against

        body = strip_fenced_blocks(
            read_project_file(os.path.join(DOCS_DIR, name)))

        return re.findall(r'^#{1,6}\s+(.+?)\s*$', body, re.MULTILINE)

    def justification(self):
        # the comment SITE_TOC_MIN_LINES is written under, as one line
        #
        # Returns:
        #     str: Its lines joined with spaces, the # marks taken off

        written = []
        for line in reversed(read_project_file(SUITE_PATH).splitlines()):
            if written:
                if not line.startswith('#'):
                    break
                written.append(line.lstrip('#').strip())
            elif line.startswith('SITE_TOC_MIN_LINES ='):
                written.append('')

        return ' '.join(reversed(written)).strip()

    def test_the_number_is_justified_by_the_pages_either_side_of_it(self):
        # the comment over the number says how many pages stand over the
        # line, how many sections the least sectioned of them carries,
        # and which page is the longest under it at what length. All of
        # that was true of 200 when it was written, and the same turn
        # added docs/examples.md and falsified the second half in
        # silence: the longest page under the line became 190 lines
        # carrying three sections rather than 130 carrying none. Read
        # back here, so the next page added says so out loud
        written = self.justification()

        over = re.search(r'the (\d+) pages over it carry (\d+) sections '
                         r'apiece or more', written)
        self.assertIsNotNone(over,
                             'the comment over SITE_TOC_MIN_LINES does not '
                             'say what stands over the line')
        under = re.search(r'the longest page under it is `docs/([\w.]+)` at '
                          r'(\d+) lines with no heading in it at all',
                          written)
        self.assertIsNotNone(under,
                             'the comment over SITE_TOC_MIN_LINES names no '
                             'page as the longest under the line')

        above = [name for name in self.pages()
                 if self.length(name) > SITE_TOC_MIN_LINES]
        self.assertEqual(len(above), int(over.group(1)),
                         'the comment counts the pages over the line wrongly')
        self.assertEqual(min(len(self.sections(name)) for name in above),
                         int(over.group(2)),
                         'the least sectioned page over the line is not the '
                         'one the comment describes')

        longest = max((name for name in self.pages()
                       if self.length(name) <= SITE_TOC_MIN_LINES),
                      key=self.length)
        self.assertEqual(longest, under.group(1),
                         'the comment names the wrong page as the longest '
                         'under the line')
        self.assertEqual(self.length(longest), int(under.group(2)),
                         'docs/%s is not the length the comment says it is'
                         % longest)
        self.assertEqual(self.headings(longest), [],
                         'docs/%s carries headings and the comment says it '
                         'carries none' % longest)

    def test_the_layout_marks_the_pages_that_declare_one(self):
        # the front matter is read by the layout and the layout alone;
        # the script is handed a class rather than the page's own setting
        layout = read_project_file(SITE_LAYOUT_PATH)

        self.assertIn('{% if page.toc %} wants-toc{% endif %}', layout,
                      'the layout passes no page its own contents setting')


class TestTheSearchIndexIsBuiltFromThePages(unittest.TestCase):
    # the search reads an index of the pages rather than calling anybody
    # else's search service, which is what keeps the site's promise of no
    # dependency. The index is written at build time by
    # docs/_build/search_index.py, so what is read here is that the
    # script and the pages say the same thing, and that what it writes
    # stays small enough to be fetched on the first key a reader presses

    def script(self):
        return site_build_module('search_index')

    def index(self):
        # Returns:
        #     list: The index the script makes of the real pages

        return self.script().build_index(DOCS_DIR)

    def entry(self, name):
        # Returns:
        #     dict: One page's entry

        for entry in self.index():
            if entry['url'] == '%s.html' % name[:-len('.md')]:
                return entry

        self.fail('the index carries no entry for docs/%s' % name)

    def front_matter(self, name):
        # Returns:
        #     dict: The page's front matter, as the script reads it

        return self.script().read_front_matter(read_project_file(
            os.path.join(DOCS_DIR, name)))

    def headings(self, name):
        # the page's own level 2 and 3 headings, read with this file's
        # own fence reading rather than the script's. The script's is
        # deliberately the simpler of the two, so this is where the two
        # are held to the same answer: a page that puts a fence
        # somewhere the script reads wrongly fails here
        #
        # Args:
        #     name: The page's file name, without the folder
        #
        # Returns:
        #     list: The headings, in the order the page writes them

        body = strip_fenced_blocks(
            read_project_file(os.path.join(DOCS_DIR, name)))

        return [re.sub('`', '', text) for level, text
                in re.findall(r'^(#{1,6})\s+(.+?)\s*$', body, re.MULTILINE)
                if len(level) in self.script().INDEXED_LEVELS]

    def test_the_script_the_build_runs_is_there(self):
        self.assertTrue(
            os.path.isfile(os.path.join(SITE_BUILD_DIR, 'search_index.py')),
            'docs/_build/search_index.py is missing, and the Pages '
            'workflow runs it')

    def test_it_carries_one_entry_for_each_published_page(self):
        self.assertEqual(
            sorted(entry['url'] for entry in self.index()),
            sorted('%s.html' % name[:-len('.md')]
                   for name in published_pages()))

    def test_every_entry_names_the_page_by_its_own_title(self):
        # the result a reader is shown is the page's title, and a page
        # indexed under its file name is a page they do not recognise
        for name in sorted(published_pages()):
            with self.subTest(page=name):
                self.assertEqual(self.entry(name)['title'],
                                 self.front_matter(name)['title'])

    def test_every_entry_carries_the_summary_the_page_carries(self):
        for name in sorted(published_pages()):
            with self.subTest(page=name):
                self.assertEqual(self.entry(name)['summary'],
                                 self.front_matter(name).get('summary', ''))

    def test_every_entry_lists_the_sections_its_page_writes(self):
        for name in sorted(published_pages()):
            with self.subTest(page=name):
                self.assertEqual(
                    [section['text']
                     for section in self.entry(name)['sections']],
                    self.headings(name))

    def test_every_section_it_lists_lands_on_the_page_it_names(self):
        # the result links the page and the anchor together, so an
        # anchor the page carries no heading for leaves a reader at the
        # top of the page with nothing saying why
        for name in sorted(published_pages()):
            anchors = [heading_anchor(heading) for heading
                       in re.findall(r'^#{1,6}\s+(.+?)\s*$',
                                     strip_fenced_blocks(read_project_file(
                                         os.path.join(DOCS_DIR, name))),
                                     re.MULTILINE)]
            for section in self.entry(name)['sections']:
                with self.subTest(page=name, section=section['text']):
                    self.assertIn(section['anchor'], anchors)

    def test_no_page_is_indexed_with_nothing_to_find_it_by(self):
        # a page with no summary and no section of its own is findable
        # by its title alone, which is already in the side menu
        for entry in self.index():
            with self.subTest(page=entry['url']):
                self.assertTrue(entry['summary'] or entry['sections'],
                                '%s is indexed by its title alone'
                                % entry['url'])

    def test_what_it_writes_is_small_enough_to_fetch_on_a_keypress(self):
        # the index is read on the first thing a reader types, so its
        # size is part of whether the search answers at all. Indexing
        # the prose under the headings rather than the headings is what
        # would break this: the pages are 180KB of Markdown between
        # them, and the headings and summaries are under 10KB
        folder = tempfile.mkdtemp()
        try:
            written = os.path.join(folder, 'search-index.json')
            # it reports what it wrote, which belongs in the workflow's
            # log rather than in the middle of a test run
            with contextlib.redirect_stdout(io.StringIO()):
                self.script().main(['--docs', DOCS_DIR, '--out', written])

            self.assertLessEqual(os.path.getsize(written),
                                 SITE_SEARCH_INDEX_MAX_BYTES)
            with open(written, encoding='utf-8') as handle:
                self.assertEqual(json.load(handle), self.index())
        finally:
            shutil.rmtree(folder)

    def test_the_workflow_writes_it_before_it_builds_the_pages(self):
        # Jekyll copies the index out of docs/ as a static file, so a
        # step that ran after the build would write it into a folder
        # nothing publishes
        workflow = read_project_file(PAGES_WORKFLOW_PATH)

        self.assertIn('docs/_build/search_index.py', workflow,
                      'the Pages workflow never writes the search index')
        self.assertLess(workflow.index('docs/_build/search_index.py'),
                        workflow.index('actions/jekyll-build-pages'),
                        'the search index is written after the build that '
                        'would have published it')

    def test_the_layout_points_the_script_at_it_through_the_base_url(self):
        # the index sits at the site's root, and a project site's root is
        # /<repo>/ rather than the host's
        layout = read_project_file(SITE_LAYOUT_PATH)

        self.assertRegex(
            layout,
            r"data-index=\"\{\{ '/search-index\.json' \| relative_url \}\}\"")

    def test_the_repository_carries_no_copy_of_it(self):
        # a committed index is a copy that falls behind the pages, and
        # the whole reason it is generated at build time is that nothing
        # would report the drift
        self.assertTrue(gitignore_ignores('docs/search-index.json'),
                        '.gitignore no longer leaves the generated search '
                        'index out of the repository')


class TestTheAnchorAHeadingAnswersTo(unittest.TestCase):
    # heading_anchor() is the one reading of where a heading is, and
    # everything that aims at one goes through it: the links between
    # pages, the entries in a contents panel, the search results, and
    # the walk in TestEveryLinkOnTheSiteLands that reads the links
    # against the headings. That last one is both sides of its own
    # check, so what the function reads is held here against written-out
    # answers rather than against the function

    def anchor(self, heading):
        return heading_anchor(heading)

    def test_it_keeps_a_letter_outside_ascii(self):
        # the pattern kept ASCII alone until 1.0.0a32, so every letter
        # past it was dropped from the anchor while the build kept it:
        # kramdown's rule drops what is not a word character, and a
        # word character there is any Unicode letter. No page carries
        # such a heading, so nothing was broken - but the moment one
        # did, its entry in the index and every link to it would have
        # landed on the page top, and the suite could not have said so
        self.assertEqual(self.anchor('Café au lait'), 'café-au-lait')
        self.assertEqual(self.anchor('Naïve carving'), 'naïve-carving')
        self.assertEqual(self.anchor('Grüße'), 'grüße')
        self.assertEqual(self.anchor('Ελλάδα'), 'ελλάδα')

    def test_it_drops_what_is_not_a_word_character(self):
        # the punctuation the pages do write in a heading, which is
        # what the anchors on the published site are already built from
        self.assertEqual(self.anchor('Option 1: Install with pip (recommended)'),
                         'option-1-install-with-pip-recommended')
        self.assertEqual(self.anchor('`cells` and `open`'), 'cells-and-open')
        self.assertEqual(self.anchor('Keys, in play'), 'keys-in-play')
        self.assertEqual(self.anchor('1. Get it'), '1-get-it')

    def test_it_keeps_the_hyphen_and_the_underscore(self):
        # both are word characters to kramdown - the underscore outright
        # and the hyphen by being named beside them - so a heading
        # naming an option or an attribute anchors as it is written
        self.assertEqual(self.anchor('The Ragged-Line Rule'),
                         'the-ragged-line-rule')
        self.assertEqual(self.anchor('`dead_ends`'), 'dead_ends')

    def test_only_a_space_and_a_tab_become_a_hyphen(self):
        # kramdown folds those two and drops every other whitespace
        # character, the non-breaking space included, so a heading
        # written with one anchors without it rather than with a hyphen
        # standing where it was
        self.assertEqual(self.anchor('two\twords'), 'two-words')
        self.assertEqual(self.anchor('two\xa0words'), 'twowords')

    def test_its_docstring_says_what_is_kept_rather_than_claiming_parity(self):
        # the docstring said the reading "is GitHub's own reading of a
        # heading too", which is what made the ASCII-only pattern easy
        # to trust. Python's word class and Ruby's part company on a
        # bare combining mark, so the parity it claimed is not there to
        # claim and the characters are named instead
        written = site_build_module('search_index').heading_anchor.__doc__

        self.assertIn('combining mark', written,
                      'the docstring does not say where this reading and '
                      'the build part company')
        self.assertNotIn("GitHub's own reading", written,
                         'the docstring still claims a parity it does not '
                         'have')


class TestTheBuiltAnchorsAreHeldToThePages(unittest.TestCase):
    # the one reader that can disagree with heading_anchor() is the
    # build, kramdown being what writes the ids a browser resolves. It
    # is not reachable from here - there is no Ruby in this suite and
    # the pages are built on a runner - so the question is asked where
    # the build happens: docs/_build/check_anchors.py reads the built
    # site against the anchors the pages are linked by, and the Pages
    # workflow runs it between the build and the upload

    def script(self):
        return site_build_module('check_anchors')

    def built(self, anchors):
        # a page as the build would have written it, carrying one
        # heading for each id
        #
        # Args:
        #     anchors: The ids to give them
        #
        # Returns:
        #     str: The page, as one string

        return '<html><body>%s</body></html>' % ''.join(
            '<h2 id="%s">a heading</h2>' % anchor for anchor in anchors)

    def test_the_script_the_workflow_runs_is_there(self):
        self.assertTrue(
            os.path.isfile(os.path.join(SITE_BUILD_DIR, 'check_anchors.py')),
            'docs/_build/check_anchors.py is missing, and the Pages '
            'workflow runs it')

    def test_the_workflow_asks_it_after_the_build_and_before_the_upload(self):
        # before the build there is nothing to read, and after the
        # upload the artifact is already away
        workflow = read_project_file(PAGES_WORKFLOW_PATH)

        self.assertIn('docs/_build/check_anchors.py', workflow,
                      'the Pages workflow never reads the built anchors')
        self.assertLess(workflow.index('actions/jekyll-build-pages'),
                        workflow.index('docs/_build/check_anchors.py'),
                        'the anchors are read before the build that writes '
                        'them')
        self.assertLess(workflow.index('docs/_build/check_anchors.py'),
                        workflow.index('actions/upload-pages-artifact'),
                        'the anchors are read after the artifact has gone '
                        'up, so a disagreement stops nothing')

    def test_it_reads_the_id_the_build_gives_every_heading_level(self):
        # the index sends a reader to a level 2 or 3 heading, so
        # page_headings() reads those two by default. A link or a
        # contents entry can be aimed at any level the build gives an
        # id, which is all of them
        wanted = self.script().wanted_anchors(
            '## Two\n\n### Three\n\n#### Four\n\n##### Five\n')

        self.assertEqual(wanted, {'two', 'three', 'four', 'five'})

    def test_it_reads_no_heading_inside_a_fence(self):
        # the pages show save files whose first line is a comment, and
        # a comment opens with the character a heading does
        wanted = self.script().wanted_anchors(
            '## Real\n\n```\n## Not a heading\n```\n')

        self.assertEqual(wanted, {'real'})

    def test_it_reads_the_ids_the_built_page_carries(self):
        published = self.script().published_anchors(
            '<h1 class="page-title">No id</h1>'
            '<h2 id="one">One</h2><h3 id="two">Two</h3>')

        self.assertEqual(published, {'one', 'two'})

    def test_it_says_nothing_where_the_two_agree(self):
        page = '## Quest Mode\n\n### Saving a Quest\n'

        self.assertEqual(
            self.script().page_complaints(
                'modes.md', page,
                self.built(['quest-mode', 'saving-a-quest'])),
            [])

    def test_it_names_an_anchor_the_build_did_not_publish(self):
        # the failure this exists for: a heading the pages link and the
        # build gave another id, which lands a reader at the page top
        complaints = self.script().page_complaints(
            'modes.md', '## Café au lait\n',
            self.built(['caf-au-lait']))

        self.assertEqual(len(complaints), 2)
        self.assertIn('the pages link #café-au-lait', complaints[0])
        self.assertIn('the build published #caf-au-lait', complaints[1])

    def test_it_names_a_page_the_build_wrote_nothing_for(self):
        folder = tempfile.mkdtemp()
        try:
            self.assertEqual(
                self.script().site_complaints(DOCS_DIR, folder),
                ['%s: the build wrote no %s.html' % (name, name[:-len('.md')])
                 for name in sorted(published_pages())])
        finally:
            shutil.rmtree(folder)

    def test_it_agrees_with_the_pages_this_repository_carries(self):
        # the plumbing, end to end, against a site standing in for the
        # build: every page of it carries exactly the ids the pages are
        # linked by, which is what the workflow is asking the real
        # build for
        folder = tempfile.mkdtemp()
        try:
            for name in sorted(published_pages()):
                page = read_project_file(os.path.join(DOCS_DIR, name))
                with open(os.path.join(folder,
                                       '%s.html' % name[:-len('.md')]),
                          'w', encoding='utf-8', newline='\n') as handle:
                    handle.write(self.built(
                        sorted(self.script().wanted_anchors(page))))

            self.assertEqual(
                self.script().site_complaints(DOCS_DIR, folder), [])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    self.script().main(['--docs', DOCS_DIR,
                                        '--site', folder]), 0)
        finally:
            shutil.rmtree(folder)


class TestTheSiteScript(unittest.TestCase):
    # docs/assets/js/site.js is the one script the site runs, and its
    # own first comment is the promise it is held to: nothing in it is
    # needed to read a page. Four of the things it does add a control,
    # and a control the stylesheet does not dress is a control drawn in
    # the browser's own default against the site's ink

    def script(self):
        return read_project_file(SITE_SCRIPT_PATH)

    def stylesheet(self):
        return read_project_file(SITE_CSS_PATH)

    def rule(self, selector):
        # the declarations of one rule of the stylesheet, as text. The
        # selector is matched as its own entry in the rule's list
        # rather than as a substring, so a rule written for three
        # heading levels at once is reached by any one of them and a
        # rule for .header is not answered for by .header-end
        #
        # Args:
        #     selector: The selector, exactly as it is written
        #
        # Returns:
        #     str: What is between that rule's braces. The first such
        #     rule in the file, so a top-level one answers ahead of a
        #     copy inside an at-rule block

        stylesheet = re.sub(r'/\*.*?\*/', '', self.stylesheet(),
                            flags=re.DOTALL)
        for selectors, declarations in re.findall(r'([^{}]*)\{([^{}]*)\}',
                                                  stylesheet):
            if selector in [one.strip() for one in selectors.split(',')]:
                return declarations

        self.fail('the stylesheet has no %s rule' % selector)

    def pixels(self, length):
        # a CSS length written with the stylesheet's own tokens, as a
        # number of pixels. The lengths read here are sums of pixel
        # lengths, which is all this resolves: anything else is
        # reported rather than guessed at, so a token that stops being
        # a length fails here instead of being read as zero
        #
        # Args:
        #     length: The length, as the stylesheet writes it
        #
        # Returns:
        #     float: What it comes to in pixels

        stylesheet = self.stylesheet()
        while 'var(' in length:
            found = re.search(r'var\((--[\w-]+)\)', length)
            value = re.search(r'^\s*%s:\s*([^;]+);'
                              % re.escape(found.group(1)), stylesheet,
                              re.MULTILINE)
            self.assertIsNotNone(value, 'the stylesheet sets no %s'
                                 % found.group(1))
            length = length.replace(found.group(0), value.group(1).strip())

        total = 0
        inside = re.sub(r'^calc\((.*)\)$', r'\1', length.strip())
        for term in inside.split('+'):
            found = re.fullmatch(r'(\d+(?:\.\d+)?)px', term.strip())
            self.assertIsNotNone(found, '%s is not a sum of pixel lengths'
                                 % length)
            total += float(found.group(1))

        return total

    def test_the_script_is_where_the_layout_loads_it_from(self):
        self.assertTrue(os.path.isfile(SITE_SCRIPT_PATH),
                        'docs/assets/js/site.js is missing')
        self.assertIn("'/assets/js/site.js' | relative_url",
                      read_project_file(SITE_LAYOUT_PATH))

    def test_every_class_it_builds_is_one_the_stylesheet_dresses(self):
        # a control the script appends and the stylesheet says nothing
        # about is drawn as the browser draws a bare button or link, on
        # a page whose every other value comes from DESIGN_LANGUAGE.md
        script, stylesheet = self.script(), self.stylesheet()

        for name in ('heading-link', 'page-toc', 'page-toc-summary',
                     'page-toc-list', 'code-block', 'copy-button',
                     'search-result', 'search-result-section'):
            with self.subTest(control=name):
                self.assertIn("'%s'" % name, script,
                              'the script builds no %s' % name)
                self.assertIn('.%s' % name, stylesheet,
                              '.%s is built and never dressed' % name)

    def test_every_class_the_layout_ships_is_dressed_and_reached(self):
        # the search is the other way round from the four controls
        # above: the field is in the page, hidden, and the script
        # reveals it and reads it. A class the layout writes and the
        # script never finds is a field nothing answers
        script, stylesheet = self.script(), self.stylesheet()
        layout = read_project_file(SITE_LAYOUT_PATH)

        for name in ('search', 'search-label', 'search-input',
                     'search-status', 'search-results'):
            with self.subTest(control=name):
                self.assertIn('class="%s"' % name, layout,
                              'the layout ships no %s' % name)
                self.assertIn('.%s' % name, stylesheet,
                              '.%s is shipped and never dressed' % name)

        for name in ('search-input', 'search-status', 'search-results'):
            with self.subTest(control=name):
                self.assertIn(".%s'" % name, script,
                              'the script never reaches .%s' % name)

    def test_the_heading_anchor_is_added_rather_than_shipped(self):
        # the build gives every heading an id of its own, so the
        # paragraph is linkable with the script left out; what the
        # script adds is the way to see what the id is
        script = self.script()

        self.assertIn("querySelectorAll('h2[id], h3[id], h4[id]')", script)
        self.assertNotIn('heading-link',
                         read_project_file(SITE_LAYOUT_PATH),
                         'the layout ships an anchor the script also adds')

    def test_it_anchors_every_heading_level_the_pages_write(self):
        # the anchor is added to the levels the script names, and a page
        # written a level deeper than any of them would carry a heading
        # with an id and no way for a reader to find out what it is. The
        # pages write level 2 and level 3; level 4 is named ahead of
        # being used, and this is what reports a fifth
        script = self.script()

        anchored = {int(level) for level
                    in re.findall(r"h(\d)\[id\]", script)}
        self.assertTrue(anchored, 'the script anchors no heading')

        for name in sorted(published_pages()):
            body = strip_fenced_blocks(
                read_project_file(os.path.join(DOCS_DIR, name)))
            for level, heading in re.findall(r'^(#{2,6})\s+(.+?)\s*$',
                                             body, re.MULTILINE):
                with self.subTest(page=name, heading=heading):
                    self.assertIn(len(level), anchored,
                                  'docs/%s writes a level %d heading and '
                                  'the script anchors no such level'
                                  % (name, len(level)))

    def test_the_contents_panel_is_built_from_the_pages_own_sections(self):
        # level 2 headings and no deeper: a panel listing every
        # subheading of a long page is a second page beside the first
        script = self.script()

        self.assertIn('wants-toc', script,
                      'the script builds the panel for every page rather '
                      'than the ones the layout marked')
        self.assertIn("querySelectorAll('h2[id]')", script)

    def test_the_panel_folds_at_the_width_the_stylesheet_moves_it(self):
        # the script opens the panel where it stands beside the text and
        # folds it where it sits above it, and the stylesheet is what
        # puts it in either place. Two widths that drift apart leave the
        # panel folded shut in the column it was given, or open and
        # unfoldable above the text
        found = re.search(r"WIDE_SCREEN = '\(min-width: (\d+px)\)'",
                          self.script())
        self.assertIsNotNone(found,
                             'the script names no width for the panel')

        self.assertIn('@media (min-width: %s)' % found.group(1),
                      self.stylesheet(),
                      'the stylesheet moves the panel at no width, or at '
                      'another one than the script folds it at')

    def test_the_copy_control_reads_the_block_it_was_built_for(self):
        # the text copied is the block's own, so a page showing a maze
        # copies the maze and a page showing a command copies the
        # command, rather than both copying whatever was found first
        script = self.script()

        self.assertIn("querySelectorAll('pre')", script)
        self.assertIn('block.textContent', script)

    def test_the_search_field_ships_hidden_and_the_script_reveals_it(self):
        # with no script there is no index to read, so a field that took
        # a query and answered nothing would be worse than no field
        self.assertIn('class="search" role="search" hidden',
                      read_project_file(SITE_LAYOUT_PATH))
        self.assertIn('search.hidden = false', self.script())

    def test_the_field_is_revealed_only_once_the_index_is_in_hand(self):
        # the reveal sat at the top of the search block, which is
        # before anything is fetched: the form was offered, took a
        # query and answered "The search index could not be read." with
        # the index route 404ing. It waits on the fetch now, so an
        # index that cannot be read leaves the form hidden - the same
        # answer, given before the reader asks rather than after
        script = self.script()

        self.assertEqual(script.count('search.hidden = false'), 1,
                         'the field is revealed in more than one place')
        revealed = script.index('search.hidden = false')

        self.assertLess(script.index('window.fetch(indexUrl.href)'),
                        revealed,
                        'the field is revealed before the index is asked '
                        'for')
        self.assertLess(script.index('index = read;'), revealed,
                        'the field is revealed before the index is in '
                        'hand')
        self.assertLess(revealed, script.index('.catch('),
                        'the field is revealed where the fetch failed')
        self.assertNotIn("addEventListener('focus'", script,
                         'the index is still read on the first focus of a '
                         'field that is hidden until it has been read')

    def test_the_drawer_closes_behind_a_search_result_as_well(self):
        # a search result is a link inside the drawer too, and the only
        # one whose target can be the page already being read: nothing
        # reloads then, so the drawer and its veil stayed over the
        # section the reader had just been sent to. The selector is
        # held to the class the script gives a result rather than read
        # for its text, a selector naming a class nothing wears being
        # exactly what a reading of the file would pass
        script = self.script()

        closes = re.search(r"event\.target\.closest\('([^']*)'\)", script)
        self.assertIsNotNone(closes,
                             'the script closes the drawer behind no link')
        behind = {name.strip() for name in closes.group(1).split(',')}

        built = re.search(
            r"link\.className = '([\w-]+)';\n\s*link\.href = new URL\(",
            script)
        self.assertIsNotNone(built,
                             'the script builds no link for a result')

        self.assertIn('.%s' % built.group(1), behind,
                      'a result is a link in the drawer and the drawer '
                      'stays open behind it')
        self.assertIn('.menu-link', behind,
                      'the drawer stays open behind its own links')

    def test_a_heading_a_reader_is_sent_to_clears_the_fixed_header(self):
        # the header is fixed, so a heading the browser scrolls to the
        # top of the viewport is put under it: at 1280px the h2 is 40px
        # tall against a bar whose bottom edge is at 59px, so the
        # heading went under it whole and 19px of the paragraph with
        # it. The offset is on the targets rather than on any one route
        # to them, there being four - the anchor the script appends, an
        # entry in the contents panel, a search result, and a fragment
        # pasted into a fresh tab
        self.assertIn('position: fixed', self.rule('.header'),
                      'the header no longer stands over the page, and '
                      'the offset below is for a bar that has gone')

        bar = (self.pixels('var(--header-height)')
               + self.pixels('var(--accent-bar)'))
        for level in sorted(int(found) for found
                            in re.findall(r"h(\d)\[id\]", self.script())):
            with self.subTest(level=level):
                offset = re.search(
                    r'scroll-margin-top:\s*([^;]+);',
                    self.rule('.page h%d[id]' % level))
                self.assertIsNotNone(
                    offset,
                    'a level %d heading is anchored and carries no scroll '
                    'offset, so following the anchor lands under the '
                    'header' % level)
                self.assertGreaterEqual(
                    self.pixels(offset.group(1)), bar,
                    'the offset for a level %d heading is shorter than the '
                    'header that covers it' % level)

    def test_the_search_reads_the_index_this_site_publishes(self):
        # the promise is no dependency and no call to anybody else's
        # server, so the one address it fetches is the one the layout
        # wrote out of the site's own base URL
        script = self.script()

        self.assertIn("search.getAttribute('data-index')", script)
        for elsewhere in ('http://', 'https://'):
            self.assertNotIn(elsewhere, script,
                             'the script reaches a second server')


class TestWorkedExamples(MainRunner, unittest.TestCase):
    # docs/examples.md is three whole jobs rather than three options,
    # and it says every one of them is run here as it is written. That
    # claim is the reason to trust a page a reader is about to type out,
    # so the scripts on it are executed rather than read: the maze goes
    # through the pipeline the page shows, the drawn picture is drawn by
    # the page's own script, and the document is the page's own bytes

    # the sections the class runs, one example apiece, so a fourth
    # example added to the page and run by nothing is reported rather
    # than trusted on the page's word
    EXAMPLES = ('## A Maze Piped Through Another Tool',
                '## A Maze Drawn by a Script and Played by py_maze',
                '## A Maze Read Out of a Document')

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def page(self):
        self.assertTrue(os.path.isfile(EXAMPLES_PATH),
                        'docs/examples.md is missing')

        return read_project_file(EXAMPLES_PATH)

    def section(self, heading):
        # one example, from its heading to the next one
        #
        # Args:
        #     heading: The level 2 heading, as the page writes it
        #
        # Returns:
        #     str: The section, the heading included

        page = self.page()
        start = page.find(heading + '\n')
        self.assertNotEqual(start, -1,
                            'docs/examples.md has no %s section' % heading)

        ended = page.find('\n## ', start + 1)

        return page[start:] if ended == -1 else page[start:ended]

    def fenced(self, section, pattern):
        # the fenced block the page writes under a label
        #
        # Args:
        #     section: The section to read
        #     pattern: What the label looks like, as a pattern
        #
        # Returns:
        #     str: The block, without the fences round it

        found = re.search(r'%s\n\n```[a-z]*\n(.*?)```' % pattern, section,
                          re.DOTALL)
        self.assertIsNotNone(found,
                             'the section shows no block under %s'
                             % pattern)

        return found.group(1)

    def named_file(self, section, name):
        # Returns:
        #     str: What the page says is in the file of that name

        return self.fenced(section, r'\*\*`%s`:\*\*' % re.escape(name))

    def shown_output(self, section):
        # Returns:
        #     str: What the page says the example prints

        return self.fenced(section, r'\*\*Output:\*\*')

    def commands(self, section):
        # Returns:
        #     list: Every shell command the section shows, in order

        found = re.findall(r'```bash\n(.*?)\n```', section, re.DOTALL)
        self.assertTrue(found, 'the section shows no command')

        return found

    def arguments(self, command, among):
        # the py_maze arguments of one of the page's commands, with the
        # file it names rewritten to the one this run wrote
        #
        # Args:
        #     command: The command line, as the page writes it
        #     among: The files this run wrote, by the name the page
        #         gives each
        #
        # Returns:
        #     list: The arguments, ready for run_main

        parts = [part.strip("'") for part in command.split()[3:]]

        return [among.get(part, part) for part in parts]

    def wrote(self, name, text):
        # one of the page's files, on disk for this run
        #
        # Args:
        #     name: The name the page gives it
        #     text: What the page says is in it
        #
        # Returns:
        #     str: The path it was written to

        path = os.path.join(self.directory.name, name)
        with open(path, 'w', encoding='utf-8', newline='\n') as handle:
            handle.write(text)

        return path

    def ran(self, code, fed=''):
        # one of the page's scripts, run as it is written
        #
        # Args:
        #     code: The script, as the page shows it
        #     fed: What it reads on standard input
        #
        # Returns:
        #     str: What it printed

        printed = io.StringIO()
        with mock.patch.object(sys, 'stdin', io.StringIO(fed)), \
                contextlib.redirect_stdout(printed):
            exec(compile(code, EXAMPLES_PATH, 'exec'), {})

        return printed.getvalue()

    def test_every_example_the_page_shows_is_run_here(self):
        # the page says every one of them is run by this suite, and an
        # example added to the page and to no test leaves that sentence
        # false about the one example a reader happened to pick
        self.assertEqual(re.findall(r'(?m)^## .+$', self.page()),
                         list(self.EXAMPLES))

    def test_the_page_says_its_examples_are_run(self):
        # the claim itself, which is what makes the page worth typing
        # out. Without it the three tests below are checking prose
        # nobody was promised anything about
        self.assertIn('run by the test suite as it is written here',
                      self.page())

    def test_the_piped_example_prints_what_the_page_shows(self):
        # the pipe is the one part that is not run as written: there is
        # no shell here, so the two halves are run and joined the way a
        # shell would join them
        section = self.section(self.EXAMPLES[0])
        command = self.commands(section)[0]
        left, _, right = command.partition(' | ')

        self.assertEqual(right, 'python report.py',
                         'the page pipes into something other than the '
                         'script it shows')

        document, _ = self.run_main(left.split()[3:])

        self.assertEqual(
            self.ran(self.named_file(section, 'report.py'), document),
            self.shown_output(section))

    def test_the_drawn_example_draws_the_picture_the_page_shows(self):
        # the script is run rather than read, so a page showing a
        # picture its own script no longer draws fails here
        section = self.section(self.EXAMPLES[1])

        self.assertEqual(self.ran(self.named_file(section, 'draw.py')),
                         self.named_file(section, 'comb.txt'))

    def test_the_drawn_example_loads_as_the_page_shows(self):
        # and then the picture the script drew is the picture py_maze is
        # handed, rather than the one the page happens to show beside it
        section = self.section(self.EXAMPLES[1])
        drawn = self.ran(self.named_file(section, 'draw.py'))
        argv = self.arguments(
            self.commands(section)[1],
            {'comb.txt': self.wrote('comb.txt', drawn)})

        output, _ = self.run_main(argv)

        self.assertEqual(output, self.shown_output(section))

    def test_the_document_the_page_shows_is_a_document(self):
        # a document shown with a comma out of place is a document a
        # reader copies and py_maze turns down, and the run below would
        # fail saying only that the file was not a maze
        section = self.section(self.EXAMPLES[2])

        json.loads(self.named_file(section, 'hand.json'))

    def test_the_document_example_plays_as_the_page_shows(self):
        section = self.section(self.EXAMPLES[2])
        argv = self.arguments(
            self.commands(section)[0],
            {'hand.json': self.wrote('hand.json',
                                     self.named_file(section, 'hand.json'))})

        output, _ = self.run_main(argv)

        self.assertEqual(output, self.shown_output(section))

    def test_every_example_fixes_the_maze_it_shows(self):
        # a maze that was not pinned draws differently on every run, so
        # an example showing one is an example nobody can follow. The
        # two loaded mazes are pinned by the file they read; the carved
        # one is pinned by its seed
        page = self.page()

        for heading in self.EXAMPLES:
            section = self.section(heading)
            with self.subTest(example=heading):
                self.assertTrue(
                    any('--seed' in command or '--load' in command
                        for command in self.commands(section)),
                    'this example neither seeds a maze nor loads one')

        self.assertIn('each fixes the maze with', page,
                      'the page no longer says the output is reproducible')


class TestTheMazePicturesAreDrawnFromThePage(MainRunner, unittest.TestCase):
    # two of the styles docs/options.md shows are drawn as pictures
    # rather than as characters, those two being made of the characters a
    # browser reads worst. The pictures are generated and committed, so
    # what is read here is the whole chain: the command on the page, the
    # maze py_maze prints for it, and the file the repository carries

    def tool(self):
        return site_build_module('maze_images')

    def page(self):
        return read_project_file(OPTIONS_PATH)

    def pictured(self):
        # every maze the page shows as a picture, with the command whose
        # output it draws. The page is what says which those are: the
        # command above a figure is the one the figure draws, so there
        # is no second list of them to keep in step
        #
        # Returns:
        #     list: One (source, command, figure) for each, in the order
        #     the page writes them

        page = self.page()

        found = []
        for figure in re.finditer(r'<figure class="maze-figure">.*?</figure>',
                                  page, re.DOTALL):
            source = re.search(r'src="([^"]+)"', figure.group(0))
            self.assertIsNotNone(source, 'a figure draws nothing')

            commands = re.findall(r'```bash\n(.*?)\n```',
                                  page[:figure.start()], re.DOTALL)
            self.assertTrue(commands,
                            'the figure drawing %s stands under no command'
                            % source.group(1))

            found.append((source.group(1), commands[-1], figure.group(0)))

        self.assertTrue(found, 'the page shows no maze as a picture')
        return found

    def filled(self, picture):
        # which cells of the maze a picture inks, read back out of the
        # SVG rather than taken from what was drawn
        #
        # Args:
        #     picture: The whole of the SVG document
        #
        # Returns:
        #     set: The (x, y) cells any part of the drawing falls in
        #
        # Raises:
        #     AssertionError: The picture draws nothing

        cell = self.tool().CELL
        rectangles = re.findall(r'M(\d+) (\d+)h(\d+)v(\d+)h-\d+z', picture)
        self.assertTrue(rectangles, 'the picture draws nothing')

        cells = set()
        for left, top, width, height in rectangles:
            left, top = int(left), int(top)
            for x in range(left, left + int(width)):
                for y in range(top, top + int(height)):
                    cells.add((x // cell, y // cell))

        return cells

    def walls(self, command):
        # Returns:
        #     set: The (x, y) cells py_maze draws a wall in

        output, _ = self.run_main(command.split()[3:])
        rows = self.tool().read_picture(output)

        return {(x, y) for y, row in enumerate(rows)
                for x, character in enumerate(row) if character != ' '}

    def test_the_tool_that_draws_them_is_there(self):
        self.assertTrue(
            os.path.isfile(os.path.join(SITE_BUILD_DIR, 'maze_images.py')),
            'docs/_build/maze_images.py is missing, and the pictures the '
            'site carries are generated by it')

    def test_every_picture_is_what_the_tool_draws_from_its_command(self):
        # the committed file against the file the tool writes now, so a
        # page whose command changed and whose picture did not fails
        # rather than showing a maze the command no longer prints
        for source, command, _ in self.pictured():
            with self.subTest(picture=source):
                output, _ = self.run_main(command.split()[3:])
                drawn = self.tool().draw(self.tool().read_picture(output))

                self.assertEqual(
                    read_project_file(os.path.join(DOCS_DIR, source)), drawn,
                    '%s is not what %s draws now' % (source, command))

    def test_every_picture_inks_the_walls_and_nothing_else(self):
        # the comparison above would pass on two files that are wrong in
        # the same way, the tool having written both. This is the
        # independent reading: the drawing is taken apart again and held
        # against the maze py_maze printed
        for source, command, _ in self.pictured():
            with self.subTest(picture=source):
                self.assertEqual(
                    self.filled(read_project_file(
                        os.path.join(DOCS_DIR, source))),
                    self.walls(command))

    def test_every_picture_carries_the_text_a_reader_cannot_see(self):
        # a picture is what a sighted reader is shown instead of the
        # characters, so the alt text is the whole of what everybody
        # else is shown
        for source, _, figure in self.pictured():
            with self.subTest(picture=source):
                alt = re.search(r'alt="([^"]+)"', figure, re.DOTALL)
                self.assertIsNotNone(alt, '%s carries no alt text' % source)
                self.assertGreater(len(alt.group(1)), 40,
                                   '%s is described in a few words' % source)
                self.assertIn('<figcaption>', figure,
                              '%s is shown with nothing saying why it is a '
                              'picture' % source)

    def test_the_characters_are_still_on_the_page_beside_each(self):
        # the picture replaces the characters for a reader looking at
        # them; it does not take them off the page. They stay folded
        # under each one, which is what a screen reader reaches and what
        # a reader copies
        page = self.page()

        folded = re.findall(
            r'<details class="maze-text">\n<summary>(.*?)</summary>\n'
            r'<pre><code>start\n(.*?)end\n</code></pre>\n</details>',
            page, re.DOTALL)

        self.assertEqual(len(folded), len(self.pictured()),
                         'a picture on the page has no characters under it')
        for summary, maze in folded:
            with self.subTest(summary=summary):
                self.assertTrue(summary.strip(), 'the fold says nothing')
                self.assertTrue(maze.strip(), 'the fold holds no maze')

    def test_the_style_whose_characters_read_well_is_not_pictured(self):
        # the pictures are for the characters a browser reads badly, and
        # the asterisk is not one of them: a picture of it would be a
        # third rendering of something that already reads correctly
        drawn = {command for _, command, _ in self.pictured()}

        self.assertNotIn(
            'python -m py_maze -d easy --seed 2024 -q --style ascii', drawn,
            'the ascii style is shown as a picture, and its characters '
            'read on a page as they do in a terminal')

    def test_every_shape_the_tool_knows_is_a_wall_some_style_draws(self):
        # a shape for a character no style draws is a shape nothing ever
        # uses, and a wall character with no shape is a page that cannot
        # be pictured - so the two lists are held together
        walls = {style.wall for style in py_maze.STYLES.values()}

        for character in sorted(self.tool().SHAPES):
            with self.subTest(character='U+%04X' % ord(character)):
                self.assertIn(character, walls,
                              'no style draws its wall with this')

    def test_it_refuses_a_character_it_knows_no_shape_for(self):
        # a picture carrying a marker over the maze - a player, a
        # pickup, a solution - would have the marker drawn as a wall,
        # which is a picture of a maze that is not the maze
        with self.assertRaises(ValueError) as caught:
            self.tool().draw(['\u2588o\u2588'])

        self.assertIn('U+006F', str(caught.exception))

    def test_it_refuses_a_picture_with_no_maze_in_it(self):
        with self.assertRaises(ValueError):
            self.tool().draw(self.tool().read_picture('start\nend\n'))

    def test_every_picture_the_site_carries_is_one_a_page_draws(self):
        # a file left in the folder and drawn by nothing is a picture
        # the site publishes and no reader ever sees
        drawn = {os.path.basename(source)
                 for source, _, _ in self.pictured()}

        self.assertTrue(os.path.isdir(SITE_MAZES_DIR),
                        'docs/assets/mazes is missing')
        self.assertEqual(set(os.listdir(SITE_MAZES_DIR)), drawn)

    def test_no_picture_is_drawn_in_a_colour_that_was_never_measured(self):
        # the pictures are read on the light theme and the dark one out
        # of one file, so their colour is the one thing about them that
        # has to have been measured against both grounds
        tabled = set(re.findall(r'`(#[0-9a-f]{6})`',
                                read_project_file(DESIGN_LANGUAGE_PATH)))
        self.assertTrue(tabled, 'DESIGN_LANGUAGE.md tables no colours')

        for name in sorted(os.listdir(SITE_MAZES_DIR)):
            picture = read_project_file(os.path.join(SITE_MAZES_DIR, name))
            for color in sorted(set(re.findall(r'#[0-9a-f]{6}', picture))):
                with self.subTest(picture=name, color=color):
                    self.assertIn(color, tabled)


class TestDocumentationWorkflow(unittest.TestCase):
    # the workflow is what turns the pages in docs/ into a site; without
    # every part of it below, the deploy fails in ways that are tedious to
    # diagnose rather than obviously

    def workflow(self):
        return read_project_file(PAGES_WORKFLOW_PATH)

    def test_the_workflow_is_where_actions_looks_for_it(self):
        self.assertTrue(os.path.isfile(PAGES_WORKFLOW_PATH),
                        '.github/workflows/workflow.yml is missing')

    def test_it_runs_on_a_push_to_the_default_branch_and_by_hand(self):
        workflow = self.workflow()

        self.assertIn('push:', workflow)
        self.assertIn('- main', workflow)
        self.assertIn('workflow_dispatch:', workflow)

    def test_it_asks_for_the_permissions_a_pages_deploy_needs(self):
        workflow = self.workflow()

        for permission in ('contents: read', 'pages: write',
                           'id-token: write'):
            self.assertIn(permission, workflow)

    def test_overlapping_deploys_cannot_race(self):
        workflow = self.workflow()

        self.assertIn('concurrency:', workflow)
        self.assertIn('cancel-in-progress: false', workflow)

    def test_it_runs_the_pages_action_sequence(self):
        workflow = self.workflow()

        for action in ('actions/configure-pages',
                       'actions/jekyll-build-pages',
                       'actions/upload-pages-artifact',
                       'actions/deploy-pages'):
            self.assertIn(action, workflow)

    def test_it_builds_the_folder_the_pages_are_in(self):
        self.assertIn('source: ./docs', self.workflow())

    def test_the_deploy_is_bound_to_the_pages_environment(self):
        self.assertIn('name: github-pages', self.workflow())

    def test_it_is_not_the_workflow_that_runs_the_suite(self):
        # two workflows sit in that folder now, and swapping them would
        # leave the tests unrun and the site undeployed
        self.assertNotIn('unittest discover', self.workflow())


class TestDesignLanguage(unittest.TestCase):
    # DESIGN_LANGUAGE.md records the palette and the contrast measured for
    # each pair of it. Every ratio it writes down is recomputed here, so a
    # colour changed in the document without being measured fails

    # what body text has to reach against the ground it is read on
    MINIMUM_CONTRAST = 4.5

    # the width the menu becomes a drawer at, and with it the width a
    # table stops having a measure to fill and starts scrolling instead
    NARROW_SCREEN_WIDTH = '900px'
    NARROW_SCREEN_AT_RULE = '@media (max-width: %s)' % NARROW_SCREEN_WIDTH

    def document(self):
        return read_project_file(DESIGN_LANGUAGE_PATH)

    def measured_pairs(self):
        # every row tabling a colour, the ground it is read on and the
        # ratio between them. A row whose ground is "-" is an accent
        # rather than text, and is not one of these
        #
        # Returns:
        #     list: (ink, ground, ratio as written) triples

        return re.findall(
            r'^\|[^|]+\|\s*`(#[0-9a-f]{6})`\s*\|\s*`(#[0-9a-f]{6})`\s*\|'
            r'\s*(\d+\.\d+):1\s*\|$',
            self.document(), re.MULTILINE)

    def declarations(self, text, selector, where):
        # the declarations of one rule, out of the stylesheet or out of
        # one at-rule block of it
        #
        # Args:
        #     text: The stylesheet, or the inside of a block of it
        #     selector: The selector the rule opens with, exactly as it
        #         is written
        #     where: What to call the text in the failure message
        #
        # Returns:
        #     str: What is between that selector's braces

        found = re.search(r'(?:^|\})[^{}]*?%s\s*\{([^}]*)\}'
                          % re.escape(selector), text, re.DOTALL)
        self.assertIsNotNone(found,
                             '%s has no %s rule' % (where, selector))
        return found.group(1)

    def without_comments(self, text):
        # the stylesheet with its comments taken out. A comment is prose
        # rather than CSS and the helpers below read the file as text,
        # so an @ written in one reads as an at-rule and a brace written
        # in one is counted as a block: either cuts the rule under the
        # comment out of what the tests then search. The comment above
        # the table rules names the narrow-screen block in words, and
        # naming it @media (max-width: 900px) instead - the way the rest
        # of the project writes it - is all it takes
        #
        # Args:
        #     text: The stylesheet
        #
        # Returns:
        #     str: The stylesheet with every comment removed

        return re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)

    def block_end(self, text, brace, where):
        # the position just past the } that closes the block opening at
        # the given {. A block holds rules of its own, so the braces are
        # counted rather than matched
        #
        # Args:
        #     text: The stylesheet
        #     brace: The position of the { the block opens with
        #     where: What to call the block in the failure message
        #
        # Returns:
        #     int: The position just past the } that closes it

        depth = 0
        for position in range(brace, len(text)):
            if text[position] == '{':
                depth += 1
            elif text[position] == '}':
                depth -= 1
                if depth == 0:
                    return position + 1

        self.fail('%s is never closed' % where)

    def outside_at_rules(self, stylesheet):
        # the stylesheet with every at-rule block cut out of it. This is
        # the counterpart of narrow_screen_rule: that one reads a block,
        # this one reads everything that is not one. Without it a
        # selector written both at the top level and inside a block
        # comes back as whichever of the two is higher up the file, so a
        # dark-theme rule added above the base one would answer for it
        #
        # Args:
        #     stylesheet: The whole stylesheet
        #
        # Returns:
        #     str: What is left once the comments and every at-rule
        #         block are removed

        stylesheet = self.without_comments(stylesheet)
        kept = []
        copied = 0
        searched = 0
        while True:
            opened = stylesheet.find('@', searched)
            if opened == -1:
                break

            brace = stylesheet.find('{', opened)
            ended = stylesheet.find(';', opened)
            if brace == -1 or (ended != -1 and ended < brace):
                # an at-rule that carries no block, as @charset does
                searched = opened + 1
                continue

            kept.append(stylesheet[copied:opened])
            copied = self.block_end(stylesheet, brace, 'the %s block'
                                    % stylesheet[opened:brace].strip())
            searched = copied

        kept.append(stylesheet[copied:])
        return ''.join(kept)

    def stylesheet_rule(self, selector):
        # the declarations of one rule of the stylesheet, before any
        # at-rule narrows it: the at-rule blocks are cut out first, so
        # what comes back is the rule as it is written at the top level
        #
        # Args:
        #     selector: The selector the rule opens with
        #
        # Returns:
        #     str: What is between that selector's braces

        stylesheet = self.outside_at_rules(read_project_file(SITE_CSS_PATH))
        return self.declarations(stylesheet, selector,
                                 'the stylesheet outside its at-rules')

    def narrow_screen_rule(self, selector):
        # the declarations of one rule inside the block that turns the
        # layout into the phone layout. The block holds rules of its
        # own, so it is brace-counted rather than matched
        #
        # Args:
        #     selector: The selector the rule opens with
        #
        # Returns:
        #     str: What is between that selector's braces

        stylesheet = self.without_comments(read_project_file(SITE_CSS_PATH))
        where = 'the %s block' % self.NARROW_SCREEN_AT_RULE
        opened = stylesheet.find(self.NARROW_SCREEN_AT_RULE)
        self.assertNotEqual(opened, -1, 'the stylesheet has no %s block'
                            % self.NARROW_SCREEN_AT_RULE)

        start = stylesheet.index('{', opened)
        ended = self.block_end(stylesheet, start, where)
        return self.declarations(stylesheet[start + 1:ended - 1], selector,
                                 where)

    def test_the_document_is_there(self):
        self.assertTrue(os.path.isfile(DESIGN_LANGUAGE_PATH),
                        'DESIGN_LANGUAGE.md is missing')

    def test_a_table_scrolls_rather_than_taking_the_page_with_it(self):
        # the Markdown a page is written in emits a bare <table>, so a
        # rule wanting a wrapper class applies to nothing: the scroll has
        # to be on the table itself. A cell holds names as long as
        # collectible_overlay(collectibles), which no phone has room for
        rule = self.narrow_screen_rule('.page table')

        self.assertIn('display: block', rule)
        self.assertIn('overflow-x: auto', rule)
        self.assertIn('max-width: 100%', rule)

    def test_a_table_fills_the_measure_where_there_is_one_to_fill(self):
        # display: block on a <table> wraps the rows in an anonymous box
        # that is shrink-to-fit and that no selector reaches, so a table
        # given the scroll at every width hugs its content instead of
        # spanning the measure, and two tables on a page end in two
        # places. The scroll therefore belongs to the phone layout alone
        rule = self.stylesheet_rule('.page table')

        self.assertIn('width: 100%', rule)
        self.assertNotIn('display: block', rule)
        self.assertNotIn('overflow-x', rule)

    def test_a_rule_is_read_from_outside_the_at_rules(self):
        # declarations is one search returning the first textual match,
        # so a selector written both inside an at-rule block and at the
        # top level answers with whichever is higher up the file. The
        # stylesheet defines .page table twice and carries two dark-theme
        # blocks above the base rule, so a border colour added to either
        # would be what the measure above reads. Cutting the blocks out
        # first is what keeps the base rule the one that answers
        stylesheet = ('@media (prefers-color-scheme: dark) {\n'
                      '  :root { --ink: #eeeeee }\n'
                      '  .page table { border-color: #333333 }\n'
                      '}\n'
                      '.page table { width: 100% }\n')

        outside = self.outside_at_rules(stylesheet)

        self.assertNotIn('border-color', outside)
        self.assertEqual(
            self.declarations(outside, '.page table',
                              'the stylesheet').strip(), 'width: 100%')

    def test_an_at_rule_with_no_block_leaves_the_rules_after_it(self):
        # @charset and @import close on a ; rather than a block, so
        # there is nothing to cut out and the stylesheet after one has
        # to survive rather than being read as a block that never ends
        stylesheet = ('@charset "utf-8";\n'
                      '.page table { width: 100% }\n')

        self.assertEqual(
            self.declarations(self.outside_at_rules(stylesheet),
                              '.page table', 'the stylesheet').strip(),
            'width: 100%')

    def test_an_at_rule_named_in_a_comment_cuts_nothing_out(self):
        # the comment above the table rules says the scroll is in "the
        # narrow-screen block at the foot of this file", and naming that
        # block the way NARROW_SCREEN_AT_RULE and the rest of the
        # project write it puts an @ in prose. Read as CSS it opens a
        # block that runs to the end of the rule under the comment, and
        # the rule the tests above read is cut out of the stylesheet
        # they read it from
        stylesheet = ('/* the scroll a wide table needs is in the\n'
                      ' * @media (max-width: 900px) block below */\n'
                      '.page table { width: 100% }\n')

        self.assertEqual(
            self.declarations(self.outside_at_rules(stylesheet),
                              '.page table', 'the stylesheet').strip(),
            'width: 100%')

    def test_a_brace_in_a_comment_is_not_counted_as_a_block(self):
        # the same prose reaches the brace counting. The comment inside
        # the narrow-screen block already names the rule it introduces,
        # and quoting the brace with it leaves the count one deep at the
        # end of the file, so a block that is closed is reported as one
        # that is never closed
        stylesheet = ('@media (max-width: 900px) {\n'
                      '  /* .page table { is the rule below */\n'
                      '  .page table { overflow-x: auto }\n'
                      '}\n'
                      '.page table { width: 100% }\n')

        outside = self.outside_at_rules(stylesheet)

        self.assertNotIn('overflow-x', outside)
        self.assertEqual(
            self.declarations(outside, '.page table',
                              'the stylesheet').strip(), 'width: 100%')

    def test_the_stylesheet_gives_a_table_one_answer_and_not_two(self):
        # .table-scroll was the wrapper nothing ever wore. A stylesheet
        # carrying both it and the rule above says a table scrolls twice
        # over, and a reader of the stylesheet cannot tell which applies
        self.assertNotIn('.table-scroll',
                         read_project_file(SITE_CSS_PATH))

    def test_it_records_what_a_wide_table_does(self):
        # the document promises every page reads from a phone, and a
        # table is the one thing on a page that cannot be made narrow.
        # What it does is not the same at every width, so the width is
        # part of what has to be written down: a table left scrolling at
        # every width hugs its content on a desktop screen rather than
        # spanning the measure, which is the regression this pins
        document = self.document()

        layout = document.split('## Layout and menu', 1)[1].split('\n## ')[0]
        self.assertIn('scroll', layout,
                      'the layout section promises the phone rendering '
                      'without saying what a wide table does')
        self.assertIn(self.NARROW_SCREEN_WIDTH, layout,
                      'the layout section says a table scrolls without '
                      'saying below what width it does')
        self.assertIn('measure', layout,
                      'the layout section says a table scrolls without '
                      'saying what it does where there is a measure to '
                      'fill')

    def test_it_measures_both_themes(self):
        # four text pairs to a theme: text and muted text, each on the
        # ground and on the panel
        self.assertEqual(len(self.measured_pairs()), 8)

    def test_every_ratio_it_writes_down_is_the_one_that_was_measured(self):
        for ink, ground, written in self.measured_pairs():
            with self.subTest(ink=ink, ground=ground):
                self.assertEqual('%.2f' % contrast_ratio(ink, ground),
                                 written)

    def test_every_pair_it_tables_carries_text_legibly(self):
        for ink, ground, _ in self.measured_pairs():
            with self.subTest(ink=ink, ground=ground):
                self.assertGreaterEqual(contrast_ratio(ink, ground),
                                        self.MINIMUM_CONTRAST)

    def test_the_stylesheet_uses_the_colours_the_document_records(self):
        # the two are meant to agree, and a colour recorded in one and not
        # the other is the drift that makes the record worthless
        stylesheet = read_project_file(SITE_CSS_PATH)

        tabled = set(re.findall(r'`(#[0-9a-f]{6})`', self.document()))
        self.assertTrue(tabled, 'the document tables no colours')

        for color in sorted(tabled):
            with self.subTest(color=color):
                self.assertIn(color, stylesheet,
                              '%s is in DESIGN_LANGUAGE.md but not in the '
                              'stylesheet' % color)

    def test_the_stylesheet_names_no_colour_the_document_does_not(self):
        stylesheet = read_project_file(SITE_CSS_PATH)

        tabled = set(re.findall(r'`(#[0-9a-f]{6})`', self.document()))
        for color in set(re.findall(r'(#[0-9a-f]{6})', stylesheet)):
            with self.subTest(color=color):
                self.assertIn(color, tabled,
                              '%s is in the stylesheet but was never '
                              'measured' % color)


class TestRepositoryTextShape(unittest.TestCase):
    # two shapes 3.0.1 repaired by hand, neither of which anything was
    # watching for. A line continuation that arrives as whitespace leaves
    # a line that is still valid Python, and a doubled blank line renders
    # as one, so the only thing either of them changes is how the file
    # reads - and a person was the only reader of that

    # the files read as prose here, named rather than taken from the path
    # constants above: a failure names the file it found, and the pages
    # the next method adds have no constant of their own. Every Markdown
    # document the repository root carries is on this list, which
    # test_the_prose_read_here_is_every_document_the_root_carries is what
    # holds rather than what says so. The two that joined it last are
    # read by the runs that edit the site - DESIGN_LANGUAGE.md is the
    # other half of changing how it looks, and KNOWN_BUGS.md is what a
    # code review appends to, which makes it the one document written by
    # the call that reads it here
    DOCUMENTS = ('CHANGELOG.md', 'README.md', 'TODO.md', 'CONTRIBUTING.md',
                 'DESIGN_LANGUAGE.md', 'KNOWN_BUGS.md')

    def documents(self):
        # every file whose blank lines are read
        #
        # Returns:
        #     list: Their names relative to the repository root, written
        #     with forward slashes whatever the platform

        return list(self.DOCUMENTS) + sorted(
            'docs/%s' % name for name in published_pages())

    def document(self, name):
        # one of those files, read as lines
        #
        # Args:
        #     name: Its name, as documents() writes one
        #
        # Returns:
        #     list: The lines, without their endings

        return read_project_file(
            os.path.join(PROJECT_ROOT, *name.split('/'))).splitlines()

    def past_the_width(self, name, limit):
        # the lines of one of the repository's own files that run past
        # the width it is written to, named the way a failure reads
        #
        # Args:
        #     name: The file's name relative to the repository root, as
        #         documents() and package_modules() both write one
        #     limit: The longest line the file is allowed
        #
        # Returns:
        #     list: One entry naming the file, the line and how far it
        #     ran, for each line past the limit

        return ['%s:%d runs to %d characters' % (name, number, len(line))
                for number, line in enumerate(self.document(name), start=1)
                if len(line) > limit]

    def test_no_line_of_the_suite_runs_past_the_width_it_keeps_to(self):
        past = self.past_the_width('test_py_maze.py', SUITE_MAX_LINE_LENGTH)

        self.assertEqual(past, [],
                         'this file is written %d characters to a line'
                         % SUITE_MAX_LINE_LENGTH)

    def test_no_line_of_the_package_runs_past_the_width_it_keeps_to(self):
        # the suite is not the only file a collapsed continuation leaves
        # a long line of valid Python in. The modules under py_maze/ are
        # edited by the same runs - 3.0.0 touched six of them - and are
        # held to the narrower width CONTRIBUTING.md asks of the package
        past = []
        for name in package_modules() + site_build_scripts():
            past += self.past_the_width(name, PACKAGE_MAX_LINE_LENGTH)

        self.assertEqual(past, [],
                         'the package is written under %d characters to a '
                         'line' % (PACKAGE_MAX_LINE_LENGTH + 1))

    def test_the_sites_build_scripts_are_read_for_their_shape_too(self):
        # docs/_build holds Python the repository carries and the
        # package does not, so package_modules() says nothing about it.
        # A script added there and read by neither check is a file whose
        # shape nothing watches, which is the state the package was in
        # before the walk above existed
        found = site_build_scripts()

        self.assertIn('docs/_build/search_index.py', found,
                      'the script the Pages workflow runs is not being '
                      'read for its shape')
        for name in found:
            with self.subTest(script=name):
                self.assertTrue(os.path.isfile(
                    os.path.join(PROJECT_ROOT, *name.split('/'))))

    def test_the_width_is_read_for_every_module_the_package_carries(self):
        # a walk that found nothing would pass the check above in
        # silence, so what it found is held against the modules the rest
        # of the suite already imports by name
        found = set(package_modules())

        for name in PACKAGE_MODULES:
            inside = 'py_maze/%s' % name.replace('.', '/')
            with self.subTest(module=name):
                self.assertTrue(inside + '.py' in found
                                or inside + '/__init__.py' in found,
                                'py_maze.%s was not found as a file' % name)

        self.assertIn('py_maze/__init__.py', found)
        self.assertIn('py_maze/__main__.py', found)

    def test_no_document_carries_two_blank_lines_in_a_row(self):
        # the pair markdownlint MD012 names, read the way it reads one: a
        # line of nothing but whitespace is blank, and what is inside a
        # fenced code block is exempt. doubled_blank_lines() carries the
        # fence rule and why the exemption is there
        doubled = []
        for name in self.documents():
            doubled += ['%s:%d' % (name, number) for number
                        in doubled_blank_lines(self.document(name))]

        self.assertEqual(doubled, [],
                         'each of these is the second blank line of a '
                         'pair, which is the shape MD012 names')

    def test_no_python_file_carries_three_blank_lines_in_a_row(self):
        # the run PEP 8 does not name: two blank lines between top-level
        # definitions and no more. The `1.0.0a15` entry records a run of
        # three in this file becoming two, and nothing held that -
        # doubled_blank_lines() is applied above to self.documents(),
        # which is the Markdown documents and the published pages, so
        # the run could come back to either Python file and no check
        # would report it. Both files are already in reach here, read
        # for their width by the two tests above
        tripled = []
        for name in (['test_py_maze.py'] + package_modules()
                     + site_build_scripts()):
            tripled += ['%s:%d' % (name, number) for number
                        in tripled_blank_lines(self.document(name))]

        self.assertEqual(tripled, [],
                         'each of these stands third in a run of blank '
                         'lines, which is one more than PEP 8 asks '
                         'between top-level definitions')

    def test_the_prose_read_here_is_every_document_the_root_carries(self):
        # DOCUMENTS is written out by hand, and three places say that
        # what it names is every Markdown document the repository root
        # carries: the comment above it, CONTRIBUTING.md and
        # docs/development.md. This is the line that holds the claim
        # there, in the shape test_no_page_is_published_without_being_
        # listed_here already sets over docs/. Without it a new root
        # document - the KNOWN_RISKS.md a code review is told to write
        # beside KNOWN_BUGS.md, say - is read by nothing while three
        # places go on saying everything is read
        self.assertEqual(root_documents(), set(self.DOCUMENTS),
                         'the root and this list have drifted apart, and '
                         'a document on one and not the other is either '
                         'unread or missing')

    def test_the_generated_documents_are_the_ones_gitignore_leaves_out(self):
        # four paragraphs say that the two generated documents are
        # untracked, and that each is therefore written beside a
        # working copy its roll has run in rather than carried by the
        # repository: the preamble above the two pointer lines in
        # CHANGELOG.md, the paragraph that leaves them out of the
        # count in CONTRIBUTING.md, the same paragraph in
        # docs/development.md, and the comment above GENERATED_DOCUMENT
        # and ROLLED_CHANGELOG at the top of this file. This is the
        # line that holds all four
        #
        # Nothing read any of them before. root_documents() matches
        # the year files away by pattern and names TODO-archive.md,
        # which it would do whether they were tracked or not, and
        # TestDevelopmentFileTree.EXPECTED names .gitignore as a file
        # the root carries rather than reading what is inside it - so
        # `git add -f CHANGELOG-2026.md`, or dropping the
        # CHANGELOG-*.md line from .gitignore, makes all four
        # paragraphs false and fails nothing. 6a3fa34 and 1fdd8e2 are
        # that drift happening: both year files were committed as
        # tracked and three of the four paragraphs rewritten to
        # describe documents the root carries, the files were run back
        # out of the index the same day, and the suite was green
        # throughout
        #
        # What the index holds is the stronger fact and the one the
        # paragraphs are ultimately about, but reading it wants a
        # subprocess and a checkout to run in. What .gitignore says is
        # what each of the four paragraphs names as its reason, so
        # that is what is read, and it answers in a source tree with
        # no .git beside it
        year_file = 'CHANGELOG-%s.md' % time.strftime('%Y')
        self.assertRegex(year_file, ROLLED_CHANGELOG,
                         'this sample has to be a name the changelog '
                         'roll would write')

        unnamed = [name for name in (GENERATED_DOCUMENT, year_file)
                   if not gitignore_ignores(name)]

        self.assertEqual(unnamed, [],
                         'each of these is left out of the repository by '
                         'four paragraphs that give .gitignore as the '
                         'reason, and .gitignore no longer names it')

    def test_every_document_closes_every_fence_it_opens(self):
        # an opening fence with nothing closing it reads to the end of
        # its document, which takes the check above with it: every
        # doubled blank line below the stray fence is read as code and
        # reported by nobody, and the suite stays green while the check
        # has stopped working. A check that stops reading is worse than
        # one that reads the wrong line, because the second kind gets
        # noticed. So the end-of-document reading stays exactly as
        # fenced_lines() has it, and this is the noticing
        unclosed = []
        for name in self.documents():
            opened_at = fenced_lines(self.document(name))[1]
            if opened_at is not None:
                unclosed.append('%s:%d' % (name, opened_at))

        self.assertEqual(unclosed, [],
                         'each of these opens a fenced block its document '
                         'never closes, which leaves every line below it '
                         'read as code')


class TestDoubledBlankLineReading(unittest.TestCase):
    # the fence state doubled_blank_lines() keeps, read against text
    # written here rather than against the repository's own documents.
    # The check it serves passes today on every one of them, so a fence
    # read wrongly would show up in no failure until somebody wrote the
    # Python example CONTRIBUTING.md asks a contributor for

    def numbers(self, document):
        # the doubled blank lines of a document written as one string
        #
        # Args:
        #     document: The document, lines separated by newlines
        #
        # Returns:
        #     list: What doubled_blank_lines() made of it

        return doubled_blank_lines(document.split('\n'))

    def test_it_names_the_second_blank_line_of_a_pair(self):
        self.assertEqual(self.numbers('one\n\n\ntwo'), [3])

    def test_it_names_every_blank_line_past_the_first(self):
        # three blanks in a row are two pairs, which is how MD012 counts
        self.assertEqual(self.numbers('one\n\n\n\ntwo'), [3, 4])

    def test_it_reads_a_line_of_nothing_but_whitespace_as_blank(self):
        self.assertEqual(self.numbers('one\n\n   \ntwo'), [3])

    def test_one_blank_line_between_paragraphs_is_the_ordinary_shape(self):
        self.assertEqual(self.numbers('one\n\ntwo\n\nthree'), [])

    def test_two_blank_lines_in_a_fenced_block_belong_to_the_code(self):
        # the example CONTRIBUTING.md asks a contributor to write: a
        # module with two top-level definitions in it, spaced the way
        # PEP 8 asks and every module of the package already is
        page = ('A module of its own:\n'
                '\n'
                '```python\n'
                "__all__ = ['carve']\n"
                '\n'
                '\n'
                'def carve(width, height, rng):\n'
                '    return []\n'
                '\n'
                '\n'
                'def _helper():\n'
                '    return None\n'
                '```\n'
                '\n'
                'and that is the whole of it.')

        self.assertEqual(self.numbers(page), [])

    def test_a_doubled_blank_in_the_prose_around_a_fence_is_still_read(self):
        page = ('one\n'
                '\n'
                '\n'
                '```python\n'
                'carve()\n'
                '```\n'
                '\n'
                '\n'
                'two')

        self.assertEqual(self.numbers(page), [3, 8])

    def test_a_blank_line_either_side_of_a_fence_is_not_a_pair(self):
        # the two are not next to each other in the file, and reading
        # the block away would leave them looking as though they were
        page = 'one\n\n```\ncarve()\n```\n\ntwo'

        self.assertEqual(self.numbers(page), [])

    def test_a_shorter_run_does_not_close_a_longer_fence(self):
        # four backticks are what a block showing a fence opens with,
        # and the three inside it are that block's content
        page = ('````markdown\n'
                '```python\n'
                'carve()\n'
                '\n'
                '\n'
                '```\n'
                '````\n'
                '\n'
                '\n'
                'after')

        self.assertEqual(self.numbers(page), [9])

    def test_a_tilde_fence_is_not_closed_by_backticks(self):
        page = ('~~~\n'
                '```\n'
                '\n'
                '\n'
                '```\n'
                '~~~\n'
                'after')

        self.assertEqual(self.numbers(page), [])

    def test_an_info_string_does_not_close_a_fence(self):
        # a closing fence carries nothing after it, so the second line
        # here is inside the block rather than a second opening
        page = '```\n```python\n\n\ncarve()\n```'

        self.assertEqual(self.numbers(page), [])

    def test_a_fence_indented_under_a_list_item_is_still_a_fence(self):
        # TODO.md and CONTRIBUTING.md both write blocks this way, with
        # the fence at the list item's content column rather than at the
        # left margin
        page = ('- An item, with an example under it:\n'
                '\n'
                '    ```python\n'
                '    __all__ = []\n'
                '\n'
                '\n'
                '    def carve():\n'
                '        return []\n'
                '    ```\n')

        self.assertEqual(self.numbers(page), [])

    def test_an_unclosed_fence_reads_to_the_end_of_the_document(self):
        # a document that opens a fence and never closes it is one to
        # fix, and guessing where the code ended would report lines that
        # may well be code. test_every_document_closes_every_fence_it_
        # opens is what notices that it happened
        page = 'one\n\n```python\ncarve()\n\n\n'

        self.assertEqual(self.numbers(page), [])

    def test_two_blank_lines_in_a_quoted_fenced_block_belong_to_the_code(
            self):
        # the same exemption as above, one blockquote deep. A quote
        # writes its own blank line as a bare `>`, which is a line with
        # something on it rather than a blank one, so neither reading
        # reports these - what the fence buys is the two below it
        page = ('> The module should have read:\n'
                '>\n'
                '> ```python\n'
                ">__all__ = ['carve']\n"
                '>\n'
                '>\n'
                '> def carve():\n'
                '>     return []\n'
                '> ```\n')

        self.assertEqual(self.numbers(page), [])

    def test_a_doubled_blank_after_a_quoted_fence_ends_is_still_read(self):
        # a fence opened inside a quote and left open there does not
        # swallow the document below it: the quote ends at the blank
        # line, and a block ends with the container that held it. Read
        # any other way, the pair on line 8 goes unreported
        page = ('> An example:\n'
                '>\n'
                '> ```python\n'
                '> carve()\n'
                '\n'
                'one\n'
                '\n'
                '\n'
                'two')

        self.assertEqual(self.numbers(page), [8])


class TestTripledBlankLineReading(unittest.TestCase):
    # the run tripled_blank_lines() counts, read against text written
    # here rather than against the repository's own Python files. The
    # check it serves passes on every one of them today, so a miscount
    # would show up in no failure until somebody left a run of three
    # behind - which is the state the check was written for

    def numbers(self, source):
        # the tripled blank lines of a file written as one string
        #
        # Args:
        #     source: The file, its lines separated by newlines
        #
        # Returns:
        #     list: What tripled_blank_lines() made of it

        return tripled_blank_lines(source.split('\n'))

    def test_two_blank_lines_between_definitions_is_the_shape_pep_8_asks(self):
        self.assertEqual(self.numbers('one\n\n\ntwo'), [])

    def test_it_names_the_third_blank_line_of_a_run(self):
        self.assertEqual(self.numbers('one\n\n\n\ntwo'), [4])

    def test_it_names_every_blank_line_past_the_second(self):
        self.assertEqual(self.numbers('one\n\n\n\n\ntwo'), [4, 5])

    def test_it_reads_a_line_of_nothing_but_whitespace_as_blank(self):
        # the same reading doubled_blank_lines() takes, and the same
        # reason: an editor that strips no trailing space leaves a run
        # of three looking like one blank line short of a run
        self.assertEqual(self.numbers('one\n\n   \n\ntwo'), [4])

    def test_a_run_is_counted_from_the_line_that_broke_the_last_one(self):
        # two runs of two with a definition between them is not a run of
        # four, so the count has to start again rather than add up
        self.assertEqual(self.numbers('one\n\n\ntwo\n\n\nthree'), [])

    def test_a_file_opening_on_blank_lines_is_read_from_its_first_line(self):
        # the run has no line above it to be counted from, which is the
        # one place counting from 1 and counting the lines between could
        # come apart
        self.assertEqual(self.numbers('\n\n\none'), [3])


class TestBlockquoteMarkerReading(unittest.TestCase):
    # the markers quoted_depth() counts, which decide which lines a
    # fence inside a quote covers. The grammar is CommonMark's and is
    # easy to write a line too loose: three spaces in front of the `>`
    # is a quote and four is an indented code block

    def test_a_line_outside_a_quote_is_no_deep_and_is_left_alone(self):
        self.assertEqual(quoted_depth('plain'), (0, 'plain'))

    def test_it_takes_the_marker_and_the_space_after_it_off(self):
        self.assertEqual(quoted_depth('> one'), (1, 'one'))

    def test_the_space_after_the_marker_is_optional(self):
        self.assertEqual(quoted_depth('>one'), (1, 'one'))

    def test_a_quote_inside_a_quote_is_two_deep(self):
        self.assertEqual(quoted_depth('> > one'), (2, 'one'))

    def test_three_spaces_in_front_of_the_marker_is_still_a_quote(self):
        self.assertEqual(quoted_depth('   > one'), (1, 'one'))

    def test_four_spaces_in_front_of_it_is_an_indented_block(self):
        # four spaces opens a code block, so what follows them is code
        # that happens to start with a `>` rather than a quote marker
        self.assertEqual(quoted_depth('    > one'), (0, '    > one'))

    def test_a_run_of_markers_with_no_spaces_counts_each_one(self):
        # a Python prompt reads as three deep, which costs nothing: a
        # line deeper than the fence it sits under is content either way
        self.assertEqual(quoted_depth('>>> carve()'), (3, 'carve()'))


class TestFencedBlockReading(unittest.TestCase):
    # the two answers fenced_lines() gives - which lines a document's
    # fenced blocks cover, and where a block it never closed was opened

    def covered(self, document):
        # the lines of a document that sit inside a fenced block
        #
        # Args:
        #     document: The document, lines separated by newlines
        #
        # Returns:
        #     list: Their numbers, in order

        return sorted(fenced_lines(document.split('\n'))[0])

    def unclosed(self, document):
        # where a block the document never closed was opened
        #
        # Args:
        #     document: The document, lines separated by newlines
        #
        # Returns:
        #     int: The opening fence's line number, or None

        return fenced_lines(document.split('\n'))[1]

    def test_a_block_covers_its_content_and_both_of_its_fences(self):
        self.assertEqual(self.covered('one\n```\ncarve()\n```\ntwo'),
                         [2, 3, 4])

    def test_a_fence_inside_a_blockquote_opens_a_block(self):
        # the blind spot this reading closes: a fence pattern that
        # stopped at the quote marker left every quoted block unread,
        # and quoted prose is what this repository writes most of
        self.assertEqual(self.covered('> one\n> ```\n> carve()\n> ```'),
                         [2, 3, 4])

    def test_an_indented_fence_inside_a_quote_is_still_a_fence(self):
        # the shape a correction in CHANGELOG.md takes: the quote
        # marker, then the block indented under the line introducing it
        page = ('> It should have read:\n'
                '>\n'
                '>     ```python\n'
                '>     carve()\n'
                '>     ```\n')

        self.assertEqual(self.covered(page), [3, 4, 5])

    def test_a_fence_at_another_depth_does_not_close_a_block(self):
        # inside a block that opened outside any quote, a line that
        # reads as quoted is that block's content
        page = '```\n> ```\ncarve()\n```\nafter'

        self.assertEqual(self.covered(page), [1, 2, 3, 4])

    def test_a_block_ends_with_the_blockquote_that_opened_it(self):
        # the quote ends at the blank line, and a fenced block cannot
        # outlive the container it was opened in
        page = '> ```\n> carve()\n\none\n```\ntwo\n```'

        self.assertEqual(self.covered(page), [1, 2, 5, 6, 7])

    def test_it_names_nothing_where_every_block_closed(self):
        self.assertIsNone(self.unclosed('one\n```\ncarve()\n```\ntwo'))

    def test_it_names_the_opening_fence_of_a_block_never_closed(self):
        self.assertEqual(self.unclosed('one\n\n```python\ncarve()\n'), 3)

    def test_a_shorter_run_leaves_the_longer_block_open(self):
        # three backticks do not close a block that opened on four, so
        # this document ends inside the block it opened on line 1
        self.assertEqual(self.unclosed('````\n```\ncarve()\n```\n'), 1)

    def test_a_block_its_container_closed_is_not_left_open(self):
        # the quote ended, so the block ended with it. There is nothing
        # for a document to go and close
        self.assertIsNone(self.unclosed('> ```\n> carve()\n\nafter'))

    def test_it_names_a_quoted_block_the_quote_never_let_go_of(self):
        # the quote runs to the end of the document and the fence in it
        # is still open there, so the block is open at the end too
        self.assertEqual(self.unclosed('> one\n> ```\n> carve()'), 2)


class TestTheVersionsTheCommentsCredit(unittest.TestCase):
    # the claims this file's own comments make about how long py_maze's
    # string constants are, each held against the entry of CHANGELOG.md
    # it credits. 1.0.0a12 shipped a comment dating QUEST_CONTROLS_LINE's
    # shortening to 1.0.0a7, where the changelog records it under
    # 1.0.0a6. It went out inside the release commit, and nothing read a
    # claim of that shape, so the only reader it ever had was a person
    # reading the prose
    #
    # Only this file's comments are read. CHANGELOG.md's own prose is
    # not, because correcting a claim there means restating the wrong
    # pairing in order to say what it was - the reader written during
    # the fix was dropped for failing on exactly that entry
    #
    # This file's comments are read, though, and that includes these.
    # The sentence above says what the wrong claim was without being
    # one, by naming no count: a comment that has to quote both the
    # count and the version it was wrongly paired with names the right
    # version in the same sentence, which is the shape credited_claim()
    # allows several versions for
    #
    # One entry settles a claim and the rest only mention it, which is
    # what settling_entry() picks out and what the check below is held
    # to. Any entry that states it was the first reading, and it answers
    # with the failure the reader was written to catch: three entries
    # pair QUEST_CONTROLS_LINE with the count ANCHOR carries, so
    # re-dating the comment from 1.0.0a6 to 1.0.0a13 satisfied a check of
    # that shape, and 1.0.0a13 records no change to the constant - it
    # quotes the pairing in order to correct the version credited for it.
    # ANCHOR caught that one re-dating, and only because it pins the
    # tuple; a claim written fresh against a mentioning entry had nothing
    # reading it at all. This paragraph names no count for the same
    # reason the one above it does not
    #
    # The earliest entry to state the pair is what settling_entry()
    # reads, over the other candidate: the entry's own `### Added` or
    # `### Fixed` section. That one is wrong here, and would have been
    # worse than no rule. 1.0.0a6 records the shortening under
    # `### Changed`, which is where a constant losing a word belongs,
    # while both entries that only restate the pairing write it under
    # `### Fixed` - so reading the section would have turned away the one
    # entry that records the change and taken the two that do not
    #
    # What the earliest-entry rule cannot see is a constant reaching the
    # same length twice. Were QUEST_CONTROLS_LINE to go 79, then
    # something else, then 79 again, the entry recording the second
    # return would state a pair an earlier entry already stated, and a
    # correct comment crediting the later one would be reported wrong.
    # Nothing in the file is that shape, and the failure names every
    # entry stating the pair, so a reader meeting it can see what
    # happened; telling the two apart would mean reading what an entry
    # claims rather than what it pairs, which is prose matching

    # the claim the two readings below are held to, as
    # (constant, count, versions). The reader above would pass the
    # check below in silence if it came back empty, and this is what
    # stops it: the claim it is anchored on is the one that has to stay
    # in what it finds. A comment reworded around the same claim still
    # satisfies this, since the parts are read rather than the sentence,
    # and prose about the claim does not, since that names the version
    # it was mis-dated to as well; a claim deliberately taken out of the
    # file is what has to be written out of here
    #
    # It credits an entry CHANGELOG.md itself still carries, which is
    # what test_the_anchored_claim_credits_an_entry_still_in_the_file
    # holds it to. The quest line's own claim is the one this class was
    # written for and is credited to an entry the roll has since moved
    # into a file .gitignore keeps out of the repository: anchored
    # there, all three readings skipped in every clone and the pairing
    # they exist to hold was checked nowhere CI runs
    #
    # Two versions, because one is only ever temporary. The entry
    # recording a change does not get newer, and the roll's window ends
    # a fixed span back from today, so every such entry leaves the file
    # eventually - 1.0.0a7 left it in the same run this anchor was
    # written. The second is the entry that restates the pairing, which
    # is the shape credited_claim() allows several versions for, and it
    # is what the readings below fall back to where the first is out of
    # reach. They are in the order credited_claim() sorts them, which is
    # a text sort and not an order of versions
    ANCHOR = ('CONTROLS_LINE', '60', ('1.0.0a29', '1.0.0a7'))

    def test_every_version_a_comment_credits_states_the_count(self):
        # the history is read rather than the changelog, because the
        # entry recording a change is the oldest entry a claim ever
        # reaches for and the roll moves the oldest entries out. Where a
        # claim's entries have gone with them it is passed over, and
        # where every claim read has, there is nothing here to check and
        # the skip says which file would have answered
        statements = changelog_history()
        _, away = rolled_changelogs()
        oldest = oldest_changelog_entry()

        wrong, reached, unreachable = [], [], []
        for claim in credited_claims(SUITE_PATH):
            missing = claim_out_of_reach(statements, claim.versions, away,
                                         oldest)
            if missing:
                unreachable.append('test_py_maze.py:%d credits %s'
                                   % (claim.number,
                                      ' or '.join(claim.versions)))
                continue

            reached.append(claim.number)
            settles = settling_entry(statements, claim.name, claim.count)
            if settles in claim.versions:
                continue

            stated = entries_stating(statements, claim.name, claim.count)
            restate = [one for one in stated if one != settles]
            if settles is None:
                says = 'which no entry states'
            elif restate:
                says = ('which %s records and %s only restate'
                        % (settles, ' and '.join(restate)))
            else:
                says = 'which %s records' % settles
            wrong.append('test_py_maze.py:%d credits %s with %s at %s '
                         'characters, %s'
                         % (claim.number, ' or '.join(claim.versions),
                            claim.name, claim.count, says))

        self.assertEqual(wrong, [],
                         'a comment dating a constant to a version is a '
                         'claim about that version\'s entry, and the '
                         'entry recording the change is what settles '
                         'it - an entry that only restates the pairing '
                         'does not')
        if not reached:
            self.skipTest('every claim the comments make names an entry '
                          'the roll has moved out of this checkout: %s'
                          % '; '.join(unreachable))

    def test_the_claim_the_file_carries_is_one_of_the_claims_read(self):
        read = {(claim.name, claim.count, claim.versions)
                for claim in credited_claims(SUITE_PATH)}

        self.assertIn(self.ANCHOR, read,
                      '%s at %s characters credited to %s is the claim '
                      'the reader was written for, and it is not among '
                      'the %d it found'
                      % (self.ANCHOR[0], self.ANCHOR[1],
                         ' or '.join(self.ANCHOR[2]), len(read)))

    def test_the_anchored_claim_credits_an_entry_still_in_the_file(self):
        # what keeps the three readings above from going quiet. The roll
        # moves the oldest entries into a CHANGELOG-<year>.md beside the
        # changelog and .gitignore keeps that file out of the
        # repository, so an entry it has taken is readable in the
        # working copy the roll ran in and in no clone. A claim anchored
        # on one of those skips everywhere CI runs, honestly and
        # permanently, and nothing in a passing run says the check has
        # stopped happening
        #
        # So the anchor is held to the window the document itself
        # covers, and this fails on the first run after the roll
        # overtakes it. What it asks for is a claim credited to an entry
        # CHANGELOG.md still carries: move the anchor to one, writing
        # the comment that carries it where the pairing is asserted, and
        # the readings above run in a clone again
        #
        # This is the whole of what stops the sweep above skipping too.
        # The sweep passes over a claim out of reach and skips only
        # where every claim it read was, and the claim pinned by the
        # test above it is in the file by that test and in reach by this
        # one
        carried = {entry.version for entry in changelog_entries()}
        versions = self.ANCHOR[2]

        self.assertTrue(
            any(version in carried for version in versions),
            '%s at %s characters is credited to %s, and the changelog '
            'carries %s down to %s - everything below that is in a '
            'rolled file no clone has, so the readings anchored here '
            'skip wherever this is checked out. Credit the claim to an '
            'entry still in the file as well, the way a sentence dating '
            'a change names the entry restating it'
            % (self.ANCHOR[0], self.ANCHOR[1], ' or '.join(versions),
               changelog_entries()[0].version, oldest_changelog_entry()))


class TestAClaimTheRollHasOvertaken(unittest.TestCase):
    # why a claim whose entry cannot be read is passed over rather than
    # reported, and the one case that is reported anyway
    #
    # The roll moves the oldest entries into a file .gitignore keeps out
    # of the repository, so an entry below the window the changelog
    # covers is readable in the working copy the roll ran in and in no
    # clone. Absence there says nothing about the claim, and a check
    # that failed on it would report a true comment as a wrong one.
    # Absence inside the window says the entry was never written, and
    # that is a wrong comment wherever it is read
    #
    # Read on absence alone the two were one answer, and a comment
    # crediting a version nobody ever released failed in a checkout
    # holding its rolled files and skipped in a clone. Every reading
    # here is of the two checkouts agreeing

    AWAY = ['CHANGELOG-2026.md']
    OLDEST = '1.0.0a7'

    def written(self, *lines):
        # a changelog of these lines, read back as oldest_changelog_entry()
        # reads this project's own
        #
        # Args:
        #     lines: The file's lines, without their endings
        #
        # Returns:
        #     str: The oldest version it carries

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = os.path.join(directory.name, 'CHANGELOG.md')
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write('\n'.join(lines) + '\n')

        return oldest_changelog_entry(path)

    def test_a_version_below_the_window_reads_as_one_the_roll_moved(self):
        missing = claim_out_of_reach({'1.0.0a7': []}, ('1.0.0a6',),
                                     self.AWAY, self.OLDEST)

        self.assertIsNotNone(missing)
        self.assertIn('1.0.0a6', missing)
        self.assertIn('CHANGELOG-2026.md', missing)

    def test_a_version_inside_the_window_is_reported_rather_than_skipped(self):
        # the whole point of reading the window. 1.0.0a99 stands above
        # every entry the changelog carries, so the roll cannot have
        # taken it and an entry that cannot be read was never written
        self.assertIsNone(claim_out_of_reach({'1.0.0a7': []}, ('1.0.0a99',),
                                             self.AWAY, self.OLDEST))

    def test_the_oldest_entry_itself_is_inside_the_window(self):
        # the boundary is read as inclusive: the bottom of the window is
        # in the document, so an absent entry of that version is as
        # wrong as one above it
        self.assertIsNone(claim_out_of_reach({'1.0.0a8': []}, ('1.0.0a7',),
                                             self.AWAY, self.OLDEST))

    def test_a_claim_naming_a_readable_entry_is_in_reach(self):
        self.assertIsNone(claim_out_of_reach({'1.0.0a6': []}, ('1.0.0a6',),
                                             self.AWAY, self.OLDEST))

    def test_nothing_rolled_away_leaves_nothing_to_blame_it_on(self):
        # a full checkout holds every rolled file, so an entry it cannot
        # read is an entry nothing wrote
        self.assertIsNone(claim_out_of_reach({'1.0.0a7': []}, ('1.0.0a6',),
                                             [], self.OLDEST))

    def test_one_version_inside_the_window_answers_for_the_claim(self):
        # a sentence dating a change often names the version it replaced
        # beside the one that made it. Where one of them is a version
        # the roll cannot have taken, the claim is wrong rather than out
        # of reach, whatever has happened to the other
        self.assertIsNone(claim_out_of_reach({'1.0.0a7': []},
                                             ('1.0.0a6', '1.0.0a99'),
                                             self.AWAY, self.OLDEST))

    def test_the_counter_is_ordered_by_its_number_and_not_as_text(self):
        # a text sort puts a12 below a6, which would read an entry the
        # roll has not reached as one it has
        self.assertLess(version_order('1.0.0a6'), version_order('1.0.0a12'))
        self.assertTrue(predates_the_changelog('1.0.0a6', '1.0.0a12'))
        self.assertFalse(predates_the_changelog('1.0.0a12', '1.0.0a6'))

    def test_the_scheme_before_the_counter_sorts_below_all_of_it(self):
        # this project reached 3.0.4 under semver and started the
        # counter at 1.0.0a1 the following month, so a core comparison
        # alone would put the whole of the older history above the
        # newer. The counter is the only mark telling the two apart
        self.assertLess(version_order('3.0.4'), version_order('1.0.0a1'))
        self.assertTrue(predates_the_changelog('3.0.4', '1.0.0a7'))

    def test_the_pre_release_kinds_sort_under_one_core(self):
        # the counter is on `a` and has been since it started, so this
        # is the half of PRERELEASE_ORDER nothing in the file reaches
        self.assertLess(version_order('1.0.0a9'), version_order('1.0.0b1'))
        self.assertLess(version_order('1.0.0b9'), version_order('1.0.0rc1'))

    def test_a_string_of_neither_shape_leaves_the_reading_lenient(self):
        # the lenient answer is the skip, which costs a reading rather
        # than reporting a comment nobody can check as a wrong one
        self.assertIsNone(version_order('Unreleased'))
        self.assertTrue(predates_the_changelog('Unreleased', '1.0.0a7'))
        self.assertTrue(predates_the_changelog('1.0.0a6', None))

    def test_the_bottom_of_the_window_is_the_last_entry_of_the_file(self):
        self.assertEqual(self.written('# Changelog',
                                      '',
                                      '## [1.0.0a9] - 2026-10-25',
                                      '',
                                      '- the newer entry',
                                      '',
                                      '## [1.0.0a8] - 2026-10-23',
                                      '',
                                      '- the older entry'),
                         '1.0.0a8')

    def test_the_waiting_entry_is_no_version_of_the_window(self):
        # `## [Unreleased]` carries no version and stands above the
        # dated entries rather than below them, so the bottom of the
        # window is read past it
        self.assertEqual(self.written('# Changelog',
                                      '',
                                      '## [Unreleased]',
                                      '',
                                      '- work that earned no version',
                                      '',
                                      '## [1.0.0a9] - 2026-10-25',
                                      '',
                                      '- the one dated entry'),
                         '1.0.0a9')

    def test_a_changelog_with_no_entry_at_all_names_no_bottom(self):
        self.assertIsNone(self.written('# Changelog',
                                       '',
                                       'Nothing has been released yet.'))


class TestCreditedClaimReading(unittest.TestCase):
    # the shape credited_claim() reads and the near shapes it does not.
    # The file carries one claim, so everything the reader turns away is
    # only ever visible here - and two of the three near misses are
    # comments this file already carries, at
    # TestAFrameLineAsWideAsTheConsole and
    # TestPlayScreenOnANarrowTerminal

    CLAIM = 'QUEST_CONTROLS_LINE is 79 characters as of 1.0.0a6.'

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'sample.py')

    def written(self, source):
        # read the claims out of a file written for one test
        #
        # Args:
        #     source: The file's whole source, lines separated by
        #         newlines
        #
        # Returns:
        #     list: The claims, as credited_claims() reports them

        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(source + '\n')

        return credited_claims(self.path)

    def test_a_sentence_pairing_all_three_is_a_claim(self):
        self.assertEqual(credited_claim(self.CLAIM),
                         ('QUEST_CONTROLS_LINE', '79', ('1.0.0a6',)))

    def test_a_count_with_no_version_is_no_claim(self):
        # the first sentence of TestPlayScreenOnANarrowTerminal's
        # comment: the constant is counted and nothing dates the count
        self.assertIsNone(credited_claim(
            'CONTROLS_LINE is 60 characters and is the last line.'))

    def test_a_version_with_no_count_is_no_claim(self):
        # TestAFrameLineAsWideAsTheConsole reads its widths off a real
        # console at a version, which counts columns and not characters
        self.assertIsNone(credited_claim(
            'ANSI_CLEAR_LINE was read at 1.0.0a7 on 60 columns.'))

    def test_a_name_the_package_does_not_carry_is_no_claim(self):
        # the loose name pattern matches any run of capitals, so the
        # package is what decides which of them is a constant
        self.assertIsNone(credited_claim(
            'The WIDE_MARGIN is 79 characters as of 1.0.0a6.'))

    def test_a_name_the_package_carries_as_something_else_is_no_claim(self):
        # a name the package carries as a mapping is not a string, and
        # nothing in an entry counts the characters of one
        self.assertIsNone(credited_claim(
            'MODE_CONTROLS runs to 79 characters as of 1.0.0a6.'))

    def test_two_counts_in_one_sentence_is_no_claim(self):
        # which of the two the constant runs to is not in the sentence,
        # and a reader that guessed would fail a correct comment
        self.assertIsNone(credited_claim(
            'QUEST_CONTROLS_LINE went from 88 characters to 79 '
            'characters in 1.0.0a6.'))

    def test_two_constants_in_one_sentence_is_no_claim(self):
        self.assertIsNone(credited_claim(
            'QUEST_CONTROLS_LINE lost the word CONTROLS_LINE kept, to '
            'reach 79 characters in 1.0.0a6.'))

    def test_every_version_a_sentence_names_is_carried(self):
        # a sentence that dates a shortening beside the version it
        # replaced owes the claim to one of the two, so both are read
        self.assertEqual(
            credited_claim('QUEST_CONTROLS_LINE reached 79 characters in '
                           '1.0.0a6, where 1.0.0a5 wrapped.'),
            ('QUEST_CONTROLS_LINE', '79', ('1.0.0a5', '1.0.0a6')))

    def test_a_bare_hash_line_ends_the_paragraph(self):
        # the count on one side of it and the version on the other are
        # two paragraphs, which is the shape this file writes most
        claims = self.written('# QUEST_CONTROLS_LINE is 79 characters\n'
                              '#\n'
                              '# It was shortened in 1.0.0a6')

        self.assertEqual(claims, [])

    def test_a_line_of_code_between_two_comments_ends_it(self):
        claims = self.written('# QUEST_CONTROLS_LINE is 79 characters\n'
                              'WIDTH = 79\n'
                              '# It was shortened in 1.0.0a6')

        self.assertEqual(claims, [])

    def test_a_comment_with_code_in_front_of_it_joins_nothing(self):
        # it is written about its own line, so it continues neither the
        # block above it nor the block below. The file writes the first
        # of those two shapes and this test writes the second: four of
        # this file's own comments label a tree-drawing constant from the
        # end of its line, with two blank lines and a `def` beneath, so
        # the block they would otherwise join is the one above them,
        # closing an introduction to the constants on four labels. The
        # synthetic file below puts a comment under the trailing one
        # instead, which is the side no comment in this file is on
        claims = self.written('WIDTH = 79  # QUEST_CONTROLS_LINE is 79\n'
                              '# characters as of 1.0.0a6.')

        self.assertEqual(claims, [])

    def test_two_sentences_of_one_paragraph_are_read_apart(self):
        # the paragraph pairs all three and neither sentence does, which
        # is why the sentence is the span and not the paragraph
        claims = self.written('# QUEST_CONTROLS_LINE is 79 characters.\n'
                              '# It was shortened in 1.0.0a6.')

        self.assertEqual(claims, [])

    def test_a_wrapped_sentence_is_read_as_one(self):
        # the other half of the rule above: a comment wrapped at this
        # file's width breaks mid-sentence far more often than it breaks
        # between two, and a reader working a line at a time would see
        # no claim at all
        claims = self.written('# QUEST_CONTROLS_LINE is 79\n'
                              '# characters as of 1.0.0a6.')

        self.assertEqual([(claim.name, claim.count, claim.versions)
                          for claim in claims],
                         [('QUEST_CONTROLS_LINE', '79', ('1.0.0a6',))])

    def test_a_hash_inside_a_string_is_not_a_comment(self):
        # what the tokenizer is read for. A line of a multi-line string
        # can open with a `#` and say anything a comment says, and a
        # reader taking lines by their first character would hold the
        # file to prose the file is only quoting
        claims = self.written("TEXT = '''\n"
                              '# QUEST_CONTROLS_LINE is 79 characters as '
                              'of 1.0.0a7.\n'
                              "'''")

        self.assertEqual(claims, [])

    def test_the_line_a_claim_is_reported_at_opens_its_paragraph(self):
        claims = self.written('WIDTH = 79\n'
                              '\n'
                              '# QUEST_CONTROLS_LINE is 79\n'
                              '# characters as of 1.0.0a6.')

        self.assertEqual([claim.number for claim in claims], [3])


class TestChangelogStatementReading(unittest.TestCase):
    # the span states_the_count() is given: one bullet or one paragraph
    # of an entry, its wrap joined back up. The entry a claim credits is
    # read whole and nothing else is, so a statement that reached into
    # the bullet below it would answer for a neighbour

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, 'CHANGELOG.md')

    def written(self, *lines):
        # read the statements out of a changelog written for one test
        #
        # CHANGELOG.md carries no fence anywhere, so the fenced reading
        # is only ever visible here - which is the same reason
        # TestCreditedClaimReading writes Python files of its own
        #
        # Args:
        #     lines: The file's lines, without their endings
        #
        # Returns:
        #     dict: Its statements, as changelog_statements() reads them

        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write('\n'.join(lines) + '\n')

        return changelog_statements(self.path)

    def silent(self, statements, entries):
        # every entry of a changelog that was read as no prose at all
        #
        # An entry is reached by its version rather than by its date,
        # which is what brings the dateless `## [Unreleased]` heading
        # into this. That heading is the one shape a reading filtered on
        # the date cannot see, and it is the heading this project adds
        # by hand between releases - so an entry with nothing under it
        # yet is exactly the shape that went unreported here
        #
        # Args:
        #     statements: The statements, as changelog_statements() keys
        #         them
        #     entries: The entries, as changelog_entries() reads them
        #
        # Returns:
        #     list: The versions read as nothing, in the order the file
        #     writes them

        return [entry.version for entry in entries
                if entry.version and not statements.get(entry.version)]

    def keyed_order(self, statements, entries):
        # the versions the statements are keyed under, beside the order
        # the file writes those same versions in
        #
        # Only the versions that were keyed are compared. An entry read
        # as no prose is never keyed at all, and comparing against every
        # version the file heads would report that as the order being
        # wrong - which sends a reader to the keying when what is wrong
        # is a missing entry. silent() above reports that instead, and
        # this is left reading for the order alone
        #
        # Args:
        #     statements: The statements, as changelog_statements() keys
        #         them
        #     entries: The entries, as changelog_entries() reads them
        #
        # Returns:
        #     tuple: The keyed order, and the file's order of the same
        #     versions

        keyed = [version for version in statements if version is not None]
        written = [entry.version for entry in entries
                   if entry.version in keyed]

        return keyed, written

    def test_every_versioned_entry_is_read_as_statements(self):
        # an entry read as nothing would make every claim crediting it
        # a failure, and an empty reader would make all of them one
        silent = self.silent(changelog_statements(), changelog_entries())

        self.assertEqual(silent, [],
                         'each of these entries was read as no prose at '
                         'all, so nothing it says can settle a claim')

    def test_an_entry_with_nothing_under_it_is_read_as_no_prose(self):
        # the `## [Unreleased]` heading on the day it is written, before
        # anything is recorded under it. It carries no date, so a check
        # filtering on the date reports an empty one as nothing at all -
        # and the keying pin below failed in its place, naming the order
        entries = [ChangelogEntry('Unreleased', None, 1),
                   ChangelogEntry('1.0.0a15', '2026-11-08', 3)]

        self.assertEqual(
            self.silent({'1.0.0a15': ['- a bullet']}, entries),
            ['Unreleased'])

    def test_the_entries_are_keyed_in_the_order_the_file_writes_them(self):
        # settling_entry() reads the earliest entry to state a pair off
        # the end of this dict, which is the earliest only while the
        # dict is keyed the way the file is written. Nothing held the
        # reader to that. The order is pinned where it is read, against
        # a dict written by hand, and the file's own order is pinned
        # through changelog_entries() - so the reader between the two
        # could sort its keys as text and both of those would pass. This
        # is the pin where the order is produced
        #
        # The None key is dropped because it is no entry: the preamble
        # above the first heading is under it, as is a heading neither
        # shape, which a check of its own reports
        keyed, written = self.keyed_order(changelog_statements(),
                                          changelog_entries())

        self.assertEqual(keyed, written,
                         'the earliest entry to state a pair is read off '
                         'the end of this order, so it has to be the '
                         'order the file writes its entries in')

    def test_an_empty_entry_is_no_failure_of_the_keying_order(self):
        # the other side of the test above it: the two entries that were
        # keyed are keyed in the file's order, and the empty one between
        # them is the previous test's finding rather than this one's
        entries = [ChangelogEntry('Unreleased', None, 1),
                   ChangelogEntry('1.0.0a15', '2026-11-08', 3),
                   ChangelogEntry('1.0.0a14', '2026-11-06', 7)]
        statements = {'1.0.0a15': ['- a bullet'],
                      '1.0.0a14': ['- another bullet']}

        keyed, written = self.keyed_order(statements, entries)

        self.assertEqual(keyed, written)
        self.assertEqual(keyed, ['1.0.0a15', '1.0.0a14'])

    def test_a_heading_below_a_statement_keys_it_under_the_entry_above(self):
        # the order the two blocks of the reading loop run in: the
        # statement being held is flushed before `version` moves to the
        # heading just reached. Every changelog the suite reads puts a
        # blank line above a heading, which flushes the statement a line
        # earlier and leaves the order making no difference - so the
        # shape that reads it is the one none of them writes, a heading
        # directly below a statement
        #
        # Both statement shapes are written, and the loop fails them
        # identically under the reordering this pins: lift the
        # `version = heads[number]` assignment over the flush and each
        # subtest keys its statement under the older entry, the heading
        # having moved `version` on before the flush reached it. A
        # bullet is not flushed early by its own opener, because that
        # flush reads the statement above the opener rather than the one
        # it starts - so an entry carrying one statement never flushes
        # early, and the heading is what reaches both shapes
        #
        # Exchanging the two blocks whole is a second mutation and not
        # that one. It carries the append up as well, so the opener's
        # flush does reach the statement it starts: the bullet is
        # flushed in its own iteration under the version already set, so
        # it keys correctly and only the paragraph subtest fails. Both
        # shapes are kept as the two shapes a reader of the join has to
        # carry, not as two readings of the order
        shapes = {'a bullet': '- the statement %s entry carries',
                  'a paragraph': 'the statement %s entry carries'}
        for shape, statement in shapes.items():
            with self.subTest(shape=shape):
                statements = self.written(
                    '## [1.0.0a2] - 2026-10-11',
                    statement % 'the newer',
                    '## [1.0.0a1] - 2026-10-09',
                    statement % 'the older')

                self.assertEqual(
                    statements,
                    {'1.0.0a2': [statement % 'the newer'],
                     '1.0.0a1': [statement % 'the older']})

    def test_the_entry_the_anchored_claim_credits_states_it(self):
        # the pair the whole check turns on, read from the entry rather
        # than from the file: 1.0.0a7 is where the plain controls line
        # lost its own word, and 1.0.0a13 is the entry that dates that
        # change without stating the pairing - the shape that mentions a
        # claim and must not answer for it
        #
        # Only the credited versions this checkout can read are held to
        # it. A claim credits the entry recording the change and the
        # entry restating it, and the roll takes the older of those
        # first, so asking every credited version to answer would fail
        # in a clone for the one reason a clone is allowed
        name, count, versions = TestTheVersionsTheCommentsCredit.ANCHOR
        statements = changelog_history()
        _, away = rolled_changelogs()
        missing = claim_out_of_reach(statements, versions, away,
                                     oldest_changelog_entry())
        if missing:
            self.skipTest(missing)

        read = [version for version in versions if version in statements]
        self.assertTrue(read)
        for version in read:
            self.assertTrue(states_the_count(statements[version],
                                             name, count),
                            '%s is credited with %s at %s characters and '
                            'its entry does not state the pair'
                            % (version, name, count))

        self.assertFalse(states_the_count(statements.get('1.0.0a13', ()),
                                          name, count))

    def test_a_wrapped_statement_is_read_as_one(self):
        # the entry writes the pair on one line, so this is read for the
        # join rather than for the pairing: the bullet carries the lines
        # wrapped under it as well, and no line of the file holds the
        # statement whole
        #
        # Every file the history is read from is read for its lines, so
        # the join is held against the file the entry is in wherever the
        # roll has put it
        name, count, versions = TestTheVersionsTheCommentsCredit.ANCHOR
        statements = changelog_history()
        here, away = rolled_changelogs()
        missing = claim_out_of_reach(statements, versions, away,
                                     oldest_changelog_entry())
        if missing:
            self.skipTest(missing)

        pair = '%s` is %s characters' % (name, count)
        read = [version for version in versions if version in statements]
        self.assertTrue(read)
        bullet = [one for one in statements[read[0]] if pair in one]
        lines = [line.strip() for one in [CHANGELOG_PATH] + here
                 for line in read_project_file(one).splitlines()]

        self.assertEqual(len(bullet), 1)
        self.assertNotIn(bullet[0], lines)

    def test_a_number_prose_wrapped_onto_a_line_opens_nothing(self):
        # the 1.0.0a9 entry writes `  collected 0/9` at 20 columns and
        # the 20 wraps onto a line of its own, so a reader taking every
        # numbered line for a list item splits that paragraph at it and
        # hands the pairing check two halves of one sentence. Markdown
        # lets a numbered item interrupt a paragraph only where it is
        # numbered 1
        split = [one[:60] for lines in changelog_statements().values()
                 for one in lines
                 if re.match(r'\d+\.\s', one) and not one.startswith('1. ')]

        self.assertEqual(split, [],
                         'each of these opens with a figure the line '
                         'above ran out of room for, and is the tail of '
                         'the statement it was split off')

    def test_a_fenced_bullet_is_no_statement_of_the_entry_round_it(self):
        # CONTRIBUTING.md shows a contributor a worked entry, so a fence
        # holding a `## ` heading and a bullet under it is a shape this
        # file can come to carry. changelog_entries() has always skipped
        # the fenced heading, so the fence opens no entry of its own -
        # and reading the fences on that side only was worse than reading
        # them on neither, because the bullet was then appended to the
        # entry the fence sits inside. That entry answered for a count no
        # entry in the file ever stated
        statements = self.written(
            '# Changelog',
            '',
            '## [1.0.0a14] - 2026-11-06',
            '',
            '### Fixed',
            '',
            '- a bullet this entry really does carry',
            '',
            'Write your own entry like this:',
            '',
            '```markdown',
            '## [1.0.0a6] - 2026-10-20',
            '',
            '- `QUEST_CONTROLS_LINE` is 42 characters',
            '```')

        self.assertEqual(statements['1.0.0a14'],
                         ['- a bullet this entry really does carry',
                          'Write your own entry like this:'])
        self.assertFalse(states_the_count(statements['1.0.0a14'],
                                          'QUEST_CONTROLS_LINE', '42'))
        self.assertEqual(entries_stating(statements,
                                         'QUEST_CONTROLS_LINE', '42'), [])

    def test_a_fenced_heading_opens_no_entry(self):
        # the other half of the same reading, held here rather than left
        # to changelog_entries() alone: the example's version must not
        # become a key, or a claim crediting it would be settled by an
        # entry the file does not have
        statements = self.written(
            '## [1.0.0a14] - 2026-11-06',
            '',
            '- the one bullet this entry carries',
            '',
            '```markdown',
            '## [9.9.9] - 2026-01-01',
            '',
            '- the shape of an entry',
            '```')

        self.assertEqual(list(statements), ['1.0.0a14'])
        self.assertNotIn('9.9.9', statements)

    def test_a_fence_closes_the_statement_running_into_it(self):
        # the prose introducing a block is a statement of the entry and
        # the block is not part of it, the way a blank line ends one.
        # The paragraph below the fence opens a statement of its own
        statements = self.written(
            '## [1.0.0a14] - 2026-11-06',
            '',
            'the paragraph that introduces the block',
            '```text',
            'py_maze --algorithm prim',
            '```',
            'the paragraph that follows it')

        self.assertEqual(statements['1.0.0a14'],
                         ['the paragraph that introduces the block',
                          'the paragraph that follows it'])


class TestCountPairingReading(unittest.TestCase):
    # the three rules states_the_count() and entries_stating() rest on
    # that this project's own prose never reaches, so that a green run
    # executed none of them
    #
    # Every statement in CHANGELOG.md that pairs a constant with a count
    # names the constant first; nothing in the file stands anywhere near
    # the edge of CLAIM_SPREAD; and entries_stating() is only called once
    # a claim has already failed, which on a passing run never happens.
    # Each of the three was taken out in turn before this class existed
    # and the whole suite still passed - the count-first half of the
    # pattern deleted, CLAIM_SPREAD moved from 120 to 400, and
    # entries_stating() made to answer the empty list. Each of the three
    # fails here now, which is what the class is for
    #
    # The statements here are written rather than read off the file, for
    # the reason TestCreditedClaimReading writes its own files: a rule
    # the repository's prose does not exercise can only be exercised by
    # prose written for it

    NAME = 'QUEST_CONTROLS_LINE'

    # entries as changelog_statements() keys them, newest first, which is
    # the order the file is written in. The versions and the pairing are
    # this project's own, because that pairing is the one the reader
    # exists for, and each statement is cut to the clause that carries it
    #
    # This is code and not a comment, so credited_claims() does not read
    # it. A comment here pairing the constant with the count would be
    # read as a claim of its own, the way the prose explaining the reader
    # was until it was written to name no count
    STATEMENTS = {
        None: ['the preamble above the first entry, which pairs '
               'QUEST_CONTROLS_LINE with 79 characters and answers for '
               'no version at all'],
        '1.0.0a14': ['- an entry that says nothing about the foot'],
        '1.0.0a13': ['- the comment named 1.0.0a7 as where '
                     'QUEST_CONTROLS_LINE lost the word "Press" to reach '
                     '79 characters, which is the 1.0.0a6 change'],
        '1.0.0a12': ['- every answer is now written to fit inside '
                     'QUEST_CONTROLS_LINE and its 79 characters'],
        '1.0.0a6': ['- QUEST_CONTROLS_LINE is 79 characters rather than '
                    '88, naming its keys without the word "Press"'],
    }

    # a second set, for the one thing STATEMENTS cannot show. Its three
    # versions sort with 1.0.0a6 last by luck - `1` sorts below `6`, so
    # both two-digit versions fall above it - and the earliest is read
    # off the end of the list, so a text sort names the right entry there
    # anyway. A reader could take from that that the order never reaches
    # the verdict. Two single-digit versions is where it does
    NEIGHBOURS = {
        '1.0.0a3': ['- the foot was left alone, and QUEST_CONTROLS_LINE '
                    'is still 79 characters'],
        '1.0.0a2': ['- QUEST_CONTROLS_LINE is 79 characters rather than '
                    '88, naming its keys without the word "Press"'],
    }

    def spanning(self, width, count_first=False):
        # a statement pairing the constant with a count across a gap of
        # exactly that many characters
        #
        # The gap opens and closes on a space because the pattern asks
        # for a word boundary either side of the pair, and a letter
        # against the constant's last character is not one. A gap built
        # out of letters alone reads as unpaired at every width, which
        # says nothing at all about CLAIM_SPREAD
        #
        # Args:
        #     width: How many characters stand between the two
        #     count_first: Write the count ahead of the constant
        #
        # Returns:
        #     str: The statement

        gap = ' ' + 'x' * (width - 2) + ' '
        if count_first:
            return '79 characters%s%s' % (gap, self.NAME)

        return '%s%s79 characters' % (self.NAME, gap)

    def test_a_statement_writing_the_constant_first_pairs_them(self):
        # the half of the pattern this project's entries do write, kept
        # beside the other so the two read as the one rule they are
        self.assertTrue(states_the_count(
            ['- QUEST_CONTROLS_LINE is 79 characters rather than 88'],
            self.NAME, '79'))

    def test_a_statement_writing_the_count_first_pairs_them(self):
        # the half no entry in this file reaches. An entry is as free to
        # write "runs to 79 characters now that QUEST_CONTROLS_LINE
        # names" as to write it the other way about, and the alternative
        # could have been deleted without a test saying so
        self.assertTrue(states_the_count(
            ['- the foot runs to 79 characters now that '
             'QUEST_CONTROLS_LINE names its keys without the word '
             '"Press"'], self.NAME, '79'))

    def test_the_spread_is_the_figure_the_reader_was_fitted_with(self):
        # the two tests below read CLAIM_SPREAD, so they pin which side
        # of the boundary each span falls on and follow the figure
        # wherever it goes - moved to 400 they both still pass. The
        # figure came off the prototype rather than from anything
        # derived, so this is what holds it: raising it is a decision
        # somebody takes on purpose rather than a number that drifts
        #
        # Lowering it is held here too, because an equality fails in
        # both directions. That side used to be credited to
        # test_the_entry_the_anchored_claim_credits_states_it, which
        # covers far less of it than the credit read: the one pairing
        # the file really carries writes its two ends a handful of
        # characters apart, so a spread has to fall below that handful
        # before it cannot span them. The statements this class writes
        # reach further, and the tests reading them catch the lower part
        # of what is left - the rest is caught by this assertion alone
        self.assertEqual(CLAIM_SPREAD, 120)

    def test_a_pair_exactly_claim_spread_apart_is_one_claim(self):
        for count_first in (False, True):
            with self.subTest(count_first=count_first):
                self.assertTrue(states_the_count(
                    [self.spanning(CLAIM_SPREAD, count_first)],
                    self.NAME, '79'))

    def test_a_pair_one_character_further_apart_is_not(self):
        # the boundary from the other side. CLAIM_SPREAD came off the
        # prototype rather than from anything derived, so what the figure
        # is worth is that the reader is held to it exactly
        for count_first in (False, True):
            with self.subTest(count_first=count_first):
                self.assertFalse(states_the_count(
                    [self.spanning(CLAIM_SPREAD + 1, count_first)],
                    self.NAME, '79'))

    def test_a_pair_split_across_two_statements_is_neither(self):
        # the spread is read inside one statement, so the two ends of a
        # long bullet say nothing about each other however near the
        # statements holding them sit
        #
        # The first of these names the constant and the second carries
        # the count, well inside the spread of each other once the two
        # are joined. That is what makes this a test of the span rather
        # than of the pattern: a reader given the statements joined
        # pairs them and this fails, where a pair neither statement
        # holds half of would answer False for the name being absent and
        # say nothing about how far the span reaches
        #
        # So the joining is asserted here too, and it is not a second
        # reading of the same thing. "Well inside the spread" is a fact
        # about this fixture's own wording rather than about the reader,
        # and the margin is finite: the two ends stand 71 characters
        # apart joined, against a CLAIM_SPREAD of 120, so a first
        # statement 50 characters longer carries them past it. A
        # rewording of that size would send this test back to passing
        # for the span being too narrow while it still read as a test of
        # the statement boundary
        split = ['- QUEST_CONTROLS_LINE names its keys without the word '
                 '"Press"',
                 '- the foot of a quest maze is 79 characters']

        self.assertFalse(states_the_count(split, self.NAME, '79'))
        self.assertTrue(states_the_count([' '.join(split)],
                                         self.NAME, '79'))

    def test_a_count_the_entry_does_not_state_pairs_with_nothing(self):
        # the 1.0.0a6 statement writes 88 as the length the constant
        # left behind, not as a length it has, so nothing counts it
        self.assertFalse(states_the_count(self.STATEMENTS['1.0.0a6'],
                                          self.NAME, '88'))

    def test_every_entry_pairing_them_is_named(self):
        self.assertEqual(entries_stating(self.STATEMENTS, self.NAME, '79'),
                         ['1.0.0a13', '1.0.0a12', '1.0.0a6'])

    def test_the_entries_are_named_in_the_order_the_file_writes_them(self):
        # newest first, which is the file's order and not the versions'
        # text order. This is read for a failure message whose one job is
        # to send a reader to the right entry
        stating = entries_stating(self.STATEMENTS, self.NAME, '79')

        self.assertEqual(stating, [version for version in self.STATEMENTS
                                   if version in stating])

    def test_the_preamble_is_no_entry_and_states_nothing(self):
        # the statements above the first heading are keyed under None,
        # which is no version and answers for none, however squarely
        # they pair the two
        self.assertEqual(entries_stating({None: self.STATEMENTS[None]},
                                         self.NAME, '79'), [])

    def test_the_settling_entry_is_the_earliest_to_state_the_pair(self):
        # 1.0.0a6 records the shortening. 1.0.0a12 and 1.0.0a13 restate
        # the pairing - one fitting an answer inside the line, one
        # correcting the version credited for it - and neither settles it
        self.assertEqual(settling_entry(self.STATEMENTS, self.NAME, '79'),
                         '1.0.0a6')

    def test_a_text_sort_would_name_a_restating_entry_instead(self):
        # why the earliest is read off the file's order. `1.0.0a12` and
        # `1.0.0a13` sort below `1.0.0a6` as text, so the first of a
        # sorted list is an entry that only mentions the pairing
        stating = entries_stating(self.STATEMENTS, self.NAME, '79')

        self.assertEqual(sorted(stating)[0], '1.0.0a12')
        self.assertEqual(stating[-1], '1.0.0a6')

    def test_a_pair_no_entry_states_is_settled_by_nothing(self):
        self.assertIsNone(settling_entry(self.STATEMENTS, self.NAME, '88'))

    def test_the_file_order_is_what_decides_which_entry_settles_it(self):
        # 1.0.0a2 records the change and 1.0.0a3 says the line was left
        # alone, so the earlier of the two settles the claim. Sorted as
        # text they come back the other way up, and the entry read off
        # the end of the list is then the one that only restates it -
        # which is the verdict going wrong rather than a message reading
        # oddly
        self.assertEqual(settling_entry(self.NEIGHBOURS, self.NAME, '79'),
                         '1.0.0a2')
        self.assertEqual(sorted(self.NEIGHBOURS)[-1], '1.0.0a3')


def finish_quest(grid, quest):
    # play a quest maze through without a keyboard: open every box that
    # can be reached, unlock every door the items opened, and go round
    # again until the exit is reachable or nothing more will open
    #
    # Args:
    #     grid: 2D list of booleans (True = wall, False = path)
    #     quest: The Quest laid into it, which is played to the end
    #
    # Returns:
    #     bool: True when the exit was reached

    start = py_maze.find_entrance(grid)
    way_out = py_maze.find_exit(grid)

    while True:
        reached = py_maze.reachable(grid, start, quest.closed_doors())
        for cell in sorted(reached):
            quest.open_box(cell)

        if way_out in reached:
            return True

        opened = [cell for cell in quest.closed_doors()
                  if quest.doors[cell] in quest.carried
                  and any(side in reached for side
                          in py_maze.open_neighbors(grid, *cell))]
        if not opened:
            return False

        for cell in opened:
            quest.unlock(cell)


class TestReachable(unittest.TestCase):
    # the flood fill a door needs: a shut cell is one the player cannot
    # walk through, however open the corridors beyond it are

    def setUp(self):
        self.grid = grid_from_strings(TestMazeGame.MAZE)

    def test_nothing_shut_reaches_every_open_cell(self):
        self.assertEqual(py_maze.reachable(self.grid, (1, 0)),
                         set(py_maze.open_cells(self.grid)))

    def test_a_shut_cell_cuts_off_what_is_behind_it(self):
        reached = py_maze.reachable(self.grid, (1, 0), [(3, 2)])

        self.assertEqual(reached, {(1, 0), (1, 1), (2, 1), (3, 1)})
        self.assertNotIn(py_maze.find_exit(self.grid), reached)

    def test_a_shut_start_is_still_where_the_walk_begins(self):
        # a shut cell is one the player cannot walk *into*. Standing on
        # one is not being stuck on it, so the walk leaves it the way
        # it leaves any other cell
        self.assertEqual(py_maze.reachable(self.grid, (1, 0), [(1, 0)]),
                         set(py_maze.open_cells(self.grid)))

    def test_a_start_that_is_not_an_open_cell_reaches_nothing(self):
        for start in ((0, 0), (99, 99), (-1, 0)):
            with self.subTest(start=start):
                self.assertEqual(py_maze.reachable(self.grid, start), set())


class TestDoorCells(unittest.TestCase):
    # where a quest shuts the route, which is evenly along it

    ROUTE = [(x, 0) for x in range(9)]

    def test_the_doors_are_spaced_along_the_route(self):
        self.assertEqual(py_maze.door_cells(self.ROUTE, 3),
                         [(2, 0), (4, 0), (6, 0)])

    def test_neither_end_of_the_route_is_ever_shut(self):
        for stages in range(1, py_maze.MAX_QUEST_STAGES + 1):
            with self.subTest(stages=stages):
                chosen = py_maze.door_cells(self.ROUTE, stages)

                self.assertNotIn(self.ROUTE[0], chosen)
                self.assertNotIn(self.ROUTE[-1], chosen)
                self.assertEqual(len(chosen), len(set(chosen)))

    def test_a_short_route_gets_as_many_doors_as_it_has_room_for(self):
        chosen = py_maze.door_cells([(x, 0) for x in range(4)], 9)

        self.assertEqual(len(chosen), len(set(chosen)))
        self.assertLess(len(chosen), 9)

    def test_a_route_with_no_room_at_all_gets_none(self):
        self.assertEqual(py_maze.door_cells([(1, 0), (1, 1)], 3), [])


class TestPlaceQuest(unittest.TestCase):
    # a chain laid into a maze that already exists, which can always be
    # finished and never before the stage it belongs to

    def quest(self, seed=2024, stages=3, width=6, height=6, **extra):
        grid = py_maze.MazeGenerator(width, height, seed=seed).generate()

        return grid, py_maze.place_quest(grid, stages,
                                         random.Random(seed), **extra)

    def test_it_lays_the_stages_it_was_asked_for(self):
        _, quest = self.quest()

        self.assertEqual(quest.stages, 3)
        self.assertEqual(sorted(quest.doors.values()), [1, 2, 3])
        self.assertEqual(sorted(quest.boxes.values()), [1, 2, 3])

    def test_a_door_and_a_box_never_share_a_cell(self):
        _, quest = self.quest(stages=py_maze.MAX_QUEST_STAGES, width=16,
                              height=20)

        self.assertEqual(set(quest.doors) & set(quest.boxes), set())

    def test_the_maze_itself_is_left_exactly_as_it_was(self):
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        before = [row[:] for row in grid]
        py_maze.place_quest(grid, 3, random.Random(2024))

        self.assertEqual(grid, before)

    def test_every_door_and_box_stands_on_a_cell_that_can_be_walked(self):
        grid, quest = self.quest()

        for cell in list(quest.doors) + list(quest.boxes) + [quest.guide]:
            with self.subTest(cell=cell):
                self.assertFalse(grid[cell[1]][cell[0]])

    def test_the_exit_cannot_be_reached_before_a_door_is_opened(self):
        grid, quest = self.quest()
        reached = py_maze.reachable(grid, py_maze.find_entrance(grid),
                                    quest.closed_doors())

        self.assertNotIn(py_maze.find_exit(grid), reached)

    def test_the_first_box_is_reachable_before_anything_is_opened(self):
        grid, quest = self.quest()
        reached = py_maze.reachable(grid, py_maze.find_entrance(grid),
                                    quest.closed_doors())
        first = [cell for cell, item in quest.boxes.items() if item == 1]

        self.assertEqual(len(first), 1)
        self.assertIn(first[0], reached)

    def test_a_quest_can_always_be_finished(self):
        # the whole promise of the placement: every box is hidden in the
        # part of the maze that is reachable at the time it is wanted
        for seed in range(1, 21):
            for stages in (1, 3, 5):
                with self.subTest(seed=seed, stages=stages):
                    grid, quest = self.quest(seed=seed, stages=stages,
                                             width=9, height=11)

                    self.assertTrue(finish_quest(grid, quest))

    def test_the_same_seed_hides_the_boxes_in_the_same_places(self):
        first = self.quest()[1]
        again = self.quest()[1]

        self.assertEqual(first.boxes, again.boxes)
        self.assertEqual(first.doors, again.doors)
        self.assertEqual(first.guide, again.guide)

    def test_the_guide_waits_on_the_route_just_inside_the_entrance(self):
        grid, quest = self.quest()

        self.assertEqual(quest.guide, py_maze.solve_maze(grid)[1])

    def test_a_quest_shortened_to_what_fitted_keeps_its_own_promise(self):
        # the branch below, reached through the front door for once:
        # patching nothing, laying a quest into a maze that has room
        # for it, so the assertions here are the ones the shortening
        # has to go on meeting
        _, quest = self.quest()

        self.assertEqual(sorted(quest.doors.values()),
                         list(range(1, quest.stages + 1)))
        self.assertEqual(sorted(quest.boxes.values()),
                         sorted(quest.doors.values()))

    def test_nothing_is_laid_on_a_cell_a_pickup_is_already_on(self):
        grid = py_maze.MazeGenerator(9, 11, seed=2024).generate()
        collectibles = py_maze.place_collectibles(grid, 20,
                                                  random.Random(2024))
        quest = py_maze.place_quest(grid, 3, random.Random(2024),
                                    taken=collectibles)

        self.assertEqual(set(quest.boxes) & collectibles, set())
        self.assertNotIn(quest.guide, collectibles)

    def test_a_maze_with_no_way_through_has_no_quest_to_lay(self):
        self.assertIsNone(py_maze.place_quest(
            grid_from_strings(UNSOLVABLE_SAVE.splitlines()[1:]), 3))

    def test_a_quest_of_no_stages_is_no_quest(self):
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        self.assertIsNone(py_maze.place_quest(grid, 0))

    def test_a_route_too_short_to_shut_leaves_no_quest(self):
        self.assertIsNone(py_maze.place_quest(
            grid_from_strings(["* *", "*  "]), 3))


class TestPlaceQuestWithNoRoomForALaterBox(unittest.TestCase):
    # place_quest has a branch for the stage it cannot hide a box for:
    # it drops that door and every later one, leaving the stages that
    # did fit rather than a chain with a break in it. Nothing reaches
    # it by accident - over 6,021 quests laid across seeds 1 to 299,
    # sizes 3x3 to 16x20 and 1, 3, 5 and 9 stages, box_spot never once
    # answered None - so the condition is made here rather than hunted
    # for, and the branch that decides whether a small maze gets a
    # playable quest or an unfinishable one is finally executed

    STAGES = 5

    def shortened(self, cut, seed=2024, width=9, height=11):
        # lay a quest whose box for one stage has nowhere to go
        #
        # box_spot is answered None on its `cut`th call rather than on a
        # named stage, which is the same thing: place_quest walks the
        # doors in stage order, so the nth call is stage n
        #
        # Args:
        #     cut: The stage there is no room to hide a box for,
        #         counted from 1
        #
        # Returns:
        #     tuple: (the grid, the quest laid into it, the calls made)

        grid = py_maze.MazeGenerator(width, height, seed=seed).generate()
        real = py_maze.quest.box_spot
        calls = []

        def spot(*args):
            calls.append(args)
            return None if len(calls) == cut else real(*args)

        with mock.patch.object(py_maze.quest, 'box_spot', side_effect=spot):
            quest = py_maze.place_quest(grid, self.STAGES,
                                        random.Random(seed))

        return grid, quest, calls

    def test_the_branch_is_not_reached_while_there_is_room(self):
        # the premise: this maze has room for all five stages, so the
        # shortening below is the patch's doing and not the maze's
        _, quest, calls = self.shortened(cut=0)

        self.assertEqual(quest.stages, self.STAGES)
        self.assertEqual(len(calls), self.STAGES)

    def test_it_gives_up_at_the_stage_it_cannot_hide_a_box_for(self):
        # and asks for no later one: the chain ends there
        for cut in range(2, self.STAGES + 1):
            with self.subTest(cut=cut):
                _, _, calls = self.shortened(cut)

                self.assertEqual(len(calls), cut)

    def test_the_doors_left_are_numbered_from_one_with_no_gap(self):
        for cut in range(2, self.STAGES + 1):
            with self.subTest(cut=cut):
                _, quest, _ = self.shortened(cut)

                self.assertEqual(sorted(quest.doors.values()),
                                 list(range(1, cut)))

    def test_every_door_left_has_the_box_that_opens_it(self):
        for cut in range(2, self.STAGES + 1):
            with self.subTest(cut=cut):
                _, quest, _ = self.shortened(cut)

                self.assertEqual(sorted(quest.boxes.values()),
                                 sorted(quest.doors.values()))
                self.assertEqual(quest.stages, cut - 1)

    def test_a_door_and_a_box_still_never_share_a_cell(self):
        for cut in range(2, self.STAGES + 1):
            with self.subTest(cut=cut):
                _, quest, _ = self.shortened(cut)

                self.assertEqual(set(quest.doors) & set(quest.boxes), set())

    def test_the_shortened_quest_can_still_be_walked_to_the_end(self):
        # what the docstring promises, and the only thing that says the
        # dropped doors left a chain rather than a break in one
        for cut in range(2, self.STAGES + 1):
            with self.subTest(cut=cut):
                grid, quest, _ = self.shortened(cut)

                self.assertTrue(finish_quest(grid, quest))

    def test_the_exit_is_still_shut_until_a_door_is_opened(self):
        # a quest shortened to nothing worth playing would pass every
        # assertion above it and gate nothing at all
        for cut in range(2, self.STAGES + 1):
            with self.subTest(cut=cut):
                grid, quest, _ = self.shortened(cut)
                reached = py_maze.reachable(grid,
                                            py_maze.find_entrance(grid),
                                            quest.closed_doors())

                self.assertNotIn(py_maze.find_exit(grid), reached)

    def test_no_room_for_the_first_box_leaves_no_quest_at_all(self):
        # every door goes, and a maze with no doors in it is a maze
        # with nothing to do rather than a quest of nothing
        _, quest, calls = self.shortened(cut=1)

        self.assertIsNone(quest)
        self.assertEqual(len(calls), 1)

    def test_the_fallback_region_is_tried_before_the_stage_is_given_up(self):
        # box_spot is asked for a spot in the part of the maze this
        # stage opened, and where that is empty for the whole of what
        # the player can reach. A stage is only dropped once both have
        # come back with nothing, so the second argument is a region
        # rather than an empty set every time it is asked
        _, _, calls = self.shortened(cut=0)

        for stage, (_, candidates, _) in enumerate(calls, start=1):
            with self.subTest(stage=stage):
                self.assertTrue(candidates)

    def test_a_stage_that_opened_nothing_new_hides_its_box_anywhere(self):
        # the fallback above the branch, which no real maze has reached
        # either: where a stage opens no fresh cell to hide a box in,
        # the box goes anywhere the player can already get to rather
        # than the stage being dropped. reachable is held still so
        # every stage opens exactly what the stage before it did, which
        # is the only way the first half of that expression empties -
        # so a non-empty candidate set here is the second half of it
        grid = py_maze.MazeGenerator(9, 11, seed=2024).generate()
        whole = py_maze.reachable(grid, py_maze.find_entrance(grid))
        real = py_maze.quest.box_spot
        asked = []

        def spot(grid_, candidates, rng):
            asked.append(set(candidates))
            return real(grid_, candidates, rng)

        with mock.patch.object(py_maze.quest, 'reachable',
                               return_value=whole), \
                mock.patch.object(py_maze.quest, 'box_spot',
                                  side_effect=spot):
            quest = py_maze.place_quest(grid, self.STAGES,
                                        random.Random(2024))

        # no stage was dropped, so every one of them found a spot
        self.assertEqual(quest.stages, self.STAGES)
        self.assertEqual(len(asked), self.STAGES)

        for stage, candidates in enumerate(asked[1:], start=2):
            with self.subTest(stage=stage):
                self.assertTrue(candidates)


class TestQuestInventory(unittest.TestCase):
    # the doors, the boxes and what is being carried

    def setUp(self):
        self.quest = py_maze.Quest(boxes={(1, 1): 1, (5, 5): 2},
                                   doors={(2, 2): 1, (6, 6): 2},
                                   guide=(1, 0))

    def test_an_empty_quest_is_finished_before_it_starts(self):
        empty = py_maze.Quest()

        self.assertEqual(empty.stages, 0)
        self.assertTrue(empty.finished())
        self.assertIsNone(empty.stage())
        self.assertIsNone(empty.target())
        self.assertIsNone(empty.guide)

    def test_a_door_whose_item_is_not_carried_shuts_the_way(self):
        self.assertFalse(self.quest.unlock((2, 2)))
        self.assertEqual(self.quest.opened, set())

    def test_a_cell_with_no_door_on_it_is_walked_through(self):
        self.assertTrue(self.quest.unlock((3, 3)))

    def test_carrying_the_item_opens_the_door_and_keeps_it_open(self):
        self.quest.open_box((1, 1))

        self.assertTrue(self.quest.unlock((2, 2)))
        self.assertEqual(self.quest.opened, {(2, 2)})
        self.assertEqual(self.quest.closed_doors(), [(6, 6)])

        # the item is kept rather than spent, so the door stays open
        self.assertTrue(self.quest.unlock((2, 2)))
        self.assertEqual(self.quest.carried, {1})

    def test_a_box_is_opened_once(self):
        self.assertEqual(self.quest.open_box((1, 1)), 1)
        self.assertIsNone(self.quest.open_box((1, 1)))
        self.assertEqual(self.quest.boxes, {(5, 5): 2})

    def test_a_cell_with_no_box_on_it_hands_nothing_over(self):
        self.assertIsNone(self.quest.open_box((4, 4)))
        self.assertEqual(self.quest.carried, set())

    def test_the_doors_are_listed_shut_and_in_reading_order(self):
        self.assertEqual(self.quest.closed_doors(), [(2, 2), (6, 6)])

    def test_the_stage_is_the_lowest_door_still_shut(self):
        self.assertEqual(self.quest.stage(), 1)
        self.quest.carried.add(1)
        self.quest.unlock((2, 2))

        self.assertEqual(self.quest.stage(), 2)
        self.assertFalse(self.quest.finished())

    def test_the_target_is_the_box_first_and_then_the_door(self):
        self.assertEqual(self.quest.target(), (1, 1))
        self.quest.open_box((1, 1))

        self.assertEqual(self.quest.target(), (2, 2))

    def test_there_is_nothing_left_to_point_at_once_it_is_done(self):
        for cell in ((1, 1), (5, 5)):
            self.quest.open_box(cell)
        for cell in ((2, 2), (6, 6)):
            self.quest.unlock(cell)

        self.assertTrue(self.quest.finished())
        self.assertIsNone(self.quest.target())
        self.assertIn('every door is open', self.quest.task())

    def test_the_task_names_the_item_the_errand_is_about(self):
        self.assertIn('item 1', self.quest.task())
        self.quest.open_box((1, 1))

        self.assertIn('item 1', self.quest.task())
        self.assertIn('carrying', self.quest.task())

    def test_no_task_it_gives_says_where_the_exit_is(self):
        # a second kind of hint rather than a second way to ask for the
        # first, which is what the roadmap item asked for
        self.quest.open_box((1, 1))
        said = [py_maze.Quest().task(), self.quest.task()]
        self.quest.unlock((2, 2))
        said.append(self.quest.task())

        for task in said:
            with self.subTest(task=task):
                self.assertNotIn('exit', task)

    def test_what_is_drawn_is_the_shut_doors_and_the_boxes_left(self):
        doors, boxes, guide = self.quest.drawn()

        self.assertEqual(doors, [(2, 2), (6, 6)])
        self.assertEqual(boxes, {(1, 1), (5, 5)})
        self.assertEqual(guide, (1, 0))

        self.quest.open_box((1, 1))
        self.quest.unlock((2, 2))
        doors, boxes, _ = self.quest.drawn()

        self.assertEqual(doors, [(6, 6)])
        self.assertEqual(boxes, {(5, 5)})


class TestQuestOverlay(unittest.TestCase):
    # the three markers a quest adds to a maze

    def test_it_draws_each_of_the_three_with_its_own_marker(self):
        drawn = py_maze.maze_lines(
            grid_from_strings(TestMazeGame.MAZE),
            py_maze.quest_overlay([(3, 2)], [(2, 1)], (1, 1)))

        self.assertEqual(drawn, [
            "* ***",
            "*%s%s *" % (py_maze.GUIDE_MARKER, py_maze.BOX_MARKER),
            "***%s*" % py_maze.DOOR_MARKER,
            "*   *",
            "*** *",
        ])

    def test_nothing_to_draw_is_no_overlay_at_all(self):
        self.assertEqual(py_maze.quest_overlay(), [])
        self.assertEqual(py_maze.quest_overlay([], [], None), [])

    def test_every_marker_a_quest_draws_is_its_own_character(self):
        quest_markers = (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                         py_maze.GUIDE_MARKER)
        others = (py_maze.WALL_MARKER, py_maze.OPEN_MARKER,
                  py_maze.PLAYER_MARKER, py_maze.SOLUTION_MARKER,
                  py_maze.COLLECTIBLE_MARKER, py_maze.CHASER_MARKER,
                  py_maze.HINT_MARKER, py_maze.VISITED_MARKER)

        self.assertEqual(len(set(quest_markers)), 3)
        self.assertEqual(set(quest_markers) & set(others), set())
        self.assertEqual(set(quest_markers) & set(py_maze.SAVE_CHARS), set())


class TestQuestGame(unittest.TestCase):
    # the game with a quest in it: the same grid, the same renderer and
    # the same key loop, played with the way on shut

    def setUp(self):
        self.grid = grid_from_strings(TestMazeGame.MAZE)
        self.quest = py_maze.Quest(boxes={(2, 1): 1}, doors={(3, 2): 1},
                                   guide=(1, 1))
        self.game = py_maze.MazeGame(self.grid, quest=self.quest)

    def walk(self, *steps):
        # move the player a step at a time, reporting what each returned
        return [self.game.move_player(dx, dy) for dx, dy in steps]

    def test_the_plain_game_has_no_quest_in_it(self):
        plain = py_maze.MazeGame(self.grid)

        self.assertIsNone(plain.quest)
        self.assertEqual(plain.inventory(), (0, 0))
        self.assertIsNone(plain.open_box())
        self.assertEqual(plain.show_quest_hint(), [])
        self.assertEqual(plain.controls(), py_maze.CONTROLS_LINE)

    def test_a_shut_door_refuses_the_step_and_counts_no_move(self):
        # the box is taken out of the maze, so the way to the door can
        # be walked without the item that opens it being picked up
        self.quest.boxes = {}
        self.walk((0, 1), (1, 0), (1, 0))
        moves = self.game.moves

        self.assertFalse(self.game.move_player(0, 1))
        self.assertEqual(self.game.player_cell(), (3, 1))
        self.assertEqual(self.game.moves, moves)

    def test_walking_onto_a_box_puts_what_is_in_it_in_the_inventory(self):
        self.walk((0, 1), (1, 0))

        self.assertEqual(self.game.player_cell(), (2, 1))
        self.assertEqual(self.quest.carried, {1})
        self.assertEqual(self.quest.boxes, {})
        self.assertEqual(self.game.inventory(), (1, 1))

    def test_the_door_opens_once_its_item_is_being_carried(self):
        walked = self.walk((0, 1), (1, 0), (1, 0), (0, 1))

        self.assertEqual(walked, [True, True, True, True])
        self.assertEqual(self.game.player_cell(), (3, 2))
        self.assertEqual(self.quest.opened, {(3, 2)})
        self.assertEqual(self.quest.closed_doors(), [])

    def test_a_box_on_the_entrance_is_handed_over_before_the_first_move(self):
        started = py_maze.MazeGame(
            self.grid, quest=py_maze.Quest(boxes={(1, 0): 1},
                                           doors={(3, 2): 1}))

        self.assertEqual(started.quest.carried, {1})

    def test_the_tally_under_the_maze_counts_the_inventory(self):
        self.assertIn('items 0/1', self.game.status())
        self.walk((0, 1), (1, 0))

        self.assertIn('items 1/1', self.game.status())

    def test_a_game_with_no_quest_tallies_no_inventory(self):
        self.assertNotIn('items', py_maze.MazeGame(self.grid).status())

    def test_the_summary_reports_what_was_carried_out(self):
        self.walk((0, 1), (1, 0))

        self.assertIn('Items: 1 of 1', self.game.summary())
        self.assertEqual([line for line in py_maze.MazeGame(
            self.grid).summary() if line.startswith('Items:')], [])

    def test_the_controls_line_names_the_key_the_guide_answers_on(self):
        self.assertEqual(self.game.controls(), py_maze.QUEST_CONTROLS_LINE)
        self.assertIn("'n'", py_maze.QUEST_CONTROLS_LINE)
        self.assertEqual(self.game.frame()[-1], py_maze.QUEST_CONTROLS_LINE)

    def test_the_frame_draws_the_door_the_box_and_the_guide(self):
        frame = '\n'.join(self.game.frame())

        for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertIn(marker, frame)

    def test_an_opened_door_and_an_emptied_box_stop_being_drawn(self):
        self.walk((0, 1), (1, 0), (1, 0), (0, 1))
        frame = '\n'.join(self.game.frame())

        self.assertNotIn(py_maze.DOOR_MARKER, frame)
        self.assertNotIn(py_maze.BOX_MARKER, frame)


class TestTheGuide(unittest.TestCase):
    # the hint-giving character: a second kind of hint, on a key of its
    # own, shown the way the solution hint already is

    SIZE = terminal_size(80, 24)

    def setUp(self):
        self.grid = grid_from_strings(TestMazeGame.MAZE)
        self.quest = py_maze.Quest(boxes={(2, 1): 1}, doors={(3, 2): 1},
                                   guide=(1, 1))
        self.clock = FakeClock()
        self.game = py_maze.MazeGame(self.grid, quest=self.quest,
                                     clock=self.clock)

    def ask(self):
        # Returns:
        #     tuple: (highlighted cells, what was drawn, sleep mock)

        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(time, 'sleep') as sleep, \
                contextlib.redirect_stdout(stdout):
            shown = self.game.show_quest_hint()

        return shown, stdout.getvalue(), sleep

    def end(self, banner=py_maze.QUIT_MESSAGE):
        # print an ending over the frame, on a console that can be
        # drawn on by row, which is where the frame is redrawn under it
        #
        # Returns:
        #     str: Everything the redraw and the ending wrote

        stdout = io.StringIO()
        with mock.patch.object(py_maze.game, 'terminal_size',
                               return_value=self.SIZE), \
                mock.patch.object(py_maze.game, 'ansi_enabled',
                                  return_value=True), \
                mock.patch.object(self.game, 'clear_screen'), \
                contextlib.redirect_stdout(stdout):
            self.game.print_ending(self.game.ending(banner))

        return stdout.getvalue()

    def spoken(self, keys):
        # play the keys through and report what the guide was saying on
        # every frame the game drew
        #
        # Returns:
        #     list: self.quest_message as each render was reached, so a
        #     sentence drawn after the errand it names was finished is
        #     an entry that should have been None

        said = []
        render = self.game.render

        def recording(*args, **named):
            said.append(self.game.quest_message)
            return render(*args, **named)

        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(self.game, 'render',
                                  side_effect=recording), \
                mock.patch.object(self.game, 'get_key', side_effect=keys), \
                mock.patch.object(time, 'sleep'), \
                contextlib.redirect_stdout(stdout):
            self.game.play()

        return said

    def test_it_points_at_the_box_the_errand_is_about(self):
        shown, drawn, _ = self.ask()

        self.assertEqual(shown, [(2, 1)])
        self.assertIn("*%s%s *" % (py_maze.GUIDE_MARKER,
                                   py_maze.HINT_MARKER), drawn)

    def test_it_points_at_the_door_once_the_item_is_carried(self):
        self.quest.open_box((2, 1))

        self.assertEqual(self.ask()[0], [(3, 2)])

    def test_the_cell_it_lights_is_only_up_for_a_moment(self):
        # the cell keeps the moment a solution hint has, and keeps it
        # on a sleep as that one does: a lit cell is read at a glance,
        # and a glance is what it is given
        _, _, sleep = self.ask()

        sleep.assert_called_once_with(py_maze.HINT_SECONDS)
        self.assertEqual(self.game.hint_cells, set())

    def test_the_answer_outlasts_the_cell_rather_than_sharing_its_moment(self):
        # the answer is a sentence rather than a cell, so it is still
        # up once the cell has gone - and it is not a second sleep
        # holding it there, which would stop the game for as long as it
        # took to read
        _, _, sleep = self.ask()

        self.assertEqual(self.game.quest_message,
                         py_maze.GUIDE_LINE % self.quest.task())
        self.assertEqual(sleep.call_args_list,
                         [mock.call(py_maze.HINT_SECONDS)])
        self.assertGreater(py_maze.GUIDE_SECONDS, py_maze.HINT_SECONDS)

    def test_the_answer_stands_until_it_has_been_up_long_enough_to_read(self):
        self.ask()

        for waited in (0.0, py_maze.HINT_SECONDS,
                       py_maze.GUIDE_SECONDS / 2):
            self.clock.now = waited

            self.assertEqual(
                self.game.age_guide_answer(),
                py_maze.GUIDE_LINE % self.quest.task(),
                'the answer came down after %s seconds' % waited)

    def test_the_answer_comes_down_once_it_has_been_read(self):
        self.ask()
        self.clock.advance(py_maze.GUIDE_SECONDS)

        self.assertIsNone(self.game.age_guide_answer())
        self.assertIsNone(self.game.quest_message)
        self.assertEqual(self.game.frame()[-1], self.game.controls())

    def test_the_game_is_still_being_played_while_the_answer_is_read(self):
        # the answer is held on the loop's own tick rather than on a
        # sleep, which is the whole reason for the change: nothing is
        # drawn while the game sleeps, so a sleep long enough to read a
        # sentence under would stand the clock still for all of it
        self.game.start_clock()
        self.ask()
        self.clock.advance(py_maze.GUIDE_SECONDS / 2)
        self.game.age_guide_answer()

        self.assertIsNotNone(self.game.quest_message)
        self.assertIn('0:03', self.game.status())
        self.assertTrue(self.game.move_player(0, 1))

    def test_standing_still_is_enough_for_the_answer_to_come_down(self):
        # the turns nothing was pressed on are turns of the loop like
        # any other, so the answer comes down on the clock rather than
        # on the player's next keypress
        keys = ['n', None, None, 'q']
        standing = []

        def pressed(timeout=None):
            self.clock.advance(py_maze.GUIDE_SECONDS / 2)
            standing.append(self.game.quest_message)
            return keys.pop(0)

        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(self.game, 'get_key',
                                  side_effect=pressed), \
                mock.patch.object(time, 'sleep'), \
                contextlib.redirect_stdout(stdout):
            self.game.play()

        # read before each key is played: nothing up, the answer for
        # the turns it is still being read on, then down again, with no
        # move made and nothing pressed to bring it down
        self.assertEqual([line is not None for line in standing],
                         [False, True, True, False])
        self.assertIsNone(self.game.quest_message)
        self.assertEqual(self.game.moves, 0)

    def test_finding_the_box_the_answer_named_rewords_it(self):
        # the same errand still, so the line is reworded where it
        # stands: it said where the item was and now says which door
        # it opens
        self.ask()
        named = self.game.quest_message
        self.quest.open_box((2, 1))

        self.assertEqual(self.game.age_guide_answer(),
                         py_maze.GUIDE_LINE % self.quest.task())
        self.assertNotEqual(self.game.quest_message, named)
        self.assertIn('opens the door ahead', self.game.quest_message)

    def test_opening_the_door_the_answer_named_takes_it_down(self):
        # the errand the answer was about is finished, so a sentence
        # about it has nothing left to say however much of its six
        # seconds is left to run
        self.ask()
        self.quest.open_box((2, 1))
        self.quest.unlock((3, 2))

        self.assertIsNone(self.game.age_guide_answer())
        self.assertIsNone(self.game.quest_message)
        self.assertEqual(self.game.frame()[-1], self.game.controls())

    def test_what_it_said_takes_the_controls_line_rather_than_a_row(self):
        plain = len(self.game.frame())
        self.game.quest_message = py_maze.GUIDE_LINE % self.quest.task()
        speaking = self.game.frame()

        self.assertEqual(len(speaking), plain)
        self.assertEqual(speaking[-1], self.game.quest_message)
        self.assertIn('item 1', speaking[-1])

    def test_it_says_so_in_words_while_it_is_answering(self):
        _, drawn, _ = self.ask()

        self.assertIn(py_maze.GUIDE_LINE % self.quest.task(), drawn)

    def test_there_is_nothing_to_point_at_once_every_door_is_open(self):
        self.quest.open_box((2, 1))
        self.quest.unlock((3, 2))
        shown, drawn, _ = self.ask()

        self.assertEqual(shown, [])
        self.assertIn('every door is open', drawn)

    def test_the_n_key_asks_the_guide_and_the_maze_is_redrawn_after(self):
        stdout = io.StringIO()
        with mock.patch.object(self.game, 'clear_screen'), \
                mock.patch.object(self.game, 'get_key',
                                  side_effect=['n', 'q']), \
                mock.patch.object(time, 'sleep'), \
                contextlib.redirect_stdout(stdout):
            self.game.play()

        output = stdout.getvalue()
        self.assertIn(py_maze.HINT_MARKER, output)
        self.assertEqual(self.game.hint_cells, set())

        # the quit came inside the six seconds the answer is given, and
        # took it down anyway: the errand it was about is one the player
        # has just walked away from, and the summary is printed under a
        # frame whose last row carries the keys
        self.assertIsNone(self.game.quest_message)
        self.assertEqual(self.game.moves, 0)

    def test_an_ending_takes_the_answer_down_with_the_game(self):
        # a game that is over has no errand left for a sentence to be
        # about, so the ending is printed under a frame whose last row
        # carries the keys rather than the guide. It is a row as well as
        # a sentence: the answer wraps a console the controls line fits,
        # and the frame under the ending gave a maze row up to carry it
        self.ask()
        self.assertIsNotNone(self.game.quest_message)
        drawn = self.end()

        self.assertIsNone(self.game.quest_message)
        self.assertIsNone(self.game.quest_asked)
        self.assertIsNone(self.game.quest_errand)
        self.assertEqual(self.game.frame()[-1], self.game.controls())
        self.assertNotIn('The guide says', drawn)
        self.assertIn(py_maze.QUEST_CONTROLS_LINE, drawn)

    def test_the_exit_leaves_no_answer_on_the_summary_either(self):
        # the exit leaves by finish rather than by the quit branch, so
        # the one place both of them print through is what takes the
        # answer down rather than either branch doing it for itself
        self.quest.open_box((2, 1))
        self.quest.unlock((3, 2))
        self.spoken(['n'] + TestMazeGame.ROUTE + ['x'])

        self.assertTrue(self.game.check_win())
        self.assertIsNone(self.game.quest_message)

    def test_the_step_that_opens_the_door_takes_the_answer_with_it(self):
        # the answer named the door the carried item opens, and the step
        # that opens it has finished the errand the sentence was about:
        # "it opens the door ahead" is false the moment the door is
        # open, so the frame that step draws is where it has to be gone.
        # Aged only before the key is played, it stood for the frame
        # that move drew and came down a tick afterwards
        self.quest.open_box((2, 1))
        self.game.player_x, self.game.player_y = 3, 1
        said = self.spoken(['n', 's', 'q'])

        self.assertTrue(self.quest.finished())
        self.assertIn(py_maze.GUIDE_LINE % 'you are carrying item 1, and it '
                                           'opens the door ahead', said)
        self.assertIsNone(said[-1],
                          'the step that opened the door drew the answer '
                          'that had just stopped being true')

    def test_the_n_key_moves_nothing_in_a_game_with_no_quest(self):
        plain = py_maze.MazeGame(self.grid)
        stdout = io.StringIO()
        with mock.patch.object(plain, 'clear_screen'), \
                mock.patch.object(plain, 'get_key',
                                  side_effect=['n', 'q']), \
                mock.patch.object(time, 'sleep') as sleep, \
                contextlib.redirect_stdout(stdout):
            plain.play()

        self.assertEqual(sleep.call_count, 0)
        self.assertEqual(plain.moves, 0)


class TestTheGuideAnswerLeavesTheFrameAlone(unittest.TestCase):
    # the guide's answer takes the controls line's row, and for a
    # version it took only the row and not the row count. A console
    # breaks a line on the column, so a sentence longer than the line it
    # replaces stands a row taller wherever the extra characters reach
    # past the edge, and fit_frame pays for that row out of the maze: at
    # 80 columns the maze went from 19 rows to 18 the moment the guide
    # spoke, and back six seconds later, with the end marker reading
    # "end 1 row below" in between.
    #
    # What holds it is the wording, which is what the quest controls
    # line's own wrap was fixed with in 1.0.0a6: QUEST_CONTROLS_LINE
    # lost the word "Press" to reach 79 characters so an 80 column
    # console stops paying a maze row for it. Here the sweep is the
    # whole width range rather than the widths a console is usually set
    # to, since one width inside a band is as good as the band

    WIDTHS = range(15, 201)

    # the item numbers the answers are measured for. The number is
    # written into two of the three sentences, so a two-digit one is a
    # character more of them: --quest-stages stops at 9, and a quest
    # built through the library takes any number its boxes are keyed by
    ITEMS = (1, 10)

    def answers(self):
        # every answer the guide can give, for a one-digit item number
        # and a two-digit one
        #
        # Returns:
        #     list: One (label, line) per answer, the label naming the
        #     errand so a failing width says which sentence it was

        lines = []
        for item in self.ITEMS:
            box, door, walk = guide_answers(item)
            lines += [('box, item %d' % item, box),
                      ('door, item %d' % item, door),
                      ('every door open, item %d' % item, walk)]

        return lines

    def test_no_answer_is_longer_than_the_line_it_is_written_over(self):
        # the invariant the width sweep below follows from: ceiling
        # division by any width is monotonic in the length, so an answer
        # inside the controls line's length needs no more rows than it
        # at any width at all, measured or not
        for label, line in self.answers():
            with self.subTest(answer=label):
                self.assertLessEqual(len(line),
                                     len(py_maze.QUEST_CONTROLS_LINE),
                                     'the guide says %r, which is %d '
                                     'characters against the controls '
                                     'line\'s %d'
                                     % (line, len(line),
                                        len(py_maze.QUEST_CONTROLS_LINE)))

    def test_no_answer_needs_a_row_the_controls_line_did_not(self):
        # the one assertion the whole finding reduces to. It failed at
        # 57 of these 186 widths, the bands 39 to 51 and 79 to 103 among
        # them, which hold 44, 80 and 100
        for label, line in self.answers():
            for columns in self.WIDTHS:
                size = terminal_size(columns, 24)
                with self.subTest(answer=label, columns=columns):
                    self.assertLessEqual(
                        py_maze.frame_height([line], size),
                        py_maze.frame_height([py_maze.QUEST_CONTROLS_LINE],
                                             size))

    def test_the_reword_leaves_the_answer_on_the_row_it_was_on(self):
        # the other half. Finding the box rewords the answer to the door
        # that item opens, which age_guide_answer does where the
        # sentence stands rather than by taking it down and putting a
        # second one up - so the two wordings are measured against each
        # other as well as against the controls line. They ran to 104
        # and 68 characters, so at 80 columns the reword gave the maze
        # row back halfway through the answer and the frame moved under
        # the sentence being read
        for item in self.ITEMS:
            box, door, _ = guide_answers(item)
            for columns in self.WIDTHS:
                size = terminal_size(columns, 24)
                reworded = self.fitted(door, size)

                with self.subTest(item=item, columns=columns):
                    self.assertEqual(reworded[:-1],
                                     self.fitted(box, size)[:-1])

    def fitted(self, foot, size):
        # the play screen a quest maze is carved for, cut to the console
        # it is drawn on, with the line given on the controls line's row
        #
        # Args:
        #     foot: The controls line, or the answer that takes its row
        #     size: The console it is all measured against
        #
        # Returns:
        #     list: The frame as fit_frame hands it over, which is the
        #     window onto the maze, the marker saying whether it was
        #     cut, the tally, the spacer and that last line

        controls = py_maze.mode_controls(py_maze.QUEST_MODE)
        status = py_maze.mode_status(py_maze.QUEST_MODE, collectibles=9,
                                     quest_stages=3)

        with mock.patch.object(py_maze.rendering, 'terminal_size',
                               return_value=size):
            width, height = py_maze.fit_to_terminal(
                200, 200, size=size, stream=io.StringIO(),
                controls=controls, status=status)

        maze = ['*' * min(width * 2 + 1, size.columns)
                for _ in range(height * 2 + 1)]
        frame = (['start'] + maze +
                 ['end', py_maze.wrap_on_spaces(status, size), '',
                  py_maze.wrap_on_spaces(foot, size)])

        return py_maze.fit_frame(frame, size, focus=0)

    def test_the_maze_carved_for_a_quest_fits_the_guide_speaking(self):
        # the end-to-end version, and the one that would catch a future
        # wording change reopening this. fit_to_terminal counts a
        # wrapped row for the lines it is handed and is handed the
        # controls line, never the answer, so a maze carved a row too
        # tall for the console is what the guide used to speak on.
        #
        # The quest is measured with the pickups as well, since that is
        # the tally that wraps furthest - 47 characters - and so the
        # tightest frame an answer has to fit inside
        controls = py_maze.mode_controls(py_maze.QUEST_MODE)

        for columns in self.WIDTHS:
            size = terminal_size(columns, 24)
            keys = self.fitted(controls, size)

            for label, line in self.answers():
                speaking = self.fitted(line, size)

                with self.subTest(columns=columns, answer=label):
                    # every row of the picture but the sentence itself:
                    # the window onto the maze, the marker that says
                    # whether it was cut, the tally and the spacer
                    self.assertEqual(speaking[:-1], keys[:-1])
                    self.assertLessEqual(
                        py_maze.frame_height(speaking, size), size.lines)


class TestQuestModeRegistry(unittest.TestCase):
    # a mode is an entry in the registries rather than a branch, and
    # what a mode lays in the maze is an entry of its own

    def setUp(self):
        self.grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

    def test_quest_mode_is_one_of_the_modes_there_are(self):
        self.assertIn(py_maze.QUEST_MODE, py_maze.MODES)
        self.assertEqual(py_maze.game_mode(py_maze.QUEST_MODE),
                         py_maze.quest_game)
        self.assertIn(py_maze.QUEST_MODE, py_maze.MODE_NOTES)

    def test_the_option_it_owns_is_named_beside_it(self):
        self.assertEqual(py_maze.MODE_OPTIONS[py_maze.QUEST_MODE],
                         ('--quest-stages',))
        self.assertIn('--quest-stages', py_maze.mode_summary())

    def test_only_the_modes_that_lay_something_have_an_entry(self):
        self.assertEqual(set(py_maze.MODE_CONTENT), {py_maze.QUEST_MODE})

        for name in set(py_maze.MODES) - set(py_maze.MODE_CONTENT):
            with self.subTest(mode=name):
                self.assertIsNone(py_maze.mode_content(name, self.grid))

    def test_quest_mode_lays_a_quest_into_the_maze(self):
        laid = py_maze.mode_content(py_maze.QUEST_MODE, self.grid,
                                    rng=random.Random(2024), quest_stages=2)

        self.assertIsInstance(laid, py_maze.Quest)
        self.assertEqual(laid.stages, 2)

    def test_a_mode_nothing_answers_to_is_refused_here_too(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.mode_content('labyrinth', self.grid)

        self.assertIn('labyrinth', str(caught.exception))

    def test_the_game_is_built_with_the_chain_it_is_handed(self):
        laid = py_maze.quest_content(self.grid, random.Random(2024))

        self.assertIs(py_maze.quest_game(self.grid, content=laid).quest,
                      laid)

    def test_a_mode_handed_nothing_lays_its_own(self):
        self.assertEqual(
            py_maze.quest_game(self.grid, quest_stages=2).quest.stages, 2)

    def test_the_settings_of_another_mode_are_read_by_nobody(self):
        game = py_maze.quest_game(self.grid, chase_point=70, chase_speed=4)

        self.assertIsNone(game.chaser)


class TestQuestStageCount(unittest.TestCase):
    # --quest-stages shapes the maze before a word is drawn, so it is
    # refused rather than settled into its range as a chase option is

    def test_the_default_is_the_reasonable_chain(self):
        self.assertEqual(py_maze.build_parser().parse_args([]).quest_stages,
                         py_maze.DEFAULT_QUEST_STAGES)

    def test_every_count_inside_the_range_is_taken(self):
        for stages in range(py_maze.MIN_QUEST_STAGES,
                            py_maze.MAX_QUEST_STAGES + 1):
            with self.subTest(stages=stages):
                parsed = py_maze.build_parser().parse_args(
                    ['--quest-stages', str(stages)])

                self.assertEqual(parsed.quest_stages, stages)

    def test_a_count_outside_the_range_is_refused(self):
        for value in ('0', '10', '-1'):
            with self.subTest(value=value):
                with self.assertRaises(argparse.ArgumentTypeError) as caught:
                    py_maze.quest_stage_count(value)

                self.assertIn('%d to %d' % (py_maze.MIN_QUEST_STAGES,
                                            py_maze.MAX_QUEST_STAGES),
                              str(caught.exception))

    def test_something_that_is_not_a_count_is_refused(self):
        with self.assertRaises(argparse.ArgumentTypeError) as caught:
            py_maze.quest_stage_count('a lot')

        self.assertIn('whole number', str(caught.exception))

    def test_the_help_text_says_the_option_belongs_to_quest_mode(self):
        help_text = ' '.join(py_maze.build_parser().format_help().split())

        self.assertIn('--quest-stages', help_text)
        self.assertIn('Quest mode only', help_text)


class TestQuestSaveFile(unittest.TestCase):
    # only the document carries a quest: a picture can draw a door and
    # cannot say which item opens it

    def setUp(self):
        self.grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        self.quest = py_maze.place_quest(self.grid, 3, random.Random(2024))
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def path(self, name):
        return os.path.join(self.directory.name, name)

    def test_a_document_round_trips_a_quest_maze(self):
        loaded = py_maze.parse_save(
            py_maze.save_json(self.grid, seed=2024, quest=self.quest))

        self.assertEqual(loaded.grid, self.grid)
        self.assertEqual(loaded.quest.doors, self.quest.doors)
        self.assertEqual(loaded.quest.boxes, self.quest.boxes)
        self.assertEqual(loaded.quest.guide, self.quest.guide)

    def test_a_document_reads_back_as_a_quest_nobody_has_started(self):
        shut = self.quest.closed_doors()[0]
        self.quest.carried.add(self.quest.doors[shut])
        self.quest.unlock(shut)
        loaded = py_maze.parse_save(
            py_maze.save_json(self.grid, quest=self.quest))

        self.assertEqual(loaded.quest.carried, set())
        self.assertEqual(loaded.quest.opened, set())
        self.assertEqual(loaded.quest.stages, 3)

    def test_a_maze_with_no_quest_carries_no_key_for_one(self):
        document = json.loads(py_maze.save_json(self.grid))

        self.assertNotIn(py_maze.JSON_QUEST_KEY, document)
        self.assertIsNone(py_maze.parse_save(json.dumps(document)).quest)

    def test_the_quest_is_written_in_reading_order(self):
        written = json.loads(py_maze.save_json(
            self.grid, quest=self.quest))[py_maze.JSON_QUEST_KEY]

        for key in ('doors', 'boxes'):
            with self.subTest(key=key):
                self.assertEqual(written[key], sorted(
                    written[key], key=lambda cell: (cell[1], cell[0])))

    def test_a_picture_carries_no_quest_and_reads_back_as_none(self):
        lines = py_maze.save_lines(self.grid)

        # the maze alone. A door is drawn '#', which is also what a
        # save file opens a comment with, so the header would answer
        # for the door - and the claim here is about what is drawn
        drawn = [line for line in lines if not line.startswith('#')]
        self.assertTrue(drawn, 'the picture drew no maze at all')

        for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertNotIn(marker, '\n'.join(drawn))

        self.assertIsNone(
            py_maze.parse_save('\n'.join(lines)).quest)

    def test_a_picture_drawn_with_a_quest_marker_is_refused(self):
        for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                with self.assertRaises(py_maze.SaveFileError) as caught:
                    py_maze.parse_save(
                        "%s\n*%s*\n" % (py_maze.SAVE_HEADER, marker))

                self.assertIn("unexpected character '%s'" % marker,
                              str(caught.exception))

    def test_the_reader_hands_back_the_triple_it_always_has(self):
        grid, collectibles, seed = py_maze.parse_save(
            py_maze.save_json(self.grid, [(1, 1)], 2024, quest=self.quest))

        self.assertEqual(grid, self.grid)
        self.assertEqual(collectibles, {(1, 1)})
        self.assertEqual(seed, 2024)

    def test_the_triple_is_reachable_by_name_as_well(self):
        saved = py_maze.parse_save(py_maze.save_json(self.grid, seed=7))

        self.assertEqual(saved.grid, saved[0])
        self.assertEqual(saved.collectibles, saved[1])
        self.assertEqual(saved.seed, 7)
        self.assertEqual(saved, (self.grid, set(), 7))

    def test_a_file_round_trips_a_quest_through_the_json_form(self):
        py_maze.write_save(self.path('quest.json'), self.grid, seed=2024,
                           form=py_maze.JSON_FORMAT, quest=self.quest)

        self.assertEqual(py_maze.read_save(self.path('quest.json')).quest
                         .doors, self.quest.doors)

    def test_the_picture_form_writes_the_plain_maze_under_it(self):
        py_maze.write_save(self.path('quest.txt'), self.grid, seed=2024,
                           quest=self.quest)

        self.assertIsNone(py_maze.read_save(self.path('quest.txt')).quest)

    def test_a_saved_maze_survives_being_copied_and_pickled(self):
        # a tuple subclass is rebuilt by calling __new__ with whatever
        # __getnewargs__ hands back, and tuple's own answer is the
        # triple as one argument, which this __new__ reads as the grid
        saved = py_maze.parse_save(
            py_maze.save_json(self.grid, [(1, 1)], 2024, quest=self.quest))

        for name, made in (('copy', copy.copy(saved)),
                           ('deepcopy', copy.deepcopy(saved)),
                           ('pickle', pickle.loads(pickle.dumps(saved)))):
            with self.subTest(made=name):
                self.assertEqual(made.grid, self.grid)
                self.assertEqual(made.collectibles, {(1, 1)})
                self.assertEqual(made.seed, 2024)
                self.assertEqual(made.quest.doors, self.quest.doors)


class TestADoorOnTheFirstColumn(unittest.TestCase):
    # DOOR_MARKER is '#', which is also what a save file opens a
    # comment with. The marker's comment used to rest that choice on a
    # door never sitting on the first column of a maze row, so the only
    # '#' a reader could meet inside a grid would be refused as the
    # unexpected character it is - and a door does reach column 0.
    #
    # What makes the choice safe is that no marker reaches a file at
    # all: save_lines draws the grid through SAVE_CHARS and lays
    # nothing over it but the collectibles. Both halves are pinned
    # here, the door that reaches column 0 and the file that never
    # carries it.

    # a loaded hand-drawn picture whose route runs along its left edge,
    # which is what puts a door on the first column
    PICTURE = ('* ***', '    *', ' ****', '     ', ' ****', '    *',
               '*** *')

    def setUp(self):
        self.grid = grid_from_strings(self.PICTURE)
        self.quest = py_maze.place_quest(self.grid, stages=1,
                                         rng=random.Random(0))

    def test_a_door_does_sit_on_the_first_column(self):
        self.assertIsNotNone(self.quest, 'the picture has no way through')
        self.assertEqual(sorted(self.quest.doors), [(0, 4)])

    def test_it_draws_as_the_marker_in_column_nought_of_its_row(self):
        drawn = py_maze.maze_lines(self.grid,
                                   py_maze.quest_overlay(*self.quest.drawn()))

        self.assertEqual(drawn[4][0], py_maze.DOOR_MARKER)

    def test_a_row_opening_with_the_marker_would_read_as_a_comment(self):
        # the refusal the old comment rested on does not reach column 0,
        # which is why it is not what makes the marker safe
        read = py_maze.parse_save(
            '%s\n%s****\n*****\n' % (py_maze.SAVE_HEADER, py_maze.DOOR_MARKER))

        self.assertEqual(len(read.grid), 1, 'the row was refused, not dropped')

    def test_the_same_marker_is_refused_anywhere_else_on_the_line(self):
        with self.assertRaises(py_maze.SaveFileError):
            py_maze.parse_save(
                '%s\n*%s***\n' % (py_maze.SAVE_HEADER, py_maze.DOOR_MARKER))

    def test_the_drawn_picture_carries_no_door_for_a_reader_to_meet(self):
        # the reason that holds: save_lines never lays the quest over
        # the grid, so the marker reaches no file whatever column the
        # door is on. It is read off maze_lines, which is the one call
        # save_lines draws its rows with and the one it hands nothing
        # but the collectibles - this maze draws no picture in the
        # format's own pair, per the test below
        drawn = py_maze.maze_lines(self.grid)

        self.assertEqual(drawn, list(self.PICTURE))
        self.assertNotIn(py_maze.DOOR_MARKER, '\n'.join(drawn))

    def test_the_format_s_own_pair_draws_no_picture_of_this_maze(self):
        # the row of all spaces is one the reader skips as blank, so
        # the picture would come back a row short. save_lines refuses
        # it rather than writing it, which is the whole of the trip
        # this maze gets in the format's own pair: no file is written,
        # so no door reaches one. A pair drawing the open cell with a
        # non-whitespace character does carry it - '*' and '.' write
        # and reload it whole - and carries no door either, the
        # drawing above being the one save_lines does whatever the pair
        with self.assertRaises(ValueError) as caught:
            py_maze.save_lines(self.grid, seed=2024)

        self.assertIn('row 4', str(caught.exception))
        self.assertIn('a row short', str(caught.exception))

    def test_the_marker_is_none_of_the_characters_a_file_is_drawn_with(self):
        self.assertNotIn(py_maze.DOOR_MARKER, py_maze.SAVE_CHARS)


class TestMainQuestMode(MainRunner, unittest.TestCase):
    # the command line end to end: what a quest run draws, writes and
    # loads back

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def write(self, text, name='maze.json'):
        path = os.path.join(self.directory.name, name)
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(text)

        return path

    def test_a_quest_run_draws_its_markers_over_the_maze(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--mode', 'quest'])

        for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.maze_of(output))

    def test_a_plain_run_draws_none_of_them(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q'])

        for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertNotIn(marker, self.maze_of(output))

    def test_the_maze_a_quest_run_carves_is_the_one_the_seed_makes(self):
        # the chain is laid over the maze rather than into its walls, so
        # the same seed carves the same maze whichever mode is played
        quest, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                  '--mode', 'quest', '--format', 'json'])
        plain, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                  '--format', 'json'])

        self.assertEqual(json.loads(quest)['grid'],
                         json.loads(plain)['grid'])

    def test_the_document_a_quest_run_writes_carries_the_chain(self):
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                   '--mode', 'quest', '--format', 'json'])
        written = json.loads(output)[py_maze.JSON_QUEST_KEY]

        self.assertEqual(len(written['doors']), 3)
        self.assertEqual(len(written['boxes']), 3)
        self.assertEqual(len(written['guide']), 2)

    def test_the_stages_asked_for_are_the_stages_laid(self):
        output, _ = self.run_main(['-d', 'hard', '--seed', '2024',
                                   '--mode', 'quest', '--quest-stages', '5',
                                   '--format', 'json'])

        self.assertEqual(
            len(json.loads(output)[py_maze.JSON_QUEST_KEY]['doors']), 5)

    def test_a_document_carrying_a_quest_loads_back_as_the_same_one(self):
        written, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                    '--mode', 'quest', '--format', 'json'])
        reloaded, _ = self.run_main(['--load', self.write(written),
                                     '--mode', 'quest', '--format', 'json'])

        self.assertEqual(json.loads(reloaded)[py_maze.JSON_QUEST_KEY],
                         json.loads(written)[py_maze.JSON_QUEST_KEY])

    def test_a_picture_loaded_in_quest_mode_has_a_chain_laid_into_it(self):
        drawn = "%s\n%s\n" % (py_maze.SAVE_HEADER, '\n'.join(
            py_maze.maze_lines(
                py_maze.MazeGenerator(6, 6, seed=2024).generate())))
        output, _ = self.run_main(['--load', self.write(drawn, 'maze.txt'),
                                   '--mode', 'quest', '--format', 'json'])

        self.assertEqual(
            len(json.loads(output)[py_maze.JSON_QUEST_KEY]['doors']), 3)

    def test_an_option_of_another_mode_changes_nothing_here(self):
        with_chase, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                       '--mode', 'quest', '--chase-speed',
                                       '5', '--format', 'json'])
        without, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                    '--mode', 'quest', '--format', 'json'])

        self.assertEqual(with_chase, without)

    def test_a_count_outside_the_range_ends_the_run_as_a_usage_error(self):
        code, stderr, _ = self.run_main_failing(
            ['--mode', 'quest', '--quest-stages', '40'])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        self.assertIn('a quest runs from', stderr)

    def test_a_document_loaded_in_another_mode_is_handed_no_quest(self):
        # what is drawn over a loaded maze is what is in play on it: a
        # mode that puts nothing in a maze is handed nothing, whatever
        # the document carried
        written, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                    '--mode', 'quest', '--format', 'json'])
        path = self.write(written)

        for mode in (py_maze.PLAIN_MODE, py_maze.CHASE_MODE):
            with self.subTest(mode=mode):
                argv = ['--load', path, '--mode', mode, '-q']
                output, _ = self.run_main(argv)
                parsed = py_maze.build_parser().parse_args(argv)
                grid, collectibles, _, _, content, _ = py_maze.build_maze(
                    parsed)

                self.assertIsNone(content)
                self.assertIsNone(py_maze.build_game(
                    parsed, grid, collectibles, content).quest)

                for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                               py_maze.GUIDE_MARKER):
                    self.assertNotIn(marker, self.maze_of(output))

    def test_a_document_loaded_in_quest_mode_keeps_the_chain_it_carried(self):
        written, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                    '--mode', 'quest', '--format', 'json'])
        argv = ['--load', self.write(written), '--mode', 'quest', '-q']
        output, _ = self.run_main(argv)

        for marker in (py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.maze_of(output))

    def test_the_game_it_builds_plays_the_chain_the_maze_holds(self):
        parsed = py_maze.build_parser().parse_args(['--mode', 'quest'])
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()
        laid = py_maze.place_quest(grid, 3, random.Random(2024))

        self.assertIs(py_maze.build_game(parsed, grid, (), laid).quest, laid)

    def picture(self, name='maze.txt', seed=None):
        # a save file holding a maze and no quest, with or without a
        # seed line, which is the only maze whose content a seed can
        # still decide: the grid is in the file and the chain is not
        #
        # Returns:
        #     str: Path the picture was written to

        header = [py_maze.SAVE_HEADER]
        if seed is not None:
            header.append('# seed: %d' % seed)
        drawn = py_maze.maze_lines(
            py_maze.MazeGenerator(6, 6, seed=2024).generate())

        return self.write('%s\n%s\n' % ('\n'.join(header), '\n'.join(drawn)),
                          name)

    def chain(self, path, argv=()):
        # Returns:
        #     dict: The quest a loaded picture was played with, as the
        #     JSON document records it
        output, _ = self.run_main(['--load', path, '--mode', 'quest',
                                   '--format', 'json'] + list(argv))

        return json.loads(output)[py_maze.JSON_QUEST_KEY]

    def test_a_picture_loaded_under_one_seed_lays_one_chain(self):
        # the fault: the load branch passed no rng at all, so the chain
        # came off the global random module and one command laid a
        # different quest every time it was run
        path = self.picture()
        laid = [self.chain(path, ['--seed', '5']) for _ in range(3)]

        self.assertEqual(laid[1:], laid[:-1])

    def test_two_seeds_lay_two_different_chains(self):
        # the other half of it: a seed that governs nothing would make
        # the test above pass on a chain that was simply always the same
        path = self.picture()

        self.assertNotEqual(self.chain(path, ['--seed', '5']),
                            self.chain(path, ['--seed', '6']))

    def test_the_seed_the_file_records_lays_the_chain_with_no_option(self):
        recorded = self.picture('recorded.txt', seed=11)

        self.assertEqual(self.chain(recorded),
                         self.chain(self.picture('again.txt', seed=11)))
        self.assertEqual(self.chain(recorded),
                         self.chain(recorded, ['--seed', '11']))

    def test_the_option_beats_the_seed_the_file_records(self):
        recorded = self.picture('recorded.txt', seed=11)

        self.assertEqual(self.chain(recorded, ['--seed', '5']),
                         self.chain(self.picture('plain.txt'), ['--seed', '5']))

    def laid_from(self, path, argv=()):
        # the generator build_maze hands the mode to lay its content
        # from. Read off the call rather than out of the chain, so what
        # the seed decides is asserted exactly instead of by how often
        # two random chains happen to agree
        #
        # Returns:
        #     random.Random: The generator the mode was given

        parsed = py_maze.build_parser().parse_args(
            ['--load', path, '--mode', 'quest', '-q'] + list(argv))
        with mock.patch.object(py_maze.cli, 'mode_content',
                               return_value=None) as laid:
            py_maze.build_maze(parsed)

        return laid.call_args[1]['rng']

    def test_the_generator_is_seeded_from_the_option_where_there_is_one(self):
        self.assertEqual(self.laid_from(self.picture(), ['--seed', '5']).
                         getstate(), random.Random(5).getstate())

    def test_the_generator_is_seeded_from_the_file_where_there_is_not(self):
        self.assertEqual(
            self.laid_from(self.picture('recorded.txt', seed=11)).getstate(),
            random.Random(11).getstate())

    def test_the_generator_is_fresh_where_neither_side_names_a_seed(self):
        # a picture with no seed line, played with no --seed, has no
        # seed to come from: Random(None) takes one from the operating
        # system, so two of them do not start from the same state and
        # the chain is a fresh one rather than the same one for everyone
        first = self.laid_from(self.picture('one.txt'))
        second = self.laid_from(self.picture('two.txt'))

        self.assertNotEqual(first.getstate(), second.getstate())
        self.assertNotEqual(first.getstate(), random.Random(None).getstate())


class TestTheSeedsALoadedRunReports(MainRunner, unittest.TestCase):
    # a loaded maze reported the seed its file records, and the file's
    # seed identifies the grid rather than the chain laid over it. So a
    # run given --seed printed a number that reproduces the picture and
    # not the quest that was just played on it - and the printed line
    # is an invitation to pass it back to --seed

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def picture(self, name='maze.txt', seed=None):
        # a save file holding a maze and no quest, with or without a
        # seed line: the only maze whose content a seed can still
        # decide, the grid being in the file and the chain not
        #
        # Returns:
        #     str: Path the picture was written to

        header = [py_maze.SAVE_HEADER]
        if seed is not None:
            header.append('# seed: %d' % seed)
        drawn = py_maze.maze_lines(
            py_maze.MazeGenerator(6, 6, seed=2024).generate())
        path = os.path.join(self.directory.name, name)
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write('%s\n%s\n' % ('\n'.join(header), '\n'.join(drawn)))

        return path

    def reported(self, output):
        # Returns:
        #     dict: The seed lines the run printed, keyed by their label

        return dict(line.split(': ', 1) for line in output.splitlines()
                    if line.startswith(('seed: ', 'content seed: ')))

    def chain(self, path, argv=()):
        # Returns:
        #     dict: The quest a loaded picture was played with, as the
        #     JSON document records it
        output, _ = self.run_main(['--load', path, '--mode', 'quest',
                                   '--format', 'json'] + list(argv))

        return json.loads(output)[py_maze.JSON_QUEST_KEY]

    def test_a_run_naming_a_seed_reports_both_of_them(self):
        output, _ = self.run_main(['--load', self.picture(seed=11),
                                   '--mode', 'quest', '--seed', '5'])

        self.assertEqual(self.reported(output),
                         {'seed': '11', 'content seed': '5'})

    def test_the_content_seed_reproduces_the_chain_that_was_played(self):
        # the whole point of printing it: the number the run reports is
        # the number that plays this quest again
        path = self.picture(seed=11)
        output, _ = self.run_main(['--load', path, '--mode', 'quest',
                                   '--seed', '5'])
        named = self.reported(output)['content seed']

        self.assertEqual(self.chain(path, ['--seed', named]),
                         self.chain(path, ['--seed', '5']))
        self.assertNotEqual(self.chain(path, ['--seed', named]),
                            self.chain(path, ['--seed', '11']))

    def test_one_seed_between_them_is_reported_as_one_line(self):
        # the file's seed is the chain's seed where the run named none,
        # so there is nothing a second line would add
        output, _ = self.run_main(['--load', self.picture(seed=11),
                                   '--mode', 'quest'])

        self.assertEqual(self.reported(output), {'seed': '11'})

    def test_a_generated_maze_reports_the_one_line_it_always_did(self):
        # the maze and everything laid over it come from the one seed
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                   '--mode', 'quest'])

        self.assertEqual(self.reported(output), {'seed': '2024'})

    def test_a_mode_that_lays_nothing_reports_no_content_seed(self):
        # there is no chain over this grid for a seed to have decided
        output, _ = self.run_main(['--load', self.picture(seed=11),
                                   '--seed', '5'])

        self.assertEqual(self.reported(output), {'seed': '11'})

    def test_a_document_with_its_own_chain_reports_no_second_seed(self):
        # the chain came out of the file rather than out of a seed, so
        # there is no number to name
        written, _ = self.run_main(['-d', 'easy', '--seed', '2024',
                                    '--mode', 'quest', '--format', 'json'])
        path = os.path.join(self.directory.name, 'maze.json')
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(written)

        output, _ = self.run_main(['--load', path, '--mode', 'quest',
                                   '--seed', '5'])

        self.assertEqual(self.reported(output), {'seed': '2024'})

    def test_a_quiet_run_prints_neither_line(self):
        output, _ = self.run_main(['--load', self.picture(seed=11),
                                   '--mode', 'quest', '--seed', '5', '-q'])

        self.assertEqual(self.reported(output), {})

    def test_build_maze_hands_back_the_seed_the_chain_came_from(self):
        # read off the call rather than out of the printed line, so what
        # the run reports and what it laid the chain from are the one
        # number by construction
        # -q so the load prints nothing: this one calls build_maze
        # itself rather than going through run_main, which is what
        # redirects standard output everywhere else here
        argv = ['--load', self.picture(seed=11), '--mode', 'quest',
                '--seed', '5', '-q']
        parsed = py_maze.build_parser().parse_args(argv)
        _, _, seed, _, _, chain_seed = py_maze.build_maze(parsed)

        self.assertEqual(seed, 11)
        self.assertEqual(chain_seed, 5)
        self.assertEqual(chain_seed,
                         py_maze.content_seed(parsed.seed, seed))


class TestContentSeed(unittest.TestCase):
    # which seed governs what a mode lays into a loaded maze. The grid
    # comes out of the file and is never re-seeded; the chain laid over
    # it is not in the file at all, so it is the one part of a loaded
    # maze a seed can still decide

    def test_a_seed_the_run_named_is_the_one_used(self):
        self.assertEqual(py_maze.content_seed(5, None), 5)

    def test_a_seed_the_run_named_beats_the_one_the_file_records(self):
        self.assertEqual(py_maze.content_seed(5, 11), 5)

    def test_the_file_is_read_where_the_run_named_nothing(self):
        self.assertEqual(py_maze.content_seed(None, 11), 11)

    def test_neither_side_naming_one_answers_none(self):
        # None is what random.Random seeds itself from the operating
        # system for, so it is fresh randomness rather than no seed
        self.assertIsNone(py_maze.content_seed(None, None))

    def test_a_seed_of_zero_is_a_seed(self):
        # the trap in writing this with "or": 0 is a seed a run may be
        # given and is false, so an "or" would silently fall through to
        # the file's and then to fresh randomness
        self.assertEqual(py_maze.content_seed(0, 11), 0)
        self.assertEqual(py_maze.content_seed(None, 0), 0)


class TestCarvingComparison(unittest.TestCase):
    # docs/analysis.md puts the measurements beside the three phrases
    # --algorithm is described in, so every figure it prints is one the
    # package still measures

    # the sample the page states, and the column each row reads
    SEEDS = range(1, 21)
    SIZE = (16, 20)
    TALLIES = (('Dead ends', 'dead_ends'),
               ('Junctions', 'junctions'),
               ('Longest corridor', 'longest_corridor'),
               ('Solution steps', 'solution'),
               ('Difficulty', 'difficulty'))
    HEADING = '## Comparing the Carving Algorithms'

    def means(self):
        # every measurement averaged over the page's sample
        #
        # Returns:
        #     dict: Each algorithm's name mapped to its mean per key

        averaged = {}
        for name in py_maze.ALGORITHMS:
            measured = [py_maze.maze_stats(py_maze.MazeGenerator(
                self.SIZE[0], self.SIZE[1], seed=seed, algorithm=name
            ).generate()) for seed in self.SEEDS]
            averaged[name] = {
                key: statistics.mean(row[key] for row in measured)
                for key in [key for _, key in self.TALLIES]
                + ['solution_share']}

        return averaged

    def table(self):
        # the comparison table, as the label of each row mapped to the
        # figures beside it
        #
        # Returns:
        #     tuple: (the heading row's cells, the rows by their label)

        page = read_project_file(ANALYSIS_PATH).split(self.HEADING, 1)
        self.assertEqual(len(page), 2,
                         'docs/analysis.md compares no algorithms')

        rows = {}
        heading = None
        for line in page[1].split('\n## ')[0].splitlines():
            if not line.startswith('|') or line.startswith('| ---'):
                continue
            cells = [cell.strip() for cell in line.strip('|').split('|')]
            if heading is None:
                heading = cells
            else:
                rows[cells[0]] = cells[1:]

        self.assertTrue(rows, 'the comparison table has no rows')
        return heading, rows

    def test_it_compares_the_three_the_package_carves_with(self):
        heading, _ = self.table()

        self.assertEqual(heading[1:],
                         ['`%s`' % name for name in py_maze.ALGORITHMS])

    def test_every_tally_it_prints_is_the_mean_it_says_it_is(self):
        averaged = self.means()
        _, rows = self.table()

        for label, key in self.TALLIES:
            with self.subTest(tally=label):
                self.assertIn(label, rows)
                self.assertEqual(
                    rows[label],
                    ['%.1f' % averaged[name][key]
                     for name in py_maze.ALGORITHMS])

    def test_the_share_it_prints_is_that_mean_as_a_percent(self):
        averaged = self.means()
        _, rows = self.table()

        self.assertEqual(
            rows['Solution share'],
            ['%.1f%%' % (averaged[name]['solution_share'] * 100)
             for name in py_maze.ALGORITHMS])

    def test_the_row_labels_and_the_tallies_read_here_are_the_same_set(self):
        # a row added to the page and not to TALLIES is a figure nothing
        # checks, which is the drift this whole class is against
        _, rows = self.table()

        self.assertEqual(set(rows),
                         {label for label, _ in self.TALLIES} |
                         {'Solution share'})

    def test_the_claims_it_makes_about_the_carvers_still_hold(self):
        averaged = self.means()

        # one winding route: the longest way through, walking the most
        # of the maze
        self.assertGreater(averaged['backtracker']['solution'],
                           averaged['prim']['solution'])
        self.assertGreater(averaged['backtracker']['solution_share'],
                           averaged['division']['solution_share'])

        # a more open maze with short dead ends: the most of them, and
        # the most junctions, in a maze of the same size
        for name in ('backtracker', 'division'):
            with self.subTest(against=name):
                self.assertGreater(averaged['prim']['dead_ends'],
                                   averaged[name]['dead_ends'])
                self.assertGreater(averaged['prim']['junctions'],
                                   averaged[name]['junctions'])

    def test_the_one_phrase_the_numbers_do_not_back_is_named_as_such(self):
        # recursive division's longest straight run is below Prim's, and
        # the page says so rather than letting "straight corridors" read
        # as a measurement. If that ever stops being true the page is
        # the thing that is wrong
        averaged = self.means()
        page = read_project_file(ANALYSIS_PATH)

        self.assertLess(averaged['division']['longest_corridor'],
                        averaged['prim']['longest_corridor'])
        self.assertIn('do not back', page)

    def test_the_sample_it_states_is_the_sample_read_here(self):
        page = read_project_file(ANALYSIS_PATH).split(self.HEADING, 1)[1]

        self.assertIn('`--seed %d`' % self.SEEDS[0], page)
        self.assertIn('`--seed %d`' % self.SEEDS[-1], page)
        self.assertIn('%d by %d cells' % self.SIZE, page)

    def test_the_carving_page_points_a_reader_at_the_comparison(self):
        anchor = 'analysis.html#comparing-the-carving-algorithms'

        self.assertIn(anchor, read_project_file(GENERATING_PATH))


class TestModesPage(unittest.TestCase):
    # docs/modes.md is the page the three modes are set out on, so what
    # it tables is held against the registries

    def page(self):
        self.assertTrue(os.path.isfile(MODES_PATH),
                        'docs/modes.md is missing')
        return read_project_file(MODES_PATH)

    def test_the_page_is_there_and_both_doors_point_at_it(self):
        self.assertIn('docs/modes.md', read_project_file(README_PATH))
        self.assertIn('modes.md', read_project_file(SITE_NAV_PATH))

    def test_it_names_every_mode_there_is(self):
        page = self.page()

        for name in py_maze.MODES:
            with self.subTest(mode=name):
                self.assertIn('`%s`' % name, page)

    def test_it_names_every_option_a_mode_owns(self):
        page = self.page()

        for owned in py_maze.MODE_OPTIONS.values():
            for option in owned:
                with self.subTest(option=option):
                    self.assertIn('`%s`' % option, page)

    def test_it_names_every_marker_a_mode_draws(self):
        page = self.page()

        for marker in (py_maze.PLAYER_MARKER, py_maze.COLLECTIBLE_MARKER,
                       py_maze.HINT_MARKER, py_maze.CHASER_MARKER,
                       py_maze.DOOR_MARKER, py_maze.BOX_MARKER,
                       py_maze.GUIDE_MARKER):
            with self.subTest(marker=marker):
                self.assertIn('`%s`' % marker, page)

    def test_it_says_the_range_the_quest_option_really_takes(self):
        # the prose wraps, so the page is read as the sentence it is
        # rather than as the lines it was typed on
        page = ' '.join(self.page().split())

        self.assertIn('`%d` to `%d`' % (py_maze.MIN_QUEST_STAGES,
                                        py_maze.MAX_QUEST_STAGES), page)
        self.assertIn('defaulting to `%d`' % py_maze.DEFAULT_QUEST_STAGES,
                      page)

    def test_every_page_it_links_is_one_the_site_builds(self):
        for link in re.findall(r'\]\((\S+?\.html)(?:#\S+?)?\)',
                               self.page()):
            with self.subTest(link=link):
                self.assertTrue(
                    os.path.isfile(os.path.join(
                        DOCS_DIR, link[:-len('.html')] + '.md')),
                    'docs/modes.md links %s, which no page builds' % link)


class TestMazeStyle(unittest.TestCase):
    # the object the markers a maze is drawn with were gathered into,
    # and the styles built out of it. The point of the object is that a
    # second way of drawing a maze is a second style rather than a
    # branch inside maze_lines, so what is read here is the registry
    # and the shape every entry of it keeps

    def test_the_default_style_draws_the_markers_the_package_names(self):
        # the default is built out of the constants a caller imports by
        # name rather than repeating their characters, so a marker and
        # the style that draws it cannot drift apart
        self.assertEqual(py_maze.ASCII_STYLE,
                         (py_maze.WALL_MARKER, py_maze.OPEN_MARKER,
                          py_maze.PLAYER_MARKER, py_maze.SOLUTION_MARKER,
                          py_maze.FRONTIER_MARKER, py_maze.VISITED_MARKER,
                          py_maze.HINT_MARKER, py_maze.COLLECTIBLE_MARKER,
                          py_maze.CHASER_MARKER, py_maze.DOOR_MARKER,
                          py_maze.BOX_MARKER, py_maze.GUIDE_MARKER))

    def test_the_default_name_answers_with_the_default_style(self):
        self.assertIs(py_maze.STYLES[py_maze.DEFAULT_STYLE],
                      py_maze.ASCII_STYLE)

    def test_every_style_fills_every_field_of_one(self):
        for name, style in py_maze.STYLES.items():
            for field, drawn in zip(style._fields, style):
                with self.subTest(style=name, field=field):
                    self.assertTrue(drawn, '%s draws nothing for the %s'
                                           % (name, field))

    def test_every_marker_of_every_style_is_one_character(self):
        # a maze is drawn one character to a cell, and every
        # measurement taken of a frame counts characters: the row a
        # line fills, the window a console is cut to, the lines a
        # redraw writes again. A marker two characters wide moves the
        # whole picture rather than changing what is drawn on it
        wide = ['%s draws the %s as %r' % (name, field, drawn)
                for name, style in py_maze.STYLES.items()
                for field, drawn in zip(style._fields, style)
                if len(drawn) != 1]

        self.assertEqual(wide, [], 'a style draws one character to a cell')

    def test_no_two_styles_draw_the_same_wall(self):
        # the wall is most of what is on the screen, so it is what
        # tells one style from another. Two entries drawing the same
        # one is an option offering a choice it does not have
        walls = [style.wall for style in py_maze.STYLES.values()]

        self.assertEqual(len(set(walls)), len(walls))

    def test_the_box_style_draws_its_wall_with_a_light_box_character(self):
        # a wall is a whole cell here rather than the edge of one, so
        # the character has to fill a cell: the light cross is the one
        # in that set that joins to the cell beside it on all four
        # sides, and a run of them reads as the lattice a maze is
        self.assertTrue(
            unicodedata.name(py_maze.BOX_DRAWING_STYLE.wall)
            .startswith('BOX DRAWINGS LIGHT'),
            'the box style draws its wall with no box-drawing character')

    def test_the_block_style_draws_a_full_block_and_an_empty_cell(self):
        # the maze reads as one wall with the corridors cut out of it,
        # which is what makes it legible in a font the asterisk is not
        self.assertEqual(unicodedata.name(py_maze.BLOCK_STYLE.wall),
                         'FULL BLOCK')
        self.assertEqual(py_maze.BLOCK_STYLE.open_cell, ' ')

    def test_the_block_style_re_picks_the_one_marker_its_wall_takes(self):
        # `#` was picked to out-weigh the asterisk, and nothing
        # out-weighs a full block, so a door drawn with it beside this
        # wall reads lighter than the wall it is set against and says
        # the opposite of what a shut door means. The dark shade fills
        # its cell where a corridor is empty and still reads apart
        # from the wall, so the door reads shut and reads as a door
        self.assertEqual(unicodedata.name(py_maze.BLOCK_STYLE.door),
                         'DARK SHADE')
        self.assertNotEqual(py_maze.BLOCK_STYLE.door, py_maze.DOOR_MARKER)

        # the other three are read against the corridor rather than
        # against the wall, and a corridor is a space in every style
        self.assertEqual((py_maze.BLOCK_STYLE.chaser,
                          py_maze.BLOCK_STYLE.box,
                          py_maze.BLOCK_STYLE.guide),
                         (py_maze.CHASER_MARKER, py_maze.BOX_MARKER,
                          py_maze.GUIDE_MARKER))

    def test_the_box_style_keeps_the_door_the_ascii_glyphs_settled(self):
        # the light cross is lighter than the asterisk the door's
        # glyph was picked against, so `#` out-weighs this wall as
        # well and the argument holds unchanged. A style re-picking it
        # anyway would be making that argument a second time against a
        # wall it already answers
        self.assertEqual(py_maze.BOX_DRAWING_STYLE,
                         py_maze.ASCII_STYLE._replace(
                             wall=py_maze.BOX_DRAWING_STYLE.wall))

    def test_no_style_re_picks_a_marker_outside_its_wall_and_door(self):
        # each argument is made once: ASCII_STYLE names the module
        # constants and a style inherits every field its own wall
        # leaves standing, so the registry holds no second answer for
        # the player, the pickup or a mode's corridor markers
        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                self.assertEqual(
                    style._replace(wall=py_maze.WALL_MARKER,
                                   door=py_maze.DOOR_MARKER),
                    py_maze.ASCII_STYLE)

    def test_every_style_draws_a_door_apart_from_wall_and_corridor(self):
        # a shut door has to read as something other than the wall it
        # is set against, a door nobody can pick out of the wall being
        # a door nobody finds, and as something other than the
        # corridor it stands in, which is what it is pretending not to
        # be
        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                self.assertNotEqual(style.door, style.wall)
                self.assertNotEqual(style.door, style.open_cell)

    def test_every_style_is_described_for_the_help_text(self):
        # the note lives beside the style so a new one is a single
        # entry to add, which is only true while the two agree
        self.assertEqual(set(py_maze.STYLE_NOTES), set(py_maze.STYLES))

    def test_a_style_is_looked_up_by_the_name_it_answers_to(self):
        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                self.assertIs(py_maze.named_style(name), style)

    def test_a_name_no_style_answers_to_names_the_ones_that_do(self):
        with self.assertRaises(ValueError) as caught:
            py_maze.named_style('lattice')

        for name in py_maze.STYLES:
            with self.subTest(style=name):
                self.assertIn(name, str(caught.exception))


class TestDrawableStyle(unittest.TestCase):
    # a style outside ASCII is a request rather than a setting: the
    # destination has to be able to draw it, which is the question the
    # win banner already asks of can_display before it is printed

    def stream_with(self, encoding):
        # Returns:
        #     A stream naming an encoding and answering as a file
        #     rather than a console, so the code page is what decides
        #     and the cell-width half of can_display does not answer
        #     for it

        stream = mock.Mock()
        stream.encoding = encoding
        return stream

    def console_with(self, encoding='utf-8'):
        # Returns:
        #     A stream standing in for a console screen buffer rather
        #     than a file: it names an encoding and answers as a
        #     terminal, so the cell-width half of can_display is the
        #     half that decides for it

        stream = mock.Mock()
        stream.encoding = encoding
        return stream

    def on_a_console(self, terminal=True):
        # the classic console host a style is drawn to, as can_display
        # reads it off: the platform, whether the stream is a terminal
        # at all, and Windows Terminal not having announced itself.
        # Built the way TestCanDisplay.on_windows builds one, that
        # being the class that covers this branch for can_display
        # itself
        #
        # Returns:
        #     A context manager holding all three in place

        environment = dict(os.environ)
        environment.pop(py_maze.WINDOWS_TERMINAL_VARIABLE, None)

        stack = contextlib.ExitStack()
        stack.enter_context(mock.patch.object(sys, 'platform', 'win32'))
        stack.enter_context(mock.patch.dict(os.environ, environment,
                                            clear=True))
        stack.enter_context(mock.patch.object(py_maze.rendering,
                                              'is_a_terminal',
                                              return_value=terminal))
        return stack

    def test_a_destination_that_draws_the_style_gets_the_style(self):
        self.assertIs(py_maze.drawable_style('box',
                                             self.stream_with('utf-8')),
                      py_maze.BOX_DRAWING_STYLE)

    def test_a_destination_that_cannot_carry_it_gets_the_default(self):
        for encoding in ('ascii', 'cp1252'):
            for name in ('box', 'block'):
                with self.subTest(encoding=encoding, style=name):
                    self.assertIs(
                        py_maze.drawable_style(
                            name, self.stream_with(encoding)),
                        py_maze.ASCII_STYLE)

    def test_a_legacy_code_page_that_does_carry_it_keeps_it(self):
        # the fallback is a measurement rather than a rule about
        # Unicode: both walls are in cp437, which is the code page a
        # Windows console is likeliest to be on
        self.assertIs(py_maze.drawable_style('block',
                                             self.stream_with('cp437')),
                      py_maze.BLOCK_STYLE)

    def test_a_caller_naming_no_style_gets_the_default(self):
        self.assertIs(
            py_maze.drawable_style(stream=self.stream_with('ascii')),
            py_maze.ASCII_STYLE)

    def test_the_whole_style_falls_back_rather_than_the_marker(self):
        # a picture half in one style and half in another is a worse
        # answer than either on its own, and nothing about the rule is
        # tied to the wall being the field that failed. The style
        # written here draws an ASCII wall and a pickup no code page
        # carries, and the whole of it gives way
        unwritable = py_maze.ASCII_STYLE._replace(
            collectible='\N{PARTY POPPER}')

        with mock.patch.dict(py_maze.rendering.STYLES,
                             {'poppers': unwritable}):
            drawn = py_maze.drawable_style('poppers',
                                           self.stream_with('ascii'))

        self.assertIs(drawn, py_maze.ASCII_STYLE)

    def test_a_console_cell_refuses_a_style_its_encoding_would_carry(self):
        # the half of can_display every other test in this class
        # settles away from, and the only half a real console was
        # measured refusing on. Read back at chcp 437, 1252 and 65001,
        # sys.stdout.encoding is utf-8 on all three and can_encode
        # passed everything asked of it; the one refusal in 18 console
        # runs was the cell half turning down the win banner's party
        # popper on every one of the three code pages. So the path a
        # style would really fall back on at a console is this one, and
        # the style written here is the one that takes it: a character
        # above the basic multilingual plane, which the encoding lets
        # through and a UCS-2 cell cannot hold
        unwritable = py_maze.ASCII_STYLE._replace(
            collectible='\N{PARTY POPPER}')
        console = self.console_with()

        with mock.patch.dict(py_maze.rendering.STYLES,
                             {'poppers': unwritable}), self.on_a_console():
            drawn = py_maze.drawable_style('poppers', console)

            # what makes the fallback above the cell half's rather
            # than the encoding's: the code page carries every
            # character of the style it just gave way for
            self.assertTrue(py_maze.can_encode(''.join(unwritable),
                                               console))

        self.assertIs(drawn, py_maze.ASCII_STYLE)

    def test_the_same_console_keeps_a_style_it_can_draw(self):
        # the control the test above needs: a console stand-in that
        # refused everything would pass it without reading a style at
        # all. Both shipped walls are inside the plane, so the cell
        # half has nothing to object to and the style asked for is the
        # style drawn
        with self.on_a_console():
            for name, style in py_maze.STYLES.items():
                with self.subTest(style=name):
                    self.assertIs(
                        py_maze.drawable_style(name, self.console_with()),
                        style)

    def test_a_name_no_style_answers_to_is_refused_before_the_stream(self):
        with self.assertRaises(ValueError):
            py_maze.drawable_style('lattice', self.stream_with('utf-8'))

    def test_standard_output_is_the_destination_it_asks_about(self):
        with mock.patch.object(sys, 'stdout', self.stream_with('ascii')):
            self.assertIs(py_maze.drawable_style('box'), py_maze.ASCII_STYLE)


class TestDrawingInAStyle(unittest.TestCase):
    # what a style reaches: the grid, the markers laid over it and the
    # solver's frames. The file a maze is saved as is the one drawing
    # it deliberately does not reach, and that is read here too

    def grid(self):
        # Returns:
        #     The fixed maze the documentation draws
        return py_maze.MazeGenerator(6, 6, seed=2024).generate()

    def walls_of(self, lines, wall):
        # which cells of a drawn maze hold a wall, whatever the wall
        # was drawn with
        #
        # Args:
        #     lines: The maze as drawn, one string per row
        #     wall: The character a wall is drawn with there
        #
        # Returns:
        #     list: One list of booleans per row

        return [[char == wall for char in line] for line in lines]

    def test_a_grid_drawn_with_no_style_is_drawn_with_the_default(self):
        grid = self.grid()

        self.assertEqual(py_maze.maze_lines(grid),
                         py_maze.maze_lines(grid, style=py_maze.ASCII_STYLE))
        self.assertIn(py_maze.WALL_MARKER, py_maze.maze_lines(grid)[0])

    def test_a_style_changes_the_characters_and_not_the_maze(self):
        grid = self.grid()
        plain = py_maze.maze_lines(grid)

        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                drawn = py_maze.maze_lines(grid, style=style)

                self.assertEqual(self.walls_of(drawn, style.wall),
                                 self.walls_of(plain, py_maze.WALL_MARKER))

    def test_print_maze_draws_between_the_markers_in_the_style(self):
        written = io.StringIO()
        py_maze.print_maze(self.grid(), stream=written,
                           style=py_maze.BLOCK_STYLE)
        printed = written.getvalue().splitlines()

        self.assertEqual((printed[0], printed[-1]), ('start', 'end'))
        self.assertEqual(printed[1:-1],
                         py_maze.maze_lines(self.grid(),
                                            style=py_maze.BLOCK_STYLE))

    def test_the_overlays_draw_what_the_style_they_are_given_draws(self):
        # this reads wider than it is: BLOCK_STYLE.solution and
        # BLOCK_STYLE.collectible are the module constants themselves,
        # so it holds against an overlay that ignored the style it was
        # handed. TestEveryFieldOfAStyleDraws is where those two fields
        # are actually read
        self.assertEqual(
            py_maze.solution_overlay([(1, 1)], py_maze.BLOCK_STYLE),
            [(py_maze.BLOCK_STYLE.solution, {(1, 1)})])
        self.assertEqual(
            py_maze.collectible_overlay({(1, 1)}, py_maze.BLOCK_STYLE),
            [(py_maze.BLOCK_STYLE.collectible, {(1, 1)})])

    def test_an_overlay_given_no_style_draws_the_default_marker(self):
        self.assertEqual(py_maze.solution_overlay([(1, 1)]),
                         [(py_maze.SOLUTION_MARKER, {(1, 1)})])
        self.assertEqual(py_maze.collectible_overlay({(1, 1)}),
                         [(py_maze.COLLECTIBLE_MARKER, {(1, 1)})])

    def test_the_solver_names_the_markers_its_frames_were_drawn_with(self):
        # the legend under a frame says which character is which, so it
        # is read out of the same style the frame above it was drawn in
        #
        # The wall is the only field of BLOCK_STYLE this can tell from
        # a module constant, so the three markers below hold against a
        # legend that named the constants instead.
        # TestEveryFieldOfAStyleDraws is where the legend is read
        # against a style whose fields are its own
        written = io.StringIO()
        py_maze.animate_search(self.grid(), stream=written,
                               clear=lambda: None, pause=lambda delay: None,
                               style=py_maze.BLOCK_STYLE)
        legend = written.getvalue().splitlines()[-1]

        self.assertIn(py_maze.BLOCK_STYLE.wall, written.getvalue())
        for marker in (py_maze.BLOCK_STYLE.frontier,
                       py_maze.BLOCK_STYLE.visited,
                       py_maze.BLOCK_STYLE.solution):
            with self.subTest(marker=marker):
                self.assertIn(marker, legend)

    def test_a_save_file_is_drawn_in_the_default_style(self):
        # the format fixes the characters a picture is read back from,
        # so save_lines passes no style whatever a run is drawing in: a
        # file drawn with the lattice is one parse_save turns down
        written = '\n'.join(py_maze.save_lines(self.grid(), {(1, 1)}))

        self.assertIn(py_maze.WALL_MARKER, written)
        for name, style in py_maze.STYLES.items():
            if name == py_maze.DEFAULT_STYLE:
                continue
            with self.subTest(style=name):
                self.assertNotIn(style.wall, written)


class TestRedrawInAStyle(unittest.TestCase):
    # a style reaches the redraw as well as the picture, and the redraw
    # is the one thing a style could break that nothing else here walks:
    # every other style test reads maze_lines, the overlays, the legend
    # or which style a game was handed, and every redraw test plays in
    # ascii. frame_diff compares whole lines, so a wall that is neither
    # a space nor an asterisk cannot change which rows a move rewrites -
    # which is a reading of the code until a game is actually played in
    # a style and the screen read back

    # the fixed maze the documentation draws
    CELLS = 6
    SEED = 2024

    # a dozen moves with two turns and a backtrack among them, so the
    # redraw is asked for a row the player left, a row it arrived on,
    # and rows it has already been down once. Every one of them lands
    # on a new cell, so no move is a frame that changed nothing
    ROUTE = ['s', 's', 's', 'd', 'd', 's', 's', 'a', 'a', 'd', 'd', 'w']

    # the three widths the console reading was taken at. 100 columns
    # is wider than the 60 character controls line, so nothing wraps
    # and a move writes the rows it changed; 40 and 15 are narrower, so
    # the controls line is carried onto the row below and render draws
    # every frame whole instead. The first two are the two halves of
    # the redraw and a style has to be invisible to both, and 15 is
    # where the foot stands tallest over a maze that still fits a row
    WIDE = 100
    NARROW = 40
    TIGHT = 15

    # every width the pin is taken at, widest first
    WIDTHS = (WIDE, NARROW, TIGHT)

    # rows enough that fit_frame never cuts the frame, at every one of
    # those widths: the seed=2024 play frame occupies 18, 19 and 22 rows
    # at them, so all 18 of its lines come back untouched and the pin
    # compares two screens rather than two windows
    LINES = 24

    def grid(self):
        return py_maze.MazeGenerator(self.CELLS, self.CELLS,
                                     seed=self.SEED).generate()

    def walk(self, style, width):
        # play the fixed route on a console of the given width
        #
        # Returns:
        #     tuple: (the session, the screen it was played on). The
        #     screen is read from what was written while the game was
        #     still running, since what the end of it prints scrolls a
        #     screen the frame already fills

        session = PlaySession(self.ROUTE + ['q'], grid=self.grid(),
                              style=style)
        session.play(sizes=[terminal_size(width, self.LINES)])

        return session, session.screen(height=self.LINES, width=width,
                                       text=session.played())

    def written_per_move(self, width):
        # Returns:
        #     list: Characters written while each move of the route was
        #     handled, which is a whole frame or the rows that changed

        session, _ = self.walk(py_maze.ASCII_STYLE, width)
        return [sum(len(write) for write in session.after(index))
                for index in range(len(self.ROUTE))]

    def test_a_style_changes_the_wall_and_nothing_else_on_the_screen(self):
        # the whole claim, read off the screen rather than off the
        # frame: a dozen moves played in block leave the screen the
        # same walk in ascii left, once the block is put back to the
        # asterisk it stands in for
        for width in self.WIDTHS:
            with self.subTest(width=width):
                _, plain = self.walk(py_maze.ASCII_STYLE, width)
                _, drawn = self.walk(py_maze.BLOCK_STYLE, width)
                blocks = drawn.lines()

                self.assertTrue(any(py_maze.BLOCK_STYLE.wall in line
                                    for line in blocks),
                                'nothing was drawn in the style')
                self.assertNotEqual(blocks, plain.lines(),
                                    'the two walks drew the same wall')
                self.assertEqual(
                    [line.replace(py_maze.BLOCK_STYLE.wall,
                                  py_maze.WALL_MARKER) for line in blocks],
                    plain.lines())

    def test_every_style_there_is_redraws_the_screen_alike(self):
        # the pin above is taken against block because a console
        # reading U+2588 back is what raised this. The registry is
        # walked here as well, so a fourth style cannot ship without
        # the same reading being taken of it
        _, plain = self.walk(py_maze.ASCII_STYLE, self.WIDE)

        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                _, drawn = self.walk(style, self.WIDE)

                self.assertEqual(
                    [line.replace(style.wall, py_maze.WALL_MARKER)
                     for line in drawn.lines()],
                    plain.lines())

    def test_the_two_widths_are_the_two_halves_of_the_redraw(self):
        # what makes reading the screen at both widths worth the
        # second walk. At the wide one a move writes less than the
        # frame has characters, so it is a difference; at the narrow
        # one it writes more than the whole frame, every row being
        # addressed by an escape of its own. A pin taken at one width
        # alone would say nothing about the other
        whole = sum(len(line) for line
                    in py_maze.MazeGame(self.grid()).frame())

        wide = self.written_per_move(self.WIDE)
        narrow = self.written_per_move(self.NARROW)

        self.assertLess(max(wide), whole)
        self.assertGreater(min(narrow), whole)
        self.assertGreater(min(narrow), max(wide))


class TestEveryFieldOfAStyleDraws(unittest.TestCase):
    # every shipped style is ASCII_STYLE._replace() of one field or of
    # two, so at least ten of the twelve fields hold the same character
    # in every one of them: a test comparing a field against
    # BLOCK_STYLE.<field> is comparing it against the module constant it
    # replaced, and passes against code that ignores the style it was
    # handed. A library caller building a MazeStyle of its own is the
    # case that breaks, and this is the style that breaks it - twelve
    # distinct characters, none of them a marker any module defines

    STYLE = py_maze.MazeStyle(wall='W', open_cell='_', player='P',
                              solution='S', frontier='F', visited='V',
                              hint='H', collectible='C', chaser='R',
                              door='D', box='B', guide='G')

    # the markers the modules define, which the style above shares
    # none of. Every one of them is what a field falls back to once
    # the field stops being read
    MARKERS = frozenset('* o.?~$X#&@')

    # one name to a field of MazeStyle, in the order the fields are
    # written, named here once for the three tests that read them
    # rather than spelled out in each. Because the names are here
    # rather than only the count,
    # test_the_twelve_named_markers_are_every_marker_the_module_
    # defines fails by naming a marker left off, where the count this
    # list used to be read by failed as `len(fallbacks) != 7`
    #
    # A marker a module defines and no field of a style draws has no
    # place on this list, and the pair of counts is what says so: the
    # set comparison names it as undefined-or-unlisted, and listing it
    # here anyway fails `len(FALLBACK_MARKER_NAMES)` against
    # `len(MazeStyle._fields)` instead, which is the reading that asks
    # for a list of its own. There is no such marker today - every one
    # of the twelve is a field - and that is the claim those two
    # readings hold.
    #
    # Four literals hold the figures this class states in prose, so a
    # sentence that goes stale fails rather than merely reads wrong:
    # `len(MazeStyle._fields)` at 12, `len(MARKERS)` at 11 and
    # `len(fallbacks)` at 11 in
    # test_the_twelve_fields_fall_back_to_eleven_characters, and
    # `len(named)` at 12 in the check above it. Reading any of them
    # off the lists instead would make the claim cheap and leave the
    # prose unheld, which is what 1.0.0a19 did when its comments said
    # eight characters where there were seven
    #
    # A thirteenth field is the field in STYLE, a line here, a
    # character in MARKERS above, all four literals, and the prose
    # those four send an editor to - this class's opening comment,
    # this comment, the comment in
    # test_no_shipped_style_can_tell_a_field_from_its_marker, both
    # comments in
    # test_every_mode_draws_its_whole_play_screen_from_the_style, the
    # comment above `len(named)` in
    # test_the_twelve_named_markers_are_every_marker_the_module_
    # defines, the sentence inside
    # test_the_twelve_fields_fall_back_to_eleven_characters, and both
    # test names carrying a figure, eleven and twelve
    #
    # A thirteenth marker drawn with a glyph of its own is that same
    # list without the field in STYLE, `len(MazeStyle._fields)` being
    # the one literal a marker outside the style leaves where it is.
    # Until `len(named)` was pinned the two test names were free: the
    # counts were updated, the suite was green, and the class went on
    # naming twelve markers over thirteen
    #
    # Neither case is given a total on purpose. A total is one more
    # figure stated in prose and held by nothing, and this comment
    # has already had two of them wrong
    FALLBACK_MARKER_NAMES = ('WALL_MARKER', 'OPEN_MARKER', 'PLAYER_MARKER',
                             'SOLUTION_MARKER', 'FRONTIER_MARKER',
                             'VISITED_MARKER', 'HINT_MARKER',
                             'COLLECTIBLE_MARKER', 'CHASER_MARKER',
                             'DOOR_MARKER', 'BOX_MARKER', 'GUIDE_MARKER')

    # open cells of the fixed maze the solution does not run through,
    # so a pickup laid on one is a cell the solution overlay is not
    # also claiming
    PICKUPS = frozenset([(3, 1), (5, 5)])

    # two open cells a hint can light that are neither the player's
    # nor a pickup's, the three overlays of a play screen being read
    # in that order
    HINTS = frozenset([(1, 1), (1, 2)])

    def grid(self):
        return py_maze.MazeGenerator(6, 6, seed=2024).generate()

    def rows_of(self, frame, grid):
        # the maze rows of a play screen, without the start and end
        # markers around them
        return frame[1:1 + len(grid)]

    def frames_of(self, written):
        # the maze rows of every frame the solver drew, read between
        # the markers print_maze writes around a picture
        #
        # Returns:
        #     list: One list of rows per frame

        frames, rows = [], None
        for line in written.splitlines():
            if line == 'start':
                rows = []
            elif line == 'end':
                frames.append(rows)
                rows = None
            elif rows is not None:
                rows.append(line)

        return frames

    def modules(self):
        # every module of the package, imported, so that what a module
        # defines can be read rather than what the package re-exports
        #
        # The tree is walked through package_modules() rather than read
        # off PACKAGE_MODULES so that __init__.py, __main__.py, and a
        # module added to the package and to nothing else are all read.
        # The width check above holds PACKAGE_MODULES to the tree in
        # one direction only - every name in it is a file - so a new
        # module is a file the walk finds and the tuple has not heard
        # of
        #
        # Yields:
        #     module: Each one, the package itself included

        for path in package_modules():
            name = path[:-len('.py')].replace('/', '.')
            if name.endswith('.__init__'):
                name = name[:-len('.__init__')]
            yield importlib.import_module(name)

    def test_the_style_shares_no_character_with_a_module_marker(self):
        # what makes every test below mean anything. Without it a
        # field read off the style is the character the module would
        # have drawn anyway, and the assertion holds whether the field
        # was read or not
        self.assertEqual(len(set(self.STYLE)), len(self.STYLE))
        self.assertEqual(set(self.STYLE) & self.MARKERS, frozenset())

        for name in self.FALLBACK_MARKER_NAMES:
            with self.subTest(marker=name):
                self.assertIn(getattr(py_maze, name), self.MARKERS)

    def test_the_twelve_named_markers_are_every_marker_the_module_defines(
            self):
        # the list above is written out by hand, and MARKERS is the
        # characters it holds. A marker added to a module and left off
        # it - the glyph a style field the roadmap still owes would
        # arrive with - is read by nothing: the loop above walks the
        # names it was given, and the counts below hold the list
        # against itself rather than against the module. So the
        # modules are read back, and a marker left unlisted is named
        # rather than reported as a count that moved
        #
        # dir(py_maze) was what this read until 1.0.0a22, and it holds
        # what the package re-exports rather than what a module
        # defines. That covered half the hole this check was written
        # for: a DOORWAY_MARKER added to py_maze/rendering.py and left
        # out of rendering.__all__ is defined, unexported, absent from
        # the package's own dir(), and was passed over in silence by
        # the reading that was meant to name it. __all__ is the line a
        # new constant is easiest to miss, so the unexported half is
        # the likelier one for the glyph still owed to arrive in
        named = set(self.FALLBACK_MARKER_NAMES)
        defined = {attribute for module in self.modules()
                   for attribute in dir(module)
                   if attribute.endswith('_MARKER')}

        # the figure this check's own name states, which nothing read
        # until 1.0.0a23. The comparison below is a set against a set,
        # so a thirteenth marker listed above and defined in a module
        # passes it, and the count a thirteenth marker does move -
        # `len(MARKERS)`, where it is drawn with a glyph of its own -
        # is updated and green while this name and the sentence in
        # test_the_twelve_fields_fall_back_to_eleven_characters go on
        # saying twelve
        #
        # It is also the only reading that holds the length of the
        # list at all. MARKERS holds characters rather than names, so
        # a thirteenth marker drawn with one of the eleven glyphs it
        # already holds - as FRONTIER_MARKER and HINT_MARKER already
        # share one - moves no count in this class whatever, and this
        # is the only reading it fails
        self.assertEqual(len(named), 12)
        self.assertEqual(defined, named,
                         'a marker on one of these and not the other is '
                         'either unread here or no longer defined')

    def test_the_twelve_fields_fall_back_to_eleven_characters(self):
        # the figures the comments of this class state, read off the
        # sets rather than left to a reader to count. MARKERS holds
        # eleven characters for twelve module markers, so what the
        # twelve style fields fall back to is eleven characters over
        # twelve fields - FRONTIER_MARKER and HINT_MARKER are both
        # `?`, which is the one glyph two fields share.
        #
        # Every marker a module defines is a field of a style since
        # the door became one, so the characters the fields fall back
        # to are the whole of MARKERS rather than a part of it. That
        # equality is the claim: a marker drawn by no field would
        # leave a character on the right-hand side with nothing on
        # the left to answer for it
        #
        # Three of the four figures are pinned below. The twelve
        # markers is pinned by `len(named)` in the check above, which
        # is where it has to be - nothing here reads the names, so
        # this sentence stated it unheld until 1.0.0a23
        fallbacks = frozenset(getattr(py_maze, name)
                              for name in self.FALLBACK_MARKER_NAMES)

        self.assertEqual(len(self.FALLBACK_MARKER_NAMES),
                         len(py_maze.MazeStyle._fields))
        self.assertEqual(len(py_maze.MazeStyle._fields), 12)
        self.assertEqual(len(self.MARKERS), 11)
        self.assertEqual(fallbacks, self.MARKERS)
        self.assertEqual(len(fallbacks), 11)

    def test_no_shipped_style_can_tell_a_field_from_its_marker(self):
        # why the style above had to be written rather than taken from
        # the registry: a shipped style replaces its wall, and the
        # block style its door with it, so every field it did not
        # replace holds the module constant itself. Read as the fields
        # it keeps rather than as a fixed list of two, so a style that
        # comes to re-pick a third is read for what it kept
        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                kept = {drawn for field, drawn
                        in zip(style._fields, style)
                        if drawn == getattr(py_maze.ASCII_STYLE, field)}

                self.assertLessEqual(kept, self.MARKERS)
                self.assertGreater(len(kept), 1,
                                   '%s keeps nothing of the default, so '
                                   'the style above is unnecessary' % name)

    def test_the_grid_draws_its_walls_and_its_open_cells_from_the_style(self):
        grid = self.grid()

        self.assertEqual(
            py_maze.maze_lines(grid, style=self.STYLE),
            [''.join(self.STYLE.wall if wall else self.STYLE.open_cell
                     for wall in row) for row in grid])

    def test_each_overlay_draws_its_cells_with_the_field_it_belongs_to(self):
        grid = self.grid()
        route = py_maze.solve_maze(grid)
        self.assertFalse(self.PICKUPS & set(route),
                         'a pickup was laid on the solution')

        drawn = py_maze.maze_lines(
            grid,
            py_maze.collectible_overlay(self.PICKUPS, self.STYLE) +
            py_maze.solution_overlay(route, self.STYLE),
            self.STYLE)

        for x, y in sorted(self.PICKUPS):
            with self.subTest(pickup=(x, y)):
                self.assertEqual(drawn[y][x], self.STYLE.collectible)
        for x, y in route:
            with self.subTest(step=(x, y)):
                self.assertEqual(drawn[y][x], self.STYLE.solution)

        self.assertLessEqual(set(''.join(drawn)), set(self.STYLE))

    def test_the_solver_draws_and_names_the_markers_of_the_style(self):
        written = io.StringIO()
        py_maze.animate_search(self.grid(), stream=written,
                               clear=lambda: None, pause=lambda delay: None,
                               style=self.STYLE)
        frames = self.frames_of(written.getvalue())
        legend = written.getvalue().splitlines()[-1]

        self.assertTrue(frames, 'the solver drew no frame at all')
        drawn = set(''.join(''.join(rows) for rows in frames))
        self.assertLessEqual(drawn, set(self.STYLE))

        # the three fields a search frame is laid over with, each of
        # them on the screen and named under it
        for field in ('frontier', 'visited', 'solution'):
            with self.subTest(field=field):
                self.assertIn(getattr(self.STYLE, field), drawn)
                self.assertIn(getattr(self.STYLE, field), legend)

    def test_the_play_screen_draws_the_player_the_hint_and_the_pickup(self):
        grid = self.grid()
        game = py_maze.MazeGame(grid, collectibles=self.PICKUPS,
                                style=self.STYLE)

        # frame() is what is under test, and show_hint renders and
        # sleeps before clearing the cells again, so the cells a hint
        # lights are set here the way the hint sets them
        game.hint_cells = set(self.HINTS)
        rows = self.rows_of(game.frame(), grid)

        self.assertEqual(rows[game.player_y][game.player_x],
                         self.STYLE.player)
        for x, y in sorted(self.HINTS):
            with self.subTest(hint=(x, y)):
                self.assertEqual(rows[y][x], self.STYLE.hint)
        for x, y in sorted(self.PICKUPS):
            with self.subTest(pickup=(x, y)):
                self.assertEqual(rows[y][x], self.STYLE.collectible)

        self.assertLessEqual(set(''.join(rows)), set(self.STYLE))

    def test_every_mode_draws_its_whole_play_screen_from_the_style(self):
        # a mode lays its own markers over the maze, and those are
        # fields of the style since the door became one, so a play
        # screen carries nothing the style was not asked for. Nothing
        # is subtracted before the reading: the four a mode draws used
        # to be, and a screen that drew its door as `#` passed while
        # saying the opposite of what a shut door means beside a full
        # block
        grid = self.grid()

        for name in py_maze.MODES:
            with self.subTest(mode=name):
                # the pickups come in with the game and the hint cells
                # are set the way show_hint sets them, so a mode's
                # screen carries five of the eight fields rather than
                # the wall, the open cell and the player alone
                game = py_maze.game_mode(name)(grid, self.PICKUPS,
                                               style=self.STYLE)
                game.hint_cells = set(self.HINTS)
                rows = self.rows_of(game.frame(), grid)

                self.assertEqual(rows[game.player_y][game.player_x],
                                 self.STYLE.player)
                for x, y in sorted(self.HINTS):
                    with self.subTest(hint=(x, y)):
                        self.assertEqual(rows[y][x], self.STYLE.hint)
                for x, y in sorted(self.PICKUPS):
                    with self.subTest(pickup=(x, y)):
                        self.assertEqual(rows[y][x], self.STYLE.collectible)

                self.assertLessEqual(set(''.join(rows)), set(self.STYLE))

    def test_a_mode_draws_its_own_four_markers_from_the_style(self):
        # the check above reads a screen for what it may not carry.
        # This one reads it for what it must: the four fields a mode
        # lays over the maze, each on the cell the mode put it on.
        # Without it a mode drawing all four from the module constants
        # fails nothing here, the subset above holding on characters
        # it never reached
        grid = self.grid()

        quest = py_maze.game_mode('quest')(grid, style=self.STYLE)
        doors, boxes, guide = quest.quest.drawn()
        rows = self.rows_of(quest.frame(), grid)

        self.assertTrue(doors and boxes and guide,
                        'the quest laid nothing on the maze to read')
        for x, y in doors:
            with self.subTest(door=(x, y)):
                self.assertEqual(rows[y][x], self.STYLE.door)
        for x, y in sorted(boxes):
            with self.subTest(box=(x, y)):
                self.assertEqual(rows[y][x], self.STYLE.box)
        self.assertEqual(rows[guide[1]][guide[0]], self.STYLE.guide)

        # the chaser is drawn from the step the chase starts on, so a
        # frame built before that carries no chaser at all
        chase = py_maze.game_mode('chase')(grid, style=self.STYLE)
        chase.chaser.start(0)
        x, y = chase.chaser.cell()

        self.assertEqual(self.rows_of(chase.frame(), grid)[y][x],
                         self.STYLE.chaser)


class TestStyleOption(MainRunner, unittest.TestCase):
    # --style is how a run picks its characters. A run naming none has
    # to draw exactly what it drew before the option existed, which is
    # most of what is read here

    def drawn(self, name=None, rest=()):
        # the maze one run printed, in the style named or in none
        #
        # Args:
        #     name: The style to name, or None to name none at all
        #     rest: Any further options the run is given, for a
        #         picture that takes more than a style to draw
        #
        # Returns:
        #     str: The picture, without the markers around it

        argv = ['-d', 'easy', '--seed', '2024', '-q']
        if name is not None:
            argv += ['--style', name]

        output, _ = self.run_main(argv + list(rest))
        return self.maze_of(output)

    def test_the_option_defaults_to_the_style_py_maze_always_drew(self):
        parsed = py_maze.build_parser().parse_args([])

        self.assertEqual(parsed.style, py_maze.DEFAULT_STYLE)
        self.assertEqual(self.drawn(), self.drawn(py_maze.DEFAULT_STYLE))
        self.assertIn(py_maze.WALL_MARKER, self.drawn())

    def test_each_style_draws_the_same_maze_with_its_own_wall(self):
        plain = self.drawn()

        for name, style in py_maze.STYLES.items():
            with self.subTest(style=name):
                drawn = self.drawn(name)

                self.assertIn(style.wall, drawn)
                self.assertEqual([char == style.wall for char in drawn],
                                 [char == py_maze.WALL_MARKER
                                  for char in plain])

    def test_the_help_text_names_every_style_there_is(self):
        # the names go in the help the way --algorithm lists its own,
        # so a reader of --help need not guess what --style takes
        block = re.search(r'^  --style\s+(.*?)(?=^  -|\Z)',
                          py_maze.build_parser().format_help(),
                          re.DOTALL | re.MULTILINE)
        self.assertIsNotNone(block, '--help says nothing about --style')
        said = ' '.join(block.group(1).split())

        for name, note in py_maze.STYLE_NOTES.items():
            with self.subTest(style=name):
                self.assertIn('%s (%s)' % (name, note), said)

        self.assertIn('default: %s' % py_maze.DEFAULT_STYLE, said)

    def test_a_name_no_style_answers_to_is_an_option_error(self):
        code, said, _ = self.run_main_failing(['--style', 'lattice'])

        self.assertEqual(code, py_maze.EXIT_USAGE)
        self.assertIn('--style', said)

    def test_the_run_settles_the_style_against_the_destination(self):
        # the fallback only reaches a run that asks the question with
        # one in it. named_style answers for the name alone, so a run
        # reading its style that way draws a wall its console cannot
        # and never falls back at all
        with mock.patch.object(py_maze.cli, 'drawable_style',
                               wraps=py_maze.drawable_style) as asked:
            self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                           '--style', 'block'])

        asked.assert_called_once_with('block')

    def test_a_quest_run_draws_its_doors_in_the_style_it_drew_in(self):
        # the picture a run prints carries a mode's markers as well, so
        # the style has to reach the overlay a quest is drawn with and
        # not the lattice under it alone. A door drawn `#` beside a
        # full block reads lighter than the wall it is set against,
        # which is the one thing a shut door must not do
        drawn = self.drawn('block', ['--mode', 'quest'])

        self.assertIn(py_maze.BLOCK_STYLE.door, drawn)
        self.assertNotIn(py_maze.DOOR_MARKER, drawn)

    def test_a_run_drawing_in_a_style_still_saves_in_the_default(self):
        # the picture and the file part here: a save file is read back
        # with the characters the format fixes, so the one thing the
        # option must not reach is the file
        output, _ = self.run_main(['-d', 'easy', '--seed', '2024', '-q',
                                   '--style', 'block', '-o',
                                   py_maze.STDIO_PATH])

        self.assertNotIn(py_maze.BLOCK_STYLE.wall, output)
        self.assertEqual(py_maze.parse_save(output).grid,
                         py_maze.MazeGenerator(6, 6, seed=2024).generate())

    def test_every_mode_plays_in_the_style_it_was_handed(self):
        # the style belongs to no mode, so every mode names it rather
        # than leaving it among the settings the modes read one each
        # of: the mode that forgot would draw the default on its play
        # screen while the picture above it drew what was asked for
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        for name in py_maze.MODES:
            with self.subTest(mode=name):
                game = py_maze.game_mode(name)(grid,
                                               style=py_maze.BLOCK_STYLE)

                self.assertIs(game.style, py_maze.BLOCK_STYLE)
                self.assertIn(py_maze.BLOCK_STYLE.wall, game.frame()[1])

    def test_a_game_given_no_style_draws_the_default(self):
        game = py_maze.MazeGame(
            py_maze.MazeGenerator(6, 6, seed=2024).generate())

        self.assertIs(game.style, py_maze.ASCII_STYLE)
        self.assertIn(py_maze.WALL_MARKER, game.frame()[1])

    def test_the_game_is_built_in_the_style_it_is_handed(self):
        # the run settles the style once and hands it on, so the game
        # is built from what it was given rather than from the option
        # read a second time
        args = py_maze.build_parser().parse_args(['--style', 'block'])
        grid = py_maze.MazeGenerator(6, 6, seed=2024).generate()

        game = py_maze.build_game(args, grid,
                                  style=py_maze.BOX_DRAWING_STYLE)

        self.assertIs(game.style, py_maze.BOX_DRAWING_STYLE)


class TestTheLegacyWriterReadsALegacyCodePage(unittest.TestCase):
    # the one claim the Drawing Styles paragraph makes that the suite
    # pinned only by its wording. `PYTHONLEGACYWINDOWSSTDIO=1` puts the
    # legacy stdio writer back in front of the console, and the
    # paragraph says what `sys.stdout.encoding` reads there - a legacy
    # code page rather than the utf-8 the same console answers without
    # the variable, which is what lets the fallback fire at all. The
    # sentence has been corrected three times now, and
    # `test_the_section_says_which_code_page_the_legacy_writer_reads`
    # checks that the paragraph *says* the pair rather than that the
    # pair is true, which a fourth misreading would pass exactly as the
    # first three did.
    #
    # This asserts the behaviour. The console's output code page is put
    # somewhere GetACP() is not, a child is run over that console with
    # the variable set, and its `sys.stdout.encoding` is read: it names
    # one of those two code pages, and which one is the interpreter's
    # answer rather than this project's. An interpreter without the fix
    # for CPython gh-86427 names cp<GetACP()>; one carrying it names
    # cp<the console's>. A second child over the same console without
    # the variable is the control that keeps a reading which refused
    # everything from passing: CPython writes to a console through
    # WriteConsoleW, so that one names utf-8 whatever `chcp` is.
    #
    # Measured 11-24-26 on conhost at `chcp` 437, 1252 and 65001:
    # cp1252 on all three with the variable and utf-8 on all three
    # without it. Measured again on `windows-latest` on 12-24-26, run
    # 51632803405, where the console sits at 437 and GetACP() is 1252:
    # cp1252 on Python 3.10, 3.11 and 3.12 and cp437 on 3.13, which is
    # the reading that took this class off asserting the ANSI page
    # alone. Everything here is Windows and a console: the other eleven
    # combinations of the matrix skip, and so does a Windows run with
    # no console attached, there being no console code page to move
    #
    # The child writes its answer to a file rather than to its own
    # standard output, because its standard output is the console the
    # measurement is about: a pipe would not be one, and the legacy
    # writer only ever stands in front of a console

    CANDIDATE_CODE_PAGES = (437, 850, 65001, 1252)

    # the one candidate CPython does not spell `cp<page>`: there is no
    # cp65001 codec, so an interpreter on that page reports `utf-8`
    UTF_8_CODE_PAGE = 65001

    # what the child prints where it will not disturb the console it is
    # writing over
    CHILD = ("import sys\n"
             "with open(sys.argv[1], 'w', encoding='ascii') as handle:\n"
             "    handle.write(sys.stdout.encoding or '')\n")

    def setUp(self):
        if sys.platform != 'win32':
            self.skipTest('the legacy stdio writer is Windows only')

        import ctypes

        self.kernel32 = ctypes.windll.kernel32

        # GetConsoleOutputCP answers 0 where no console is attached,
        # and it is the figure this moves, so it is the one thing
        # worth asking. GetConsoleWindow would answer the same
        # question and hand back a handle, which ctypes reads back
        # through a C int
        self.was = self.kernel32.GetConsoleOutputCP()
        if not self.was:
            self.skipTest('no console is attached, so there is no console '
                          'output code page for this to move')

        self.acp = self.kernel32.GetACP()

        self.addCleanup(self.kernel32.SetConsoleOutputCP, self.was)

        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def console_code_page_away_from_the_ansi_one(self):
        # move the console's output code page to one GetACP() does not
        # name, so the two answers the paragraph is about are different
        # strings
        #
        # Returns:
        #     int: The code page the console is now on

        for page in self.CANDIDATE_CODE_PAGES:
            if page == self.acp:
                continue
            if self.kernel32.SetConsoleOutputCP(page):
                return page

        self.skipTest('no console output code page this console takes is '
                      'one GetACP() does not already name')

    def encoding_of_a_child_over_the_console(self, legacy):
        # Args:
        #     legacy: Whether to set PYTHONLEGACYWINDOWSSTDIO for it
        #
        # Returns:
        #     str: What the child read out of sys.stdout.encoding,
        #     lower cased

        answer = os.path.join(self.directory.name,
                              'legacy.txt' if legacy else 'plain.txt')

        environment = dict(os.environ)
        # it would decide the encoding before either half of this does
        environment.pop('PYTHONIOENCODING', None)
        if legacy:
            environment['PYTHONLEGACYWINDOWSSTDIO'] = '1'
        else:
            environment.pop('PYTHONLEGACYWINDOWSSTDIO', None)

        # the console's own screen buffer, which is a console handle
        # whatever this process's standard output happens to be
        with open('CONOUT$', 'w') as console:
            finished = subprocess.run(
                [sys.executable, '-c', self.CHILD, answer],
                cwd=PROJECT_ROOT, env=environment, stdout=console,
                stderr=subprocess.PIPE, universal_newlines=True)

        self.assertEqual(finished.returncode, 0, finished.stderr)

        with open(answer, encoding='ascii') as handle:
            return handle.read().strip().lower()

    def encoding_name(self, page):
        # the name CPython reports for a code page
        #
        # Args:
        #     page: The code page, as the console API numbers it
        #
        # Returns:
        #     str: What `sys.stdout.encoding` reads on that page

        if page == self.UTF_8_CODE_PAGE:
            return 'utf-8'
        return 'cp%d' % page

    def test_the_legacy_writer_names_a_legacy_code_page(self):
        # the pair the paragraph is about, and nothing beyond it: the
        # writer names the process's ANSI code page or the console's
        # output one, and never the utf-8 the control reads, so the
        # fallback has a legacy code page to be asked about either way.
        # Which of the two is the interpreter's answer - see the class
        # comment for the two matrices this was read off
        if self.acp == self.UTF_8_CODE_PAGE:
            self.skipTest('this ANSI code page is spelled utf-8, which is '
                          'what the control reads, so a reading that '
                          'refused everything would pass here')

        page = self.console_code_page_away_from_the_ansi_one()

        said = self.encoding_of_a_child_over_the_console(legacy=True)

        self.assertIn(said, (self.encoding_name(self.acp),
                             self.encoding_name(page)))
        self.assertNotEqual(said, 'utf-8')

    def test_the_same_console_without_the_variable_names_utf_8(self):
        # the control. Without it a reading that answered 'cp1252' to
        # everything - a child that never started, a handle that was
        # never a console - would pass the test above on a machine
        # whose ANSI code page is 1252, which is most of them
        self.console_code_page_away_from_the_ansi_one()

        said = self.encoding_of_a_child_over_the_console(legacy=False)

        self.assertEqual(said, 'utf-8')


class TestDrawingStylesDocumented(unittest.TestCase):
    # every page of the site is opened here, for four readings, and the
    # readings are what the class is:
    #
    # - the option tabled and named, with the names the registry's
    #   wherever they appear: docs/options.md and docs/CHEATSHEET.md
    #   table --style and every style in it, and README.md sends a
    #   reader to the option
    # - the Drawing Styles paragraph of docs/options.md read for what
    #   a terminal hides: the fallback that fires without a word, the
    #   characters a save is written with, the code page the legacy
    #   stdio writer reads, and the door the block style re-picks
    # - the quest door read for both of its glyphs wherever a page
    #   draws one in prose: docs/modes.md, docs/playing.md and the How
    #   to Play section of README.md
    # - that list held against every page naming the door at all, so a
    #   page the list leaves out is an omission the suite reports
    #   rather than one a reader happens to find
    #
    # How the fourth reading reads a page - the fences it skips and the
    # sections it builds out of what is left - is pinned on pages a
    # test writes, because nothing under docs/ fences a `## ` line or a
    # backticked `#`. That is the one test here that opens no page of
    # the site
    #
    # The comment here counted two tabled pages and a third that names
    # the option, and had done since 1.0.0a24 put the first reading of
    # BLOCK_STYLE.door into a class about names: five files were read
    # where three were accounted for, and the two readings an editor
    # would never have found from it were the newest ones. The fourth
    # is why no count opens this comment any more - the sweep reads
    # whatever docs/ holds, so there is no figure to keep in step

    def section(self):
        # the Drawing Styles section of the options page, its wrap
        # closed up so the prose is read as the sentences it is
        #
        # Returns:
        #     str: The section, as one line

        found = re.search(r'\n## Drawing Styles\n(.*?)(?=\n## |\Z)',
                          read_project_file(OPTIONS_PATH), re.DOTALL)
        self.assertIsNotNone(found,
                             'docs/options.md has no Drawing Styles section')
        return ' '.join(found.group(1).split())

    def test_the_options_page_tables_the_option_and_every_style(self):
        page = read_project_file(OPTIONS_PATH)

        self.assertIn('| `--style`', page)
        for name in py_maze.STYLES:
            with self.subTest(style=name):
                self.assertIn('`%s`' % name, page)

    def test_the_cheat_sheet_tables_the_option_and_every_style(self):
        sheet = read_project_file(CHEATSHEET_PATH)

        self.assertIn('| `--style`', sheet)
        for name in py_maze.STYLES:
            with self.subTest(style=name):
                self.assertIn('`%s`' % name, sheet)

    def test_the_section_names_every_style_there_is(self):
        said = self.section()

        for name in py_maze.STYLES:
            with self.subTest(style=name):
                self.assertIn('`%s`' % name, said)

    def test_the_section_says_the_two_things_a_terminal_hides(self):
        # both are silent where a player would see them: a style the
        # console cannot draw is replaced without a word, and a maze
        # saved under one is written with the format's own characters.
        # The page is the only place either is said
        said = self.section()

        self.assertIn('falls back', said)
        self.assertIn('save', said)

    def test_the_section_says_which_marker_a_style_re_picks(self):
        # a style carries a mode's markers as well, and the block
        # style draws a door of its own: the page is where a reader
        # meets that, and the glyph is the whole of the telling, so the
        # character itself is what is read for rather than prose about
        # it
        said = self.section()

        self.assertIn('`%s`' % py_maze.BLOCK_STYLE.door, said)
        self.assertIn('door', said)

    def test_the_section_says_which_code_page_the_legacy_writer_reads(self):
        # the clause this paragraph has now been corrected over twice,
        # both times for saying the console's code page decides
        # something it does not. Neither destination the fallback fires
        # on reads it: a redirected stream takes its locale's code
        # page, and the legacy stdio writer takes the process's ANSI
        # code page. Measured at `chcp 437` with
        # PYTHONLEGACYWINDOWSSTDIO=1, where `sys.stdout.encoding` is
        # cp1252 and both walls fall back though cp437 carries them, on
        # a handle reporting isatty true. So naming the writer and not
        # naming the code page it reads is the shape of the mistake,
        # and it is the pair that is pinned.
        #
        # This reads the wording and nothing else. What the pair says
        # is true of the writer is pinned by
        # TestTheLegacyWriterReadsALegacyCodePage, which runs a child
        # over a console put somewhere GetACP() is not and reads the
        # encoding back - so a fourth misreading of this sentence fails
        # there as well as reading wrongly here.
        #
        # The third correction added the other half: `windows-latest`
        # measured cp437 on Python 3.13 where the paragraph promised
        # cp1252, so the paragraph names both code pages now and says
        # which interpreter answers which. A sentence that names the
        # ANSI page alone is the old claim back again
        said = self.section()

        self.assertIn('PYTHONLEGACYWINDOWSSTDIO', said)
        self.assertIn('ANSI code page', said)
        self.assertIn("console's output code page", said)
        self.assertIn('gh-86427', said)

    def test_the_readme_sends_a_reader_to_the_option(self):
        self.assertIn('`--style`', read_project_file(README_PATH))

    def quest_section(self, path, name, heading='## Quest Mode'):
        # the section of a page that draws a quest in prose, its wrap
        # closed up so the prose is read as the sentences it is. The
        # heading is an argument because the README draws its quest
        # under a heading of its own rather than in a Quest Mode
        # section
        #
        # Args:
        #     path: The page's absolute path
        #     name: The page's name, for a failure to read by
        #     heading: The heading the quest prose sits under
        #
        # Returns:
        #     str: The section, as one line

        found = re.search(r'\n%s\n(.*?)(?=\n## |\Z)' % re.escape(heading),
                          read_project_file(path), re.DOTALL)
        self.assertIsNotNone(found,
                             '%s has no %s section' % (name, heading))
        return ' '.join(found.group(1).split())

    def quest_door_is_named_both_ways(self, path, name,
                                      pointer='options.html#drawing-styles',
                                      heading='## Quest Mode'):
        # one page's quest prose, read for the pair of door glyphs and
        # for the pointer at what says why there are two of them. The
        # pointer is an argument because a docs page links the options
        # page's anchor and the README links the page
        #
        # Args:
        #     path: The page's absolute path
        #     name: The page's name, for a failure to read by
        #     pointer: The link carrying the reason for the pair
        #     heading: The heading the quest prose sits under

        said = self.quest_section(path, name, heading)

        self.assertIn('`%s`' % py_maze.DOOR_MARKER, said)
        self.assertIn('`%s`' % py_maze.BLOCK_STYLE.door, said)
        self.assertIn(pointer, said)

    # the three pages below name the door in their own quest prose,
    # and each named the ascii glyph alone until the version that
    # joined it: a player running --style block read that the way on is
    # a '#' and met the dark shade. The two docs pages were corrected
    # in 1.0.0a25, whose own survey counted two such places where there
    # were three, and the README in 1.0.0a26. The options page has
    # carried the pair since 1.0.0a24 and is read for it by
    # test_the_section_says_which_marker_a_style_re_picks above, which
    # is the reading these three borrow
    #
    # The README is read through the same helper under two arguments
    # rather than through a helper of its own: it draws its quest under
    # ## [How to Play] rather than in a Quest Mode section, and it
    # points at docs/modes.md rather than at the options page's anchor,
    # because that is the page its reader is sent to for the reason
    #
    # The pages are named rather than swept for, because '`#`' is also
    # the save format's comment character - saving.md and save-format.md
    # both carry it and neither draws a quest - and the two other pages
    # that do name the door carry the pair in a form of their own: the
    # cheat sheet names the dark shade in words under its marker table,
    # and library.md gives the door a column of that table per style.
    # Naming them cost a page a release for three releases running, and
    # a reader found every one of the three, so the list is held
    # against the pages that name a door by the reading below rather
    # than taken on trust
    def test_the_modes_page_names_the_quest_door_both_ways(self):
        self.quest_door_is_named_both_ways(MODES_PATH, 'docs/modes.md')

    def test_the_playing_page_names_the_quest_door_both_ways(self):
        self.quest_door_is_named_both_ways(PLAYING_PATH, 'docs/playing.md')

    def test_the_readme_names_the_quest_door_both_ways(self):
        self.quest_door_is_named_both_ways(
            README_PATH, 'README.md', pointer='docs/modes.md',
            heading='## [How to Play](docs/playing.md)')

    # the three readings above are a list, and until this reading
    # existed the list was asserted against nothing: 1.0.0a24's sweep
    # left docs/modes.md and docs/playing.md, 1.0.0a25 reached those two
    # and left README.md, and 1.0.0a26 reached the README. Three
    # releases, three pages, and a code review reading the pages found
    # each of them, because an omission from a list of names is the one
    # fault a list of names cannot report
    #
    # The three sets below are every page that names the door, split by
    # what reads it, and the test under them says so: the pages read
    # above, the page read by test_the_section_says_which_marker_a_style
    # _re_picks, and the pages carrying the marker for a reason of their
    # own. A page added later falls into none of the three and fails,
    # and so does a page that stops naming the door while its name
    # stays in a set here
    #
    # That the third set is a list is the compromise and is written
    # down rather than hidden. A derivation narrow enough to tell a
    # marker table from a sentence would have to read the table, which
    # is a longer reader than the four names it would save
    QUEST_DOOR_PAGES = frozenset(['README.md', 'docs/modes.md',
                                  'docs/playing.md'])

    # the options page carries the pair in its Drawing Styles paragraph
    # and has since 1.0.0a24, where the reading the three above borrow
    # already holds it
    QUEST_DOOR_READ_ABOVE = frozenset(['docs/options.md'])

    # the save format's comment character is a backticked '#' as well,
    # on both save pages, and the two marker tables give the door a
    # column or a word rather than a sentence. None of the four draws a
    # quest door in prose, so none of them owes the pair
    QUEST_DOOR_TABLED_OR_A_COMMENT = frozenset(['docs/CHEATSHEET.md',
                                                'docs/library.md',
                                                'docs/save-format.md',
                                                'docs/saving.md'])

    def marker_sections(self, root=PROJECT_ROOT, pages=None):
        # every section of those pages carrying the backticked ascii
        # door marker, with the heading it stands under and whether it
        # names a quest
        #
        # The backtick is what narrows this: '#' is a heading, a wall
        # and a comment character, so the marker is read for backticked.
        # That test alone takes the sweep from every page the site
        # holds down to the pages naming the door at all - the ones
        # read above, the options page, and the exceptions named below,
        # where a save page writes the comment character backticked and
        # a marker table gives the door a column
        #
        # The fences are read, the way changelog_entries() reads them:
        # a fenced '## ' opens no section, so an example written inside
        # one cannot split the prose round it, and fenced content
        # supplies neither the marker nor the word. Nothing under docs/
        # fences a '## ' line or a backticked '#' today, so that
        # reading is only ever visible in the test written for it
        #
        # A section is a level 2 heading and what follows it, which is
        # what the quest readings above open, with whatever stands
        # above the first heading counted as one: docs/saving.md names
        # its door there. The heading's own text is read with the
        # section under it, so a title naming a quest answers for the
        # prose below it
        #
        # Args:
        #     root: The checkout to read. This project's unless a test
        #         writes synthetic pages, which is how the fenced
        #         reading is pinned - nothing under docs/ shows it
        #     pages: The pages to read, each a path from that root.
        #         This site's unless a test names its own
        #
        # Returns:
        #     list: One (page, heading, quest) per section carrying the
        #     marker, in the order the pages are read. The heading is
        #     None for whatever stands above the first one, and the
        #     page's path carries '/' between the folder and the name
        #     on every platform

        if pages is None:
            pages = ['README.md'] + ['docs/%s' % name
                                     for name in published_pages()]
        carried = []
        for page in pages:
            path = os.path.join(root, *page.split('/'))
            lines = read_project_file(path).splitlines()
            inside, _ = fenced_lines(lines)

            sections = [(None, [])]
            for number, line in enumerate(lines, start=1):
                if number in inside:
                    continue
                if line.startswith('## '):
                    sections.append((line[3:], [line[3:]]))
                else:
                    sections[-1][1].append(line)

            for heading, section in sections:
                said = ' '.join(' '.join(section).split()).lower()
                if '`%s`' % py_maze.DOOR_MARKER in said:
                    carried.append((page, heading, 'quest' in said))

        return carried

    def pages_naming_the_door(self, root=PROJECT_ROOT, pages=None):
        # every page of the site, and the README, carrying the ascii
        # door marker in a section that also names a quest
        #
        # The word narrows sections and not pages: it turns away the
        # Comment Lines section of docs/save-format.md and the Save
        # file section of docs/CHEATSHEET.md, each of which writes the
        # comment character backticked and says nothing about a quest,
        # and both pages are in the set anyway through another section
        # of their own that names one. So dropping the word test
        # returns the same pages, and the sections it is already
        # excluding are those two rather than a page somebody might add
        # later - which is what
        # test_the_word_turns_away_the_sections_the_comment_names holds
        # this to, so the claim is measured rather than asserted here.
        # It reads for 'quest' alone, which returns the pages 'quest'
        # or 'box' returned
        #
        # Args:
        #     root: The checkout to read, as marker_sections() takes it
        #     pages: The pages to read, as marker_sections() takes them
        #
        # Returns:
        #     set: Their paths from the repository root, with '/'
        #     between the folder and the name on every platform

        return {page for page, _, quest
                in self.marker_sections(root, pages) if quest}

    # the sections the word test turns away, as the comment over
    # pages_naming_the_door() names them: the marker is a backticked
    # comment character in both, and neither says anything about a
    # quest. Each page is in the set through a second section of its
    # own, which is why dropping the word test would return the same
    # pages and why nothing else reports this
    WORDLESS_MARKER_SECTIONS = (('docs/CHEATSHEET.md', 'Save file'),
                                ('docs/save-format.md', 'Comment Lines'))

    def test_the_word_turns_away_the_sections_the_comment_names(self):
        # what the comment over the method says, measured. Release
        # after release it said the word narrowed nothing because every
        # section carrying the marker named a quest as well, which the
        # pages have not borne out since the save format grew a
        # comment-lines section of its own - and nothing read the
        # claim, so each correction was prose against prose
        #
        # Both halves are held: which sections the word turns away, and
        # that their pages survive it anyway. A page that stopped being
        # in the set would be reported by the equality below as well,
        # and a section that stopped being turned away by nothing at
        # all
        turned = tuple(sorted((page, heading) for page, heading, quest
                              in self.marker_sections() if not quest))

        self.assertEqual(turned, self.WORDLESS_MARKER_SECTIONS,
                         'the word test turns away a section carrying '
                         'the marker and naming no quest, and the '
                         'comment over pages_naming_the_door names the '
                         'ones it turns away')
        for page, _ in self.WORDLESS_MARKER_SECTIONS:
            self.assertIn(page, self.pages_naming_the_door(),
                          '%s is in the set through another section of '
                          'its own, which is what makes the word test '
                          'no narrowing over the pages' % page)

    def test_every_page_naming_the_door_is_read_or_accounted_for(self):
        self.assertEqual(
            self.pages_naming_the_door(),
            set(self.QUEST_DOOR_PAGES | self.QUEST_DOOR_READ_ABOVE
                | self.QUEST_DOOR_TABLED_OR_A_COMMENT),
            'a page naming the quest door is read for both of its '
            'glyphs above, or named in one of the two sets saying why '
            'it is not')

    def written_page(self, root, page, *lines):
        # write one page of a synthetic site, for a reading this
        # repository's own pages cannot show
        #
        # Args:
        #     root: The folder standing in for a checkout
        #     page: The page's path from that root, with '/' between
        #         the folder and the name
        #     lines: The page's lines, without their endings
        #
        # Returns:
        #     str: The path it was given, so a caller can name the page
        #     in the pages it sweeps

        path = os.path.join(root, *page.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write('\n'.join(lines) + '\n')

        return page

    def test_a_fenced_example_neither_splits_a_section_nor_fills_one(self):
        # the two halves of the fenced reading, neither of which any
        # page under docs/ shows
        #
        # Read as prose the first page splits at the heading inside its
        # fence, which leaves the marker in one piece and the word in
        # the other: the page is then absent from the set, the equality
        # above still holds, and the omission that test exists to
        # report passes. The second page is the other side of it - its
        # only marker and only quest stand inside a fence, so prose
        # that shows a reader how a quest page is written would be read
        # as a page that draws one
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = directory.name
        drawn = self.written_page(
            root, 'docs/drawn.md',
            '## How to Play',
            '',
            'The way on is a `#`, which the block style re-picks.',
            '',
            '```markdown',
            '## A heading shown as an example',
            '```',
            '',
            'Collect every box of the quest to open it.')
        shown = self.written_page(
            root, 'docs/shown.md',
            '## Writing a Page',
            '',
            'A page that draws the door is written like this:',
            '',
            '```markdown',
            'The way on is a `#` of the quest.',
            '```')

        self.assertEqual(
            self.pages_naming_the_door(root=root, pages=[drawn, shown]),
            {drawn},
            'a fenced heading splits no section, and a marker and a '
            'word inside a fence name no door')


if __name__ == '__main__':
    unittest.main()
