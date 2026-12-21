"""Expand artwork packs into cacheable assets and a single-file offline download."""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent.parent
ASSET = re.compile(r'assets/[a-z0-9_-]+\.(?:png|webp|jpg|avif|gif|svg)')
ALPHABET = ''.join(chr(i) for i in range(33, 127) if i not in (34, 60, 92))


def decode(value):
    if value.startswith('data:image/'):
        return base64.b64decode(value.split(',', 1)[1], validate=True)
    # Packed book scans and inventory sheets use 13 bits per pair.
    if value.startswith('p91:'):
        _, count, chars = value.split(':', 2)
        digits = {c: i for i, c in enumerate(ALPHABET)}
    else:
        count, chars = value.split(':', 1)
        digits = {c: i for i, c in enumerate(chr(i) for i in range(35, 127) if i != 60)}
    count = int(count)
    if len(chars) != 2 * ((8 * count + 12) // 13):
        raise ValueError('Invalid packed size')
    out = bytearray()
    bits = word = 0
    for a, b in zip(chars[::2], chars[1::2]):
        word |= (digits[a] * 91 + digits[b]) << bits
        bits += 13
        while bits >= 8:
            out.append(word & 255)
            word >>= 8
            bits -= 8
    return bytes(out[:count])


def build(site):
    source = (ROOT / 'index.html').read_text(encoding='utf-8')
    if site.resolve() == ROOT:
        raise ValueError('Use a separate output directory')
    (site / 'assets').mkdir(parents=True, exist_ok=True)
    embedded = {}
    for pack in sorted((ROOT / 'artwork').glob('*.json')):
        for key, entry in json.loads(pack.read_text(encoding='utf-8')).items():
            if not ASSET.fullmatch(key) or key in embedded:
                raise ValueError(f'Invalid or duplicate asset {key}')
            value = entry['data']
            body = decode(value)
            if not body or len(body) != entry['bytes']:
                raise ValueError(f'Wrong size for {key}')
            if hashlib.sha256(body).hexdigest() != entry['sha256']:
                raise ValueError(f'Wrong checksum for {key}')
            (site / key).write_bytes(body)
            embedded[key] = value if not value[:1].isdigit() else value.split(':', 1)[1]
    if not embedded or set(ASSET.findall(source)) != embedded.keys():
        raise ValueError('The app and the artwork packs disagree')
    (site / 'index.html').write_text(source, encoding='utf-8')
    offline = ASSET.sub(lambda m: embedded[m[0]], source)
    (site / 'Character-Glass.html').write_text(offline, encoding='utf-8')
    print(f'Built {len(embedded)} images and the offline download')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    build(parser.parse_args().directory)
