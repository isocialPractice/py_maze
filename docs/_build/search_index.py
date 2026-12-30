"""Write the search index the documentation site's search reads.

The site carries no dependency and calls no third-party service, so its
search is built out of a file the site publishes itself: one entry for
each page, carrying the page's title, its summary and its own level 2
and 3 headings. Those are what a reader searches by; the prose under
them is left out, which is what keeps the index a few kilobytes rather
than the whole site written out a second time.

The Pages workflow runs this before Jekyll builds the pages, so the
index is generated at build time rather than committed and left to drift
behind the pages it indexes. Nothing imports it from the package, and it
needs nothing outside the standard library.

Run it by hand to read what the site would publish:

    python3 docs/_build/search_index.py --out /tmp/search-index.json
"""

import argparse
import json
import os
import re
import sys

__all__ = [
    'build_index',
    'heading_anchor',
    'page_entry',
    'page_headings',
    'page_names',
    'read_front_matter',
]

# the folder this script sits in is docs/_build, so the pages are one
# level up from it
DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# where the index goes when no other path is named: the site's own root,
# which is what the script in docs/assets/js fetches it from
DEFAULT_OUTPUT = os.path.join(DOCS_DIR, 'search-index.json')

# the heading levels a reader is sent to. A level 1 heading is the
# page's own title, which the entry already carries, and a level 4 is
# a detail under a section rather than a place to land
INDEXED_LEVELS = (2, 3)


def heading_anchor(heading):
    """The anchor a heading answers to on the built site.

    kramdown's GFM parser writes it out of the heading's raw text: lower
    case, every character it does not keep dropped, and each remaining
    space or tab replaced by a hyphen. The characters it keeps are a
    word character, a hyphen, a space and a tab, where a word character
    is any Unicode letter or digit, an underscore or a combining mark,
    that being what Ruby's Word property covers.

    Python's own word class is the same set less the combining marks, so
    the two part company on a heading carrying a bare mark and on
    nothing else a page is likely to be written with. Every letter
    outside ASCII is kept by both, which is what the pattern below is
    written for: an earlier reading here kept ASCII alone, so
    `Cafe au lait` written with its accent anchored as `caf-au-lait`
    here against `cafe-au-lait` with the accent on the built page.
    Because the suite reads every link on the site through this
    function, both sides of that check agreed with each other and
    disagreed with the build, which is why check_anchors.py beside this
    script holds the reading to the ids kramdown actually published.

    This is the one place that reading is written down. The suite reads
    every link on the site against it, and the search results are built
    from what it returns, so the two cannot drift into disagreeing about
    where a heading is.

    Args:
        heading: The heading's text as the page writes it, without the
            # marks in front of it

    Returns:
        str: The anchor, without the # in front of it
    """

    # the space and the tab are kept here only to be turned into hyphens
    # below. Every other whitespace character is dropped rather than
    # folded, which is what kramdown does with the non-breaking space a
    # heading can be written with
    kept = re.sub(r'[^\w \t-]', '', heading.lower())

    return re.sub(r'[ \t]', '-', kept)


def read_front_matter(markdown):
    """Read the front matter block a page opens with.

    Two shapes are read, which are the two the pages are written in: a
    value on the key's own line, and a folded block opened with `>-` and
    carried on the indented lines under it.

    Args:
        markdown: The whole of the page, as one string

    Returns:
        dict: The keys it sets, against their values as one line each.
        Empty for a page that opens with no front matter
    """

    if not markdown.startswith('---\n'):
        return {}

    block = markdown.split('---\n', 2)[1]

    values = {}
    key = None
    for line in block.splitlines():
        opened = re.match(r'^(\w[\w-]*):\s*(.*)$', line)
        if opened:
            key = opened.group(1)
            values[key] = opened.group(2).strip()
            if values[key] in ('>-', '>', '|-', '|'):
                values[key] = ''
        elif key is not None and line.startswith(' '):
            values[key] = (values[key] + ' ' + line.strip()).strip()

    return values


def page_headings(markdown, levels=INDEXED_LEVELS):
    """The headings of a page that a reader can be sent to.

    Everything inside a fenced block is skipped: the pages show save
    files whose first line is a comment, and a comment opens with the
    same character a heading does.

    Args:
        markdown: The whole of the page, as one string
        levels: The heading levels to read, as a container of ints.
            INDEXED_LEVELS, the ones the index sends a reader to, unless
            another is named: check_anchors.py reads every level, the
            build giving an id to all of them

    Returns:
        list: One (text, anchor) pair for each heading at one of those
        levels, in the order the page writes them
    """

    found = []
    fence = None
    for line in markdown.splitlines():
        fencing = re.match(r'^(`{3,}|~{3,})', line)
        if fencing:
            if fence is None:
                fence = fencing.group(1)[0]
            elif fencing.group(1)[0] == fence:
                fence = None
            continue
        if fence is not None:
            continue

        heading = re.match(r'^(#{1,6})\s+(.+?)\s*$', line)
        if heading and len(heading.group(1)) in levels:
            text = heading.group(2)
            found.append((re.sub(r'`', '', text), heading_anchor(text)))

    return found


def page_names(folder):
    """Every page of the site, as a file name.

    Args:
        folder: The docs folder to read

    Returns:
        list: The Markdown file names, sorted, without the folder
    """

    return sorted(name for name in os.listdir(folder)
                  if name.endswith('.md'))


def page_entry(folder, name):
    """One page's entry in the index.

    Args:
        folder: The docs folder the page is in
        name: The page's file name, without the folder

    Returns:
        dict: The title the page carries, the page the build writes for
        it, its summary, and its own sections
    """

    with open(os.path.join(folder, name), encoding='utf-8') as handle:
        markdown = handle.read()

    front = read_front_matter(markdown)

    return {
        'title': front.get('title', name),
        'url': '%s.html' % name[:-len('.md')],
        'summary': front.get('summary', ''),
        'sections': [{'text': text, 'anchor': anchor}
                     for text, anchor in page_headings(markdown)],
    }


def build_index(folder):
    """The whole index, one entry to a page.

    Args:
        folder: The docs folder to read

    Returns:
        list: The entries, in the pages' sorted file order
    """

    return [page_entry(folder, name) for name in page_names(folder)]


def main(argv=None):
    """Write the index.

    Args:
        argv: The arguments, or None to read them from the command line

    Returns:
        int: 0, the workflow step having nothing to report
    """

    parser = argparse.ArgumentParser(
        prog='search_index',
        description='Write the documentation site search index.')
    parser.add_argument('--docs', default=DOCS_DIR,
                        help='The folder the pages are in '
                             '(default: the one this script sits under)')
    parser.add_argument('--out', default=DEFAULT_OUTPUT,
                        help='Where to write the index '
                             '(default: search-index.json beside the pages)')
    options = parser.parse_args(argv)

    index = build_index(options.docs)
    with open(options.out, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(index, handle, separators=(',', ':'))
        handle.write('\n')

    sections = sum(len(entry['sections']) for entry in index)
    print('search index: %d pages, %d sections, %d bytes'
          % (len(index), sections, os.path.getsize(options.out)))

    return 0


if __name__ == '__main__':
    sys.exit(main())
