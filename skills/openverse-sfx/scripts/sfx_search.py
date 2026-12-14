#!/usr/bin/env python3
"""Search Openverse for free sound effects and download the ones you pick.

Openverse (openverse.org) indexes Creative Commons audio from Freesound, Wikimedia and others.
No API key is needed: anonymous use allows about 20 searches a minute and 200 a day.

usage:
  python sfx_search.py "whoosh"                      -> list matches (id, seconds, license, title)
  python sfx_search.py "whoosh" --max-sec 3 --n 10   -> only short clips, show 10
  python sfx_search.py --get <id> [<id> ...]         -> download into the library, print the local path

Only licenses safe for videos you post or sell are allowed by default: CC0, Public Domain Mark and CC BY
(BY needs a credit line, which is saved next to every download and collected by sfx_mix.py).
NC (non-commercial), ND (no changes) and SA licenses are left out on purpose.
"""
import argparse, json, os, sys, urllib.parse, urllib.request

API = 'https://api.openverse.org/v1/audio/'
UA = 'openverse-sfx-skill/1.0'
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library')
SAFE = 'cc0,pdm,by'


def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            sys.exit('RATE_LIMIT: Openverse allows about 20 searches a minute and 200 a day without a key. Wait a minute, or reuse sounds already in the library.')
        raise


def search(q, n, max_sec, licenses):
    params = {'q': q, 'license': licenses, 'page_size': min(50, max(n * 3, 20)),
              'fields': 'id,title,duration,license,license_version,creator,source,url,filetype,attribution,foreign_landing_url'}
    data = get_json(API + '?' + urllib.parse.urlencode(params))
    rows = []
    for r in data.get('results', []):
        sec = (r.get('duration') or 0) / 1000
        if max_sec and (sec == 0 or sec > max_sec):
            continue
        rows.append(r)
        if len(rows) >= n:
            break
    for r in rows:
        print(f"{r['id']}  {(r.get('duration') or 0)/1000:5.1f}s  {r['license'].upper():4}  {r.get('source',''):10}  {r['title'][:70]}")
    if not rows:
        print('NO_RESULTS: try a simpler word (e.g. "swoosh" instead of "cinematic swoosh transition"), or raise --max-sec')


def download(ids):
    os.makedirs(LIB, exist_ok=True)
    for i in ids:
        meta = get_json(API + i + '/')
        if meta['license'] not in SAFE.split(','):
            print(f'SKIPPED {i}: license {meta["license"]} is not safe for posted videos'); continue
        ext = meta.get('filetype') or 'mp3'
        dst = os.path.join(LIB, f'{i}.{ext}')
        if not os.path.exists(dst):
            req = urllib.request.Request(meta['url'], headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r, open(dst, 'wb') as f:
                f.write(r.read())
        keep = {k: meta.get(k) for k in ('id', 'title', 'creator', 'license', 'license_version', 'source', 'foreign_landing_url', 'attribution', 'duration')}
        json.dump(keep, open(os.path.join(LIB, f'{i}.json'), 'w'), indent=1)
        print(os.path.abspath(dst))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('query', nargs='?')
    ap.add_argument('--n', type=int, default=8)
    ap.add_argument('--max-sec', type=float, default=6)
    ap.add_argument('--license', default=SAFE)
    ap.add_argument('--get', nargs='+')
    a = ap.parse_args()
    if a.get: download(a.get)
    elif a.query: search(a.query, a.n, a.max_sec, a.license)
    else: ap.print_help()
