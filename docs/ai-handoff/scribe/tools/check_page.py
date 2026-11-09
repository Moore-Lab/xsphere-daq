"""Check the AI Development page after an edit.

Usage:
    PYTHONIOENCODING=utf-8 python check_page.py <saved fetch file> [--media]

The saved fetch file is what the harness writes when notion-fetch output is too
large to show: JSON with a "text" field holding the page, body between
<content> and </content>.

Prints:
  - the media count, and any picture or video without a caption;
  - leftover placeholders (MEDIA-...), unplaced uploads (file-upload://), fake links;
  - the H2/H3 outline;
  - the H4 toggles that don't open with a picture (text-only ones are fine for
    tables, rules and lists);
  - with --media, every picture/video with the start of its caption.
"""
import json
import re
import sys

BACKSLASH = chr(92)


def page_body(path):
    d = json.load(open(path, encoding='utf-8'))
    t = d['text']
    return t[t.index('<content>') + 9:t.rindex('</content>')]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 1:
        sys.exit(__doc__)
    c = page_body(args[0])

    media = re.findall(r'<(image|video) source="([^"]+)"(?: />|>(.*?)</(?:image|video)>)', c, re.S)

    def name(src):
        m = re.search(r'name=([^&"]+)', src)
        return m.group(1) if m else src

    print('media', len(media), '| no caption:', [name(m[1]) for m in media if not (m[2] or '').strip()])
    print('placeholders', c.count('MEDIA-'), '| pending uploads', c.count('file-upload://'),
          '| fake links', len(re.findall(r'\]\(http://', c)))

    missing = []
    path = []
    for m in re.finditer(r'<toggle heading="(h\d)">\n([^\n]*)\n|</toggle>', c):
        if m.group(0).startswith('</'):
            path.pop()
            continue
        lvl, title = m.group(1), m.group(2).replace(BACKSLASH, '')
        path.append(title)
        first = c[m.end():].lstrip('\n').split('\n', 1)[0]
        if lvl == 'h4' and not (first.startswith('<image') or first.startswith('<video')):
            missing.append(' > '.join(path[1:]))
        if lvl in ('h2', 'h3'):
            print('  ' * (len(path) - 1) + lvl + ': ' + title)
    print('--- h4 toggles not opening with a picture:')
    for x in missing:
        print('  ', x)

    if '--media' in sys.argv:
        print('--- media:')
        for kind, src, cap in media:
            cap = ' '.join((cap or '').split())
            print(f'  {kind} {name(src)} | {cap[:90] if cap else "NO CAPTION"}')


if __name__ == '__main__':
    main()
