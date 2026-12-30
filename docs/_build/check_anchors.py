"""Hold the anchors the site is linked by to the ones it publishes.

Every link between the pages, and every result the search offers, is
aimed at an anchor `search_index.heading_anchor` computes out of the
heading's own text. The suite reads those links through that same
function, so both sides of that check agree with each other whatever
the function says. The one reader that can disagree with it is the
build, which writes the ids a browser actually resolves.

This is that reader. The Pages workflow runs it once Jekyll has built
the site and before the artifact goes up, so a heading the function and
kramdown read differently stops the deploy rather than publishing a
page whose own contents panel lands at the top of it. It needs nothing
outside the standard library and nothing of the package.

Run it by hand against a site built into _site:

    python3 docs/_build/check_anchors.py --site _site
"""

import argparse
import os
import re
import sys

from search_index import DOCS_DIR, page_headings, page_names

__all__ = [
    'page_complaints',
    'published_anchors',
    'site_complaints',
    'wanted_anchors',
]

# every level, rather than the two the index sends a reader to: the
# build gives an id to each heading it writes, and a link or a contents
# entry can be aimed at any of them
EVERY_LEVEL = (1, 2, 3, 4, 5, 6)


def published_anchors(html):
    """The ids the built page gives its own headings.

    Args:
        html: The built page, as one string

    Returns:
        set: The id of every heading on it. A heading carrying no id is
        not one anything can be aimed at, so it is left out
    """

    return set(re.findall(r'<h[1-6][^>]*\sid="([^"]*)"', html))


def wanted_anchors(markdown):
    """The ids the page's own headings are linked by.

    Args:
        markdown: The page's Markdown, as one string

    Returns:
        set: What heading_anchor makes of each heading the page writes
    """

    return {anchor for _, anchor
            in page_headings(markdown, levels=EVERY_LEVEL)}


def page_complaints(name, markdown, html):
    """What one page's ids and its anchors disagree about.

    Args:
        name: The page's Markdown file name, for the complaint to name
        markdown: The page's Markdown, as one string
        html: The page the build wrote for it, as one string

    Returns:
        list: One line for each anchor on either side that the other
        side does not carry. Empty where the two agree
    """

    published = published_anchors(html)
    wanted = wanted_anchors(markdown)

    return (['%s: the pages link #%s and the build published no such id'
             % (name, anchor) for anchor in sorted(wanted - published)]
            + ['%s: the build published #%s and no heading is read as it'
               % (name, anchor)
               for anchor in sorted(published - wanted)])


def site_complaints(folder, site):
    """What the whole built site and its anchors disagree about.

    Args:
        folder: The docs folder the pages are in
        site: The folder the site was built into

    Returns:
        list: One line per disagreement, and one for a page the build
        wrote nothing for. Empty where every page agrees
    """

    complaints = []
    for name in page_names(folder):
        built = os.path.join(site, '%s.html' % name[:-len('.md')])
        if not os.path.isfile(built):
            complaints.append('%s: the build wrote no %s'
                              % (name, os.path.basename(built)))
            continue

        with open(os.path.join(folder, name), encoding='utf-8') as handle:
            markdown = handle.read()
        with open(built, encoding='utf-8') as handle:
            html = handle.read()

        complaints += page_complaints(name, markdown, html)

    return complaints


def main(argv=None):
    """Read the built site against the anchors the pages are linked by.

    Args:
        argv: The arguments, or None to read them from the command line

    Returns:
        int: 0 where every page agrees, 1 where any of them does not
    """

    parser = argparse.ArgumentParser(
        prog='check_anchors',
        description='Hold the built pages to the anchors they are '
                    'linked by.')
    parser.add_argument('--docs', default=DOCS_DIR,
                        help='The folder the pages are in '
                             '(default: the one this script sits under)')
    parser.add_argument('--site', required=True,
                        help='The folder the site was built into')
    options = parser.parse_args(argv)

    complaints = site_complaints(options.docs, options.site)
    for complaint in complaints:
        print(complaint, file=sys.stderr)

    if complaints:
        print('anchors: %d disagreement(s) between the pages and the '
              'build' % len(complaints), file=sys.stderr)
        return 1

    print('anchors: every id the build published is one the pages link')

    return 0


if __name__ == '__main__':
    sys.exit(main())
