# Character Glass

Character Glass is a standalone tabletop character app forked from [Sepia](https://github.com/chase0351/Sepia). The new Character tab uses Sepia's inventory, encumbrance, and Vault engine. Sheet tools opens the rest of the inherited app.

## Test the development branch

Run this from the checkout with Python 3 and PyMuPDF to read verbatim magic-item and spell entries and relevant table rows from a local D&D book archive.

The magic-item and spell catalogs filter by edition and book. The spell catalog also filters by tradition and level. The hosted site loads the authorized book entries from the static `book-sources/` directory. The local preview reads original entries from the local archive.

```sh
python -B scripts/serve_local.py --archive "D:/path/to/Dungeons & Dragons [multi]"
```

The app listens on port 4189 and the book reader listens on port 4213. Both bind to `127.0.0.1`. The archive path is the folder containing `1st Edition (ODD, D&D Basic, AD&D)` and `Premium Editions`. Add `--books-only` if the preview is already running on port 4189.

Regenerate the hosted text files and printed table rows from the archive before publishing catalog updates.

```sh
python -B scripts/export_book_sources.py --archive "path/to/D&D books"
```

Both readers accept `--pymupdf-path` when PyMuPDF is installed in a separate directory.

For the character sheet without the book reader, start a static preview.

```sh
python -B -m http.server 4189 --bind 127.0.0.1
```

Open [Character Glass on port 4189](http://127.0.0.1:4189/). On first use, choose a local account, then select **Load demo character** on the blank sheet. The demo adds Teldryn alongside existing records. Use **Vault / Accounts** to import an existing backup when you want to test with your own character.

Use the curved arrow to flip the mannequin. Pick the backpack, then use the backpack icon beneath the item list to switch between packing and worn views. Open **Storage** and right-click a destination folder to find an item to move. The folder's action button offers the same move list.

## Branches and releases

- `development` holds Character Glass changes and the test build.
- `main` is the release branch. The Pages workflow publishes releases from this branch.
- `upstream` points to the original Sepia project. Keep Character Glass changes on the fork.

Keep `index.html` standalone. Hosted builds use Character Glass storage keys, so players can use both apps on the same GitHub Pages domain. Use Vault / Accounts to bring over a Sepia backup.

The packing view shows the earliest sourced bulk code in the current lookup for each matched item. Items without a comparable published value appear under Unplaced. Same-sheet moves in the Storage Directory use the inventory engine. Separate character-sheet transfers use Sheet tools.
