# Character Glass

Character Glass is a standalone tabletop character app forked from [Sepia](https://github.com/chase0351/Sepia). The new Character tab uses Sepia's inventory, encumbrance, and Vault engine. Sheet tools opens the rest of the inherited app.

## Test the development branch

Open `index.html` directly, or run the preview from this checkout with Python 3.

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

Keep `index.html` standalone. Hosted builds use Character Glass storage keys, so players can use both apps on the same GitHub Pages domain. Use Vault / Accounts to bring over a Sepia backup.

The packing view shows the earliest sourced bulk code in the current lookup for each matched item. Items without a comparable published value appear under Unplaced. Same-sheet moves in the Storage Directory use the inventory engine. Separate character-sheet transfers use Sheet tools.
