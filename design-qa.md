# Character Glass design verification

The five Character tab mockups cover the idle overview, equipped-item close-up, pack contents, worn backpack, and Storage Directory. The same-state desktop comparison shows the worn backpack mockup and the 1440 by 1024 Chrome capture side by side. The running app uses live inventory rows and keeps Vault and Sheet tools in the header.

- [Same-state visual comparison](D:/Codex/Scratch/character-glass-build/glass-design-comparison.png)
- [Desktop overview](D:/Codex/Scratch/character-glass-build/glass-desktop-final.png)
- [Worn backpack](D:/Codex/Scratch/character-glass-build/glass-worn-final.png)
- [Storage Directory and move search](D:/Codex/Scratch/character-glass-build/glass-storage-final.png)
- [390 px viewport](D:/Codex/Scratch/character-glass-build/glass-mobile-final.png)

## Verified in the browser

- Choose the DM account and load the demo from the default blank sheet.
- Show attribute effects, flip the mannequin, select the shaded upper back, and switch between the backpack packing and worn views.
- Filter the list to the backpack, toggle directory weights, right-click the folder, search for Torch, and move it inside. The location survives reload.
- Open Vault / Accounts at desktop size. The document stays within the 390 px viewport without horizontal scrolling.
- Add a backpack through the original item form. It appears on the upper back with the existing pack. Right-click the item and open its Rename editor.
- No runtime exceptions were observed in the main browser walkthrough.

The source-backed bulk lookup and bespoke item artwork cover an initial set of equipment. Separate character-sheet transfers are available through Sheet tools. The preview is served from a separate loopback origin.

## Character tab annotation review

Chrome at 1058 and 390 pixels passed the attribute hover and selection, gold-highlighted reference, mannequin silhouette and both torso views, AC display, individual bulk codes, inventory column fit, and overview and Sheet tools round-trip. The outlined figure uses separate contours for front and back. The storage and item lists flow with the page.

The overview uses the live Sepia coin ledger and load summary. An independent Chrome session opened Edit Coins, Transfer, Make Change, and the Encumbrance chart. The sourced bulk lookup matches 32 of 69 catalog records directly. Unsupported or ambiguous variants remain unrecorded.

## NWN menu theme

The [approved Character tab mockup](D:/Codex/Scratch/character-glass-nwn-attribute-symbols.png) and the [development capture](D:/Codex/Scratch/character-glass-menu-after-1536.png) show Teldryn from behind with the backpack selected. Each is 1536 × 1024 pixels at 1× density.

- [Full-screen and focused attribute comparison](D:/Codex/Scratch/character-glass-menu-comparison.png)
- [1058 px development capture](D:/Codex/Scratch/character-glass-menu-after-1058.png)
- [390 px development capture](D:/Codex/Scratch/character-glass-menu-after-390.png)

The first capture showed navy gutters, brown panels, gold dividers, ornate lettering, and a blank artwork area in the container description. The revised build uses nearly black panels, gray rules, ivory Georgia text, the raised Character tab, and the six 16 × 16 glyphs from the game. The matching container view shows its name, worn position, total weight, and existing worn-item artwork. Item rows, armor class, and the pack grid use live character data. Georgia has a slightly heavier appearance than the mockup lettering.

The packing grid's narrow viewport overflow was fixed by constraining each cell to its column. The revised build passed width checks at all three sizes. Browser checks also passed for attribute hover and selection, mannequin flip, the backpack and purchase icons, overview, and return from Sheet tools. No runtime exceptions were observed in these checks.

## Approved Character tab

The [approved mockup](D:/Codex/Scratch/character-glass-original-icon-matching-backpack-mockup.png) and [development capture](D:/Codex/Scratch/character-glass-build/approved-design-desktop.png) share the dark frame, single-width dividers, gold Character tab profile, and mannequin controls. The worn backpack and its close-up show the same clasp, straps, and pouches from different angles. The capture uses live inventory rows, calculated armor class, and the saved pack contents.

Chrome checks passed at 1536, 666, and 390 px. They covered front and rear plate artwork, fitted body regions, the switch back to the felt mannequin after unequipping plate, older saved gear records, and the worn and packing views. The purse, encumbrance, item icons, purchase catalog, and return from Sheet tools also passed.

final result: passed
