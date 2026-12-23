"""Fetch the twelve CC0 inputs to the optional, local Blender rebuild."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

from c4_paths import SOURCE, ASSETS


def fetch(entry):
    name, url = entry['name'], entry['url']
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or parsed.hostname not in ('dl.polyhaven.org', 'dl.polyhaven.com'):
        raise ValueError(url)
    dest = ASSETS / name
    if dest.parent.resolve() != ASSETS.resolve():
        raise ValueError(name)
    if dest.exists() and sha256(dest.read_bytes()).hexdigest() == entry['sha256']:
        return
    req = Request(url, headers={'User-Agent': 'Wuhan-University-Campus-Model/1.0'})
    with urlopen(req, timeout=75) as response:
        data = response.read()
    if sha256(data).hexdigest() != entry['sha256']:
        raise ValueError(f'Changed file at source: {name}')
    dest.write_bytes(data)


if __name__ == '__main__':
    ASSETS.mkdir(parents=True, exist_ok=True)
    entries = json.loads((SOURCE / 'textures.json').read_text('utf-8'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, entries))
    print(f'Checked {len(entries)} Poly Haven maps')
