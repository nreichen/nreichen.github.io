"""Bring the Film page in line with Nathan's Drive folder "Film Photos".

Nathan manages the gallery by renaming files in Drive:
  - order:     files are listed by name, so the number at the start sets the
               order (in-between numbers like 00211 or 006001 slot a file in
               between two others; names are compared as text, not values)
  - place and camera:  "00010 Ann Arbor, MI (Pentax K1000).jpg" gives the
               caption "Fall 2025 · Ann Arbor, MI · Pentax K1000". Both are
               optional: "00010 Ann Arbor, MI.jpg", "00010 (Pentax K1000).jpg"
               and "00010.jpg" all work. A name still ending in the camera's
               own file name ("00010 AA011A-edited.jpg") counts as nothing.
               Files that aren't photos or clips (like the "00000 …" example
               name file Nathan keeps at the top) are ignored.
  - removal:   files moved out of the folder come off the site.

The site can't read the private Drive itself, so Claude fetches a listing of
the folder with the Google Drive connector (search_files with
"parentId = '<Film Photos id>' and trashed = false", saved as JSON:
{"files": [{"id", "title", "mimeType"}, ...]}) and runs:

    python3 tools/sync_film.py LISTING.json            # show what would change
    python3 tools/sync_film.py LISTING.json --apply    # change photos.js and files

It keeps tools/film-drive-files.json (site file name -> Drive file ID and
the file's original camera name), so a photo is recognised even after Nathan
renumbers or renames it. New Drive files aren't on the site yet: they're
listed so Claude can download and add them (long edge 1600px, JPEG q80,
keep any colour profile; RETO clips as three stills with
tools/reto_frames.py and `bounce: 3` in photos.js), then add
them to film-drive-files.json and run this again.
"""
import json, os, re, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(REPO, 'tools', 'film-drive-files.json')
PHOTOS = os.path.join(REPO, 'photos.js')
IMG = 'images/photography'
EXT = re.compile(r'\.(jpe?g|png|heic|mp4|mov)$', re.I)


def js(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def parse_photos():
    src = open(PHOTOS, encoding='utf-8').read()
    head, body = src.split('window.PHOTOS = [', 1)
    entries = {}
    for line in body.split('\n'):
        m = re.search(r"src: '" + IMG + r"/([^.']+)\.jpg'", line)
        if not m:
            continue
        e = {'name': m.group(1)}
        b = re.search(r'bounce: (\d+)', line)
        if b:
            e['bounce'] = int(b.group(1))
        for key in ('season', 'location', 'camera'):
            k = re.search(key + r": '((?:[^'\\]|\\.)*)'", line)
            if k:
                e[key] = k.group(1).replace("\\'", "'").replace('\\\\', '\\')
        y = re.search(r'year: (\d+)', line)
        if y:
            e['year'] = int(y.group(1))
        entries[e['name']] = e
    return head, entries


def endings(e):
    """A photo's file(s): 00050.jpg, or 00060.jpg, 00060-2.jpg, 00060-3.jpg"""
    return ['.jpg'] + [f'-{n}.jpg' for n in range(2, e.get('bounce', 1) + 1)]


def entry_line(e):
    parts = [f"src: '{IMG}/{e['name']}.jpg'"]
    if e.get('bounce'):
        parts.append(f"bounce: {e['bounce']}")
    if 'season' in e:
        parts.append(f"season: {js(e['season'])}")
    if 'year' in e:
        parts.append(f"year: {e['year']}")
    if e.get('location'):
        parts.append(f"location: {js(e['location'])}")
    if e.get('camera'):
        parts.append(f"camera: {js(e['camera'])}")
    return '    { ' + ', '.join(parts) + ' },'


def main():
    listing = [f for f in json.load(open(sys.argv[1], encoding='utf-8'))['files']
               if f.get('mimeType', '').startswith(('image/', 'video/'))]
    apply = '--apply' in sys.argv
    links = json.load(open(MAP, encoding='utf-8'))
    by_id = {l['drive_id']: l for l in links}
    head, entries = parse_photos()
    unlinked = sorted(set(entries) - {l['site'] for l in links})
    if unlinked:
        sys.exit('photos.js has entries with no Drive link (add them to '
                 'film-drive-files.json first, or they would be dropped): '
                 + ', '.join(unlinked))

    drive = sorted(listing, key=lambda f: f['title'].split(' ', 1)[0])
    new_files = [f['title'] for f in drive if f['id'] not in by_id]
    listed_ids = {f['id'] for f in drive}
    removed = [l for l in links if l['drive_id'] not in listed_ids]

    order, renames, places = [], [], []
    for f in drive:
        link = by_id.get(f['id'])
        if not link:
            continue
        title = EXT.sub('', f['title'].strip())
        prefix, _, rest = title.partition(' ')
        prefix = EXT.sub('', prefix)
        rest = rest.strip()
        if rest.lower() == link['original'].lower():
            rest = ''
        camera = ''
        m = re.match(r'^(.*?)\s*\(([^()]*)\)$', rest)
        if m:
            rest, camera = m.group(1).strip(), m.group(2).strip()
        caption = (rest, camera)
        e = entries[link['site']]
        if prefix != link['site']:
            renames.append((link['site'], prefix))
        old = (e.get('location') or '', e.get('camera') or '')
        if old != caption:
            places.append((prefix, old, caption))
        order.append((link, prefix, caption))

    old_order = [l['site'] for l in links if l['drive_id'] in listed_ids]
    moved = [p for (l, p, _), o in zip(order, old_order) if l['site'] != o]
    print(f'{len(order)} on the site after sync; {len(new_files)} new in Drive; '
          f'{len(removed)} removed; {len(renames)} renumbered; '
          f'{len(places)} place/camera changes; order changed: {bool(moved)}')
    for t in new_files:
        print('  NEW (needs adding):', t)
    for l in removed:
        print('  remove:', l['site'], l['original'])
    for a, b in renames:
        print(f'  renumber: {a} -> {b}')
    show = lambda c: ' · '.join(x for x in c if x) or '(none)'
    for p, a, b in places:
        print(f'  caption {p}: {show(a)} -> {show(b)}')
    if not apply:
        print('(dry run; add --apply to make these changes)')
        return

    git = lambda *a: subprocess.run(['git', '-C', REPO, *a], check=True)
    for l in removed:
        e = entries.pop(l['site'])
        for end in endings(e):
            p = f"{IMG}/{l['site']}{end}"
            if os.path.exists(os.path.join(REPO, p)):
                git('rm', '-q', p)
    # Rename in two steps (via a temporary name) so swapped numbers don't collide
    for a, _ in renames:
        for end in endings(entries[a]):
            git('mv', f'{IMG}/{a}{end}', f'{IMG}/{a}.sync-tmp{end}')
    for a, b in renames:
        for end in endings(entries[a]):
            git('mv', f'{IMG}/{a}.sync-tmp{end}', f'{IMG}/{b}{end}')
    lines, new_links = [], []
    for link, prefix, (place, camera) in order:
        e = dict(entries[link['site']], name=prefix)
        for key, value in (('location', place), ('camera', camera)):
            if value:
                e[key] = value
            else:
                e.pop(key, None)
        lines.append(entry_line(e))
        new_links.append(dict(link, site=prefix))
    open(PHOTOS, 'w', encoding='utf-8').write(head + 'window.PHOTOS = [\n' + '\n'.join(lines) + '\n];\n')
    open(MAP, 'w', encoding='utf-8').write(
        '[\n' + ',\n'.join('  ' + json.dumps(l, ensure_ascii=False) for l in new_links) + '\n]\n')
    print('applied')


if __name__ == '__main__':
    main()
