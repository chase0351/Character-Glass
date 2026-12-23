"""Expand artwork packs into cacheable assets and a single-file offline download."""
from html import escape
from pathlib import Path
import argparse
import base64
import hashlib
import json
import re
import shutil
import subprocess
from zipfile import ZipFile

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


def encode_portrait(master, target):
    # Keep the full silhouette on wide paintings. Never crop the original.
    subprocess.run([
        'ffmpeg', '-v', 'error', '-y', '-i', str(master),
        '-vf', 'scale=540:720:force_original_aspect_ratio=decrease:flags=lanczos,'
               'pad=540:720:(ow-iw)/2:(oh-ih)/2:black,setsar=1,format=yuv420p',
        '-frames:v', '1', '-c:v', 'libaom-av1', '-still-picture', '1',
        '-threads', '2', '-cpu-used', '6', '-crf', '27', str(target)
    ], check=True)
    return 'data:image/avif;base64,' + base64.b64encode(target.read_bytes()).decode('ascii')


def build_bestiary_gallery(source, site):
    """Share the app's artwork, entry names and aliases with the searchable gallery."""
    def data_after(marker):
        return json.JSONDecoder().raw_decode(source, source.index(marker) + len(marker))[0]

    entries = data_after('const BestiaryData=')['entries']
    portraits = data_after(' const portraits=')
    cards = []
    for number, entry in enumerate(sorted(entries, key=lambda e: e['name'].casefold()), 1):
        art = portraits[entry['id']]
        name = escape(entry['name'])
        keywords = ' '.join([entry['name'], art['caption'], *entry['aliases']])
        url = escape(art['src'])
        cards.append(
            f'<li data-index="{escape(keywords)}"><a href="{url}" aria-label="Enlarge {name}">'
            f'<img loading="lazy" src="{url}" alt="{escape(art["alt"])}" width="540" height="720">'
            f'<span><small>{number:03d}</small>{name}</span></a></li>'
        )
    template = (ROOT / 'gallery' / 'monster-art.html').read_text(encoding='utf-8')
    gallery = template.replace('<!-- portraits -->', '\n'.join(cards))
    (site / 'monster-art.html').write_text(gallery, encoding='utf-8')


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
            master = None
            if 'master' in entry:
                name = entry['master']
                if not re.fullmatch(r'monsters-\d{2}/[a-z0-9-]+\.png', name) or not key.endswith('.avif'):
                    raise ValueError(f'Invalid portrait path for {key}')
                master = pack.parent / name
                body = master.read_bytes()
            else:
                value = entry['data']
                body = decode(value)
            if not body or len(body) != entry['bytes']:
                raise ValueError(f'Wrong size for {key}')
            if hashlib.sha256(body).hexdigest() != entry['sha256']:
                raise ValueError(f'Wrong checksum for {key}')
            if master is not None:
                value = encode_portrait(master, site / key)
            else:
                (site / key).write_bytes(body)
            embedded[key] = value if not value[:1].isdigit() else value.split(':', 1)[1]
    if not embedded or set(ASSET.findall(source)) != embedded.keys():
        raise ValueError('The app and the artwork packs disagree')
    (site / 'index.html').write_text(source, encoding='utf-8')
    offline = ASSET.sub(lambda m: embedded[m[0]], source)
    (site / 'Character-Glass.html').write_text(offline, encoding='utf-8')
    # Keep the design previews outside the playable application and the offline file.
    for name in ('spell-actions.html', 'spell-windows.html', 'spell-windows-2.html', 'spell-scrolls.html'):
        preview = ROOT / 'gallery' / name
        if not set(ASSET.findall(preview.read_text(encoding='utf-8'))) <= embedded.keys():
            raise ValueError(f'Missing artwork for {name}')
        shutil.copyfile(preview, site / name)
    for folder, first in (('psionics', 106), ('psionic-powers', 111)):
        preview = ROOT / 'gallery' / f'{folder}.html'
        shutil.copyfile(preview, site / preview.name)
        (site / folder).mkdir(exist_ok=True)
        for number in range(first, first + 5):
            image = f'{folder}/{number}.png'
            shutil.copyfile(ROOT / 'gallery' / image, site / image)
    build_bestiary_gallery(source, site)
    for gallery in sorted((ROOT / 'gallery').glob('monster-art-??.html')):
        batch = gallery.stem[-2:]
        manifest = ROOT / 'artwork' / f'monsters-{batch}.json'
        entries = json.loads(manifest.read_text(encoding='utf-8'))
        if set(ASSET.findall(gallery.read_text(encoding='utf-8'))) != entries.keys():
            raise ValueError(f'Gallery and manifest disagree for {batch}')
        shutil.copyfile(gallery, site / gallery.name)
        with ZipFile(site / f'Character-Glass-Batch-{batch}.zip', 'w') as archive:
            archive.write(manifest, manifest.name)
            for item in entries.values():
                archive.write(manifest.parent / item['master'], item['master'])
    print(f'Built {len(embedded)} images and the offline download')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    build(parser.parse_args().directory)
