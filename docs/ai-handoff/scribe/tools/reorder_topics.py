"""Reorder the H3 topics inside one day of the AI Development page.

Usage:
    PYTHONIOENCODING=utf-8 python reorder_topics.py <saved fetch file> <out.md> "<day>" "<topic 1>" "<topic 2>" ...

  <day>      the start of the day's H2 title, e.g. "10/25/2026"
  <topic n>  the start of each H3 title in the new order; every topic of the day
             must be named once (backslash escapes in titles are ignored)

The H4 toggles inside each topic keep their order. The day's "At a glance" list
is NOT changed: edit it by hand in out.md so it follows the new order.

Then read out.md through and send all of it with notion-update-page,
command "replace_content". Reused pictures keep their original captions.

Used on 10/26 to put "Triple point" and "Trapping" first on 10/25.
"""
import json
import re
import sys

BACKSLASH = chr(92)


def block_end(s, start):
    """start points at '<toggle'; return the index just after its matching '</toggle>'."""
    depth = 0
    for m in re.finditer(r'<toggle heading="h\d">|</toggle>', s[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            return start + m.end()
    raise ValueError('unbalanced toggles')


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    src, out, day_title, order = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]

    d = json.load(open(src, encoding='utf-8'))
    t = d['text']
    c = t[t.index('<content>') + 9:t.rindex('</content>')].strip('\n')

    h2 = c.index('<toggle heading="h2">\n' + day_title)
    h2_end = block_end(c, h2)
    day = c[h2:h2_end]

    blocks, pos, first_h3 = [], 0, None
    while True:
        i = day.find('<toggle heading="h3">', pos)
        if i < 0:
            break
        j = block_end(day, i)
        if first_h3 is None:
            first_h3 = i
        blocks.append((day[i:j].split('\n')[1].replace(BACKSLASH, ''), day[i:j]))
        pos = j
    print('topics found:', [b[0] for b in blocks])

    by = {}
    for title, b in blocks:
        keys = [o for o in order if title.startswith(o)]
        if len(keys) != 1:
            sys.exit(f'topic {title!r} matches {len(keys)} of the names given')
        by[keys[0]] = b
    if len(by) != len(order) or len(blocks) != len(order):
        sys.exit('every topic of the day must be named exactly once')

    new_day = day[:first_h3] + '\n\n'.join(by[o] for o in order) + day[pos:]
    new = c[:h2] + new_day + c[h2_end:]

    def count(s):
        return len(re.findall(r'<(?:image|video) source=', s))

    print('media before/after:', count(c), count(new))
    print('toggles before/after:', c.count('<toggle '), new.count('<toggle '))
    print('chars before/after:', len(c), len(new))
    print('Now update the day\'s "At a glance" list in', out, 'to the new order.')
    open(out, 'w', encoding='utf-8').write(new)


if __name__ == '__main__':
    main()
