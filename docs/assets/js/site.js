/* The only script the site runs: the menu groups, the drawer the menu
 * becomes on a narrow screen, the theme toggle, the anchor beside each
 * heading, the contents of a long page, the copy control on each code
 * block, and the search. Nothing here is needed to read a page - every
 * one of them works with the script left out, and the three that add
 * controls add them rather than revealing ones the page already shipped
 * doing nothing. */

(function () {
  'use strict';

  var root = document.documentElement;
  var STORAGE_KEY = 'py_maze-theme';

  // the width the contents of a long page stands beside the text at,
  // rather than folded above it. The stylesheet carries the same width
  // and the two are meant to agree: this is what folds the panel, and
  // that is what moves it
  var WIDE_SCREEN = '(min-width: 1200px)';

  // the most results a search shows at once. A reader who wanted the
  // twelfth match wanted a different query
  var MOST_RESULTS = 8;

  /* ---- Theme -------------------------------------------------------- */

  function preferredTheme() {
    // what the reader is being shown right now, whether that came from
    // their own choice or from the operating system
    var chosen = root.getAttribute('data-theme');
    if (chosen === 'light' || chosen === 'dark') {
      return chosen;
    }

    return window.matchMedia &&
      window.matchMedia('(prefers-color-scheme: dark)').matches
      ? 'dark'
      : 'light';
  }

  function paintThemeButton(button) {
    var dark = preferredTheme() === 'dark';
    var label = button.querySelector('.theme-button-text');

    // the button says what pressing it will do, rather than what is on
    if (label) {
      label.textContent = dark ? 'Light' : 'Dark';
    }
    button.setAttribute('aria-pressed', dark ? 'true' : 'false');
    button.setAttribute('aria-label',
      dark ? 'Switch to the light theme' : 'Switch to the dark theme');
  }

  var themeButton = document.querySelector('.theme-button');
  if (themeButton) {
    paintThemeButton(themeButton);

    themeButton.addEventListener('click', function () {
      var next = preferredTheme() === 'dark' ? 'light' : 'dark';

      root.setAttribute('data-theme', next);
      try {
        localStorage.setItem(STORAGE_KEY, next);
      } catch (error) {
        // storage can be refused; the choice then lasts this page only
      }
      paintThemeButton(themeButton);
    });
  }

  /* ---- Menu groups -------------------------------------------------- */

  var groups = document.querySelectorAll('.menu-group');
  Array.prototype.forEach.call(groups, function (group) {
    var button = group.querySelector('.menu-group-button');
    if (!button) {
      return;
    }

    button.addEventListener('click', function () {
      var open = group.classList.toggle('is-open');
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });

  /* ---- The drawer --------------------------------------------------- */

  var menu = document.getElementById('menu');
  var menuButton = document.querySelector('.menu-button');
  var veil = document.querySelector('.menu-veil');

  function showMenu(open) {
    if (!menu || !menuButton) {
      return;
    }

    menu.classList.toggle('is-open', open);
    menuButton.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (veil) {
      veil.hidden = !open;
    }
  }

  if (menuButton) {
    menuButton.addEventListener('click', function () {
      showMenu(!menu.classList.contains('is-open'));
    });
  }

  if (veil) {
    veil.addEventListener('click', function () {
      showMenu(false);
    });
  }

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && menu && menu.classList.contains('is-open')) {
      showMenu(false);
      menuButton.focus();
    }
  });

  // following a link inside the drawer leaves it open behind the new page
  // on browsers that restore the scroll position, so close it on the way.
  // A search result is a link in there too, and the one whose target can
  // be the page already being read: nothing reloads then, so the drawer
  // and its veil would stay over the section the reader was just sent to
  if (menu) {
    menu.addEventListener('click', function (event) {
      if (event.target.closest('.menu-link, .search-result')) {
        showMenu(false);
      }
    });
  }

  var page = document.querySelector('.page');
  var content = document.querySelector('.content');

  /* ---- An anchor beside each heading -------------------------------- */

  // the build already gives every heading an id, so the paragraph is
  // reachable with the script left out by whoever knows to type the
  // fragment. What this adds is the way to find out what the fragment
  // is without reading the markup
  var headings = page
    ? page.querySelectorAll('h2[id], h3[id], h4[id]')
    : [];

  Array.prototype.forEach.call(headings, function (heading) {
    var link = document.createElement('a');

    link.className = 'heading-link';
    link.href = '#' + heading.id;
    link.textContent = '#';
    // the # is punctuation read out one way by one screen reader and
    // another way by the next, so the link says what it is instead
    link.setAttribute('aria-label', 'Link to this section');
    link.title = 'Link to this section';
    heading.appendChild(link);
  });

  /* ---- The contents of a long page ---------------------------------- */

  // only the pages the layout marked, which is the ones long enough for
  // the menu's single entry to stop being enough to find a section by.
  // Which those are is settled in the front matter and read against the
  // page's length by the suite, so it is not this script's judgment
  function buildContents() {
    if (!content || !page || !content.classList.contains('wants-toc')) {
      return null;
    }

    var sections = page.querySelectorAll('h2[id]');
    if (sections.length < 2) {
      return null;
    }

    var panel = document.createElement('details');
    panel.className = 'page-toc';

    var summary = document.createElement('summary');
    summary.className = 'page-toc-summary';
    summary.textContent = 'On this page';
    panel.appendChild(summary);

    var list = document.createElement('ol');
    list.className = 'page-toc-list';
    Array.prototype.forEach.call(sections, function (section) {
      var item = document.createElement('li');
      var link = document.createElement('a');

      link.href = '#' + section.id;
      // the heading carries the anchor this script appended to it, and
      // a # on the end of every entry is not what a contents list says
      link.textContent = section.textContent.replace(/#$/, '').trim();
      item.appendChild(link);
      list.appendChild(item);
    });

    var holder = document.createElement('nav');
    holder.setAttribute('aria-label', 'On this page');
    holder.appendChild(list);
    panel.appendChild(holder);

    content.insertBefore(panel, content.firstChild);
    content.classList.add('has-toc');

    return panel;
  }

  var contents = buildContents();
  if (contents && window.matchMedia) {
    var wide = window.matchMedia(WIDE_SCREEN);

    // beside the text it is a panel rather than a control, so it is
    // open and its summary is hidden; above the text it is folded, and
    // the reader opens it
    var foldContents = function (matches) {
      contents.open = matches;
    };

    foldContents(wide.matches);
    if (wide.addEventListener) {
      wide.addEventListener('change', function (event) {
        foldContents(event.matches);
      });
    } else if (wide.addListener) {
      // Safari before 14 knows only the older name
      wide.addListener(function (event) {
        foldContents(event.matches);
      });
    }
  } else if (contents) {
    contents.open = true;
  }

  /* ---- A copy control on each code block ---------------------------- */

  // the block is readable with the script left out, which is why the
  // control is built here rather than shipped in the page: with no
  // script there is no button to press and nothing to explain
  function copyText(text, button, said) {
    function done(worked) {
      button.textContent = worked ? 'Copied' : 'Press Ctrl+C';
      window.setTimeout(function () {
        button.textContent = said;
      }, 1600);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        done(true);
      }, function () {
        done(false);
      });
      return;
    }

    // a page served over plain http has no clipboard to write to, so
    // the selection is made and the reader finishes it
    var selection = window.getSelection ? window.getSelection() : null;
    if (!selection) {
      done(false);
      return;
    }

    var range = document.createRange();
    range.selectNodeContents(button.parentNode.querySelector('pre'));
    selection.removeAllRanges();
    selection.addRange(range);
    done(false);
  }

  var blocks = page ? page.querySelectorAll('pre') : [];
  Array.prototype.forEach.call(blocks, function (block) {
    // a fence naming a language is wrapped twice over by the
    // highlighter, and the control belongs outside both wrappers so it
    // does not scroll sideways with a wide line
    var outer = block.closest('.highlighter-rouge') || block;
    var holder = document.createElement('div');
    var button = document.createElement('button');

    holder.className = 'code-block';
    outer.parentNode.insertBefore(holder, outer);
    holder.appendChild(outer);

    button.className = 'copy-button';
    button.type = 'button';
    button.textContent = 'Copy';
    button.addEventListener('click', function () {
      copyText(block.textContent, button, 'Copy');
    });
    holder.appendChild(button);
  });

  /* ---- Search ------------------------------------------------------- */

  // the index is a file this site publishes, written by
  // docs/_build/search_index.py when the pages are built, so the search
  // asks nothing of anybody else's server. It is fetched once, when the
  // page loads: the field is not shown until the index is in hand, so
  // there is no first keystroke to wait for
  var search = document.querySelector('.search');
  var field = search && search.querySelector('.search-input');
  var results = search && search.querySelector('.search-results');
  if (search && field && results && window.fetch) {
    var status = search.querySelector('.search-status');
    var index = null;

    // the index sits at the site's root, and the base a project site is
    // served from is in the path the layout wrote rather than anywhere
    // this script can see. Resolving it against the page once gives an
    // absolute address to fetch and an absolute base to build each
    // result's link from
    var indexUrl = new URL(search.getAttribute('data-index'),
      window.location.href);

    var say = function (text) {
      if (status) {
        status.textContent = text;
      }
    };

    var matches = function (entry, terms) {
      // a page matches when every term is somewhere in it, so a second
      // word narrows the answer rather than widening it
      var haystacks = [entry.title, entry.summary];
      entry.sections.forEach(function (section) {
        haystacks.push(section.text);
      });

      var hay = haystacks.join(' ').toLowerCase();

      return terms.every(function (term) {
        return hay.indexOf(term) !== -1;
      });
    };

    var sectionFor = function (entry, terms) {
      // where on the page to land: the first section whose own heading
      // carries a term, and the top of the page where none does
      var found = null;
      entry.sections.forEach(function (section) {
        if (found) {
          return;
        }
        var text = section.text.toLowerCase();
        if (terms.some(function (term) {
          return text.indexOf(term) !== -1;
        })) {
          found = section;
        }
      });

      return found;
    };

    var show = function () {
      var query = field.value.trim().toLowerCase();

      results.innerHTML = '';
      if (!query) {
        say('');
        return;
      }

      var terms = query.split(/\s+/);
      var found = index.filter(function (entry) {
        return matches(entry, terms);
      });

      if (!found.length) {
        say('No page matches ' + field.value.trim());
        return;
      }

      say(found.length === 1 ? 'One page matches'
        : found.length + ' pages match');

      found.slice(0, MOST_RESULTS).forEach(function (entry) {
        var section = sectionFor(entry, terms);
        var item = document.createElement('li');
        var link = document.createElement('a');

        link.className = 'search-result';
        link.href = new URL(
          entry.url + (section ? '#' + section.anchor : ''),
          indexUrl
        ).href;
        link.textContent = entry.title;

        if (section) {
          var where = document.createElement('span');
          where.className = 'search-result-section';
          where.textContent = section.text;
          link.appendChild(where);
        }

        item.appendChild(link);
        results.appendChild(item);
      });
    };

    // the field is revealed last, once there is something behind it to
    // answer with. Everything before this point is the form being wired
    // up, which a reader cannot see: the index has to be in hand before
    // the field is offered, or a query gets a field that says nothing
    // back. An index that cannot be read leaves the form hidden, which
    // is that same answer given before the reader asks rather than
    // after - and is why there is no message about it, the only place
    // to write one being inside the form nobody can see
    window.fetch(indexUrl.href)
      .then(function (answer) {
        if (!answer.ok) {
          throw new Error(answer.status);
        }
        return answer.json();
      })
      .then(function (read) {
        index = read;
        search.hidden = false;
      })
      .catch(function () {
        // the form stays hidden
      });

    field.addEventListener('input', show);

    search.addEventListener('submit', function (event) {
      // there is nowhere to submit to: the answer is already below the
      // field, and a reload would only clear it
      event.preventDefault();
    });

    field.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && field.value) {
        field.value = '';
        show();
        event.stopPropagation();
      }
    });
  }
})();
