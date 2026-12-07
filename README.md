# Character Glass

Character Glass is a standalone tabletop character app forked from [Sepia](https://github.com/chase0351/Sepia). The new Character tab uses Sepia's inventory, encumbrance, and Vault engine. Sheet tools opens the rest of the inherited app.

## Test the development branch

Run this from the checkout with Python 3.

```sh
python -B -m http.server 4189 --bind 127.0.0.1
```

Open [Character Glass on port 4189](http://127.0.0.1:4189/). On first use, choose a local account, then select **Load demo character** on the blank sheet. The demo adds Teldryn alongside existing records. Use **Vault / Accounts** to import an existing backup when you want to test with your own character.

Use the curved arrow to flip the mannequin. Pick the backpack, then use the backpack icon beneath the item list to switch between packing and worn views. Open **Storage** and right-click a destination folder to find an item to move. The folder's action button offers the same move list.

## Branches and releases

- `development` holds Character Glass changes and the test build.
- `main` is the release branch. Its initial baseline comes from Sepia's published branch.
- `upstream` points to the original Sepia project. Keep Character Glass changes on the fork.

Keep `index.html` standalone. The local preview uses a dedicated origin for its Vault. Give any hosted preview a different origin from Sepia before accepting character data, since browser storage is shared by origin.

The packing view shows the earliest sourced bulk code in the current lookup for each matched item. Items without a comparable published value appear under Unplaced. Same-sheet moves in the Storage Directory use the inventory engine. Separate character-sheet transfers use Sheet tools.
