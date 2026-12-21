# Character Glass

Character Glass is a standalone tabletop character app forked from [Sepia](https://github.com/chase0351/Sepia). The new Character tab uses Sepia's inventory, encumbrance, and Vault engine. Sheet tools opens the rest of the inherited app.

## Test the development branch

Run the preview from this checkout with Python 3 and FFmpeg 6 or newer on the system path. FFmpeg needs the AVIF muxer and libaom-av1 encoder. The preview expands the image packs into a temporary directory and serves both the hosted page and the offline download.

```sh
python -B scripts/serve_local.py
```

The app includes the original magic-item and spell entries, citations and tables. It opens each book on demand without a separate service or network request.

To refresh the text from the authorized PDF archive, install PyMuPDF and run both commands. The archive contains `1st Edition (ODD, D&D Basic, AD&D)` and `Premium Editions`. The exporter accepts `--pymupdf-path` for an existing installation.

```sh
python -B scripts/export_book_sources.py --archive "path/to/D&D books"
python -B scripts/embed_book_sources.py
```

Run `python -B scripts/embed_book_sources.py --check` to verify all embedded entries against the exported files and catalog IDs.

Open [Character Glass on port 4189](http://127.0.0.1:4189/). On first use, choose a local account, then select **Load demo character** on the blank sheet. The demo adds Teldryn alongside existing records. Use **Vault / Accounts** to import an existing backup when you want to test with your own character.

Use the curved arrow to flip the mannequin. Pick the backpack, then use the backpack icon beneath the item list to switch between packing and worn views. Open **Storage** and right-click a destination folder to find an item to move. The folder's action button offers the same move list.

## Branches and releases

- `development` holds Character Glass changes and the test build.
- `main` is the release branch. The Pages workflow publishes releases from this branch.
- `upstream` points to the original Sepia project. Keep Character Glass changes on the fork.

The hosted [app](https://chase0351.github.io/Character-Glass/) loads illustrations, scans, icons and inventory sheets from `assets/` as needed. `scripts/build_artwork.py` verifies the size and SHA-256 of each image in `artwork/`, then builds that directory and the complete [offline app](https://chase0351.github.io/Character-Glass/Character-Glass.html). Use **Vault / Accounts → Download offline app** to save the latter as a single HTML file. The app download contains no player data. Export your Vault separately before moving between browsers or between the site and the offline copy.

The [Composite beasts gallery](https://chase0351.github.io/Character-Glass/monster-art-09.html) includes all twelve portraits from batch 09. [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-09.zip) with their checksums. The build verifies the originals, converts each to a 540 × 720 AVIF and uses the same encoded image in both editions.

Hosted builds use Character Glass storage keys, so players can use both apps on the same GitHub Pages domain. Use Vault / Accounts to bring over a Sepia backup.

The packing view shows the earliest sourced bulk code in the current lookup for each matched item. Items without a comparable published value appear under Unplaced. Same-sheet moves in the Storage Directory use the inventory engine. Separate character-sheet transfers use Sheet tools.
