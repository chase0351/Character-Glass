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

## Skills and attribute dialogs • December 14, 2026

I compared the fresh Teldryn demo against the selected 1283 × 1226 Skills mockup (option 2) with Hear Noise highlighted. The finished screen keeps the portrait, personal details and counters above the checks. Hunger & Thirst sits on the marked divider. Expanded senses fill the space freed by removing the combat footer. The existing themes and tab treatment remain in place.

- At 1283 × 1226 and 951 × 909 all four groups fit. At 390 × 844 the profile wraps, category headings span the table, and the tab scrolls vertically. All three viewports passed without horizontal overflow.
- The first build needed corrections to the language names and Background panel. The next check caught a stale result after a race change. The final checks verified the campaign catalog entries, the main Background editor, clearing rolls after race changes, automatic dwarf detection of inclines, and the elf’s 4-in-6 passage check.
- Manual hunger and thirst statuses, custom chances, subdual damage, psionic points and appearance notes survived a character data round trip. The portrait could be replaced and reset. Only a new demo receives the sample values.
- All six attribute dialogs and hover panels passed at 951 × 909 and 390 × 844. Rules scroll continuously, adjustment controls stay centered and the smaller citations remain right-aligned. Rule headings measured 40.18 px and tooltip headings measured 28 px.

## Movement and inventory • December 14, 2026

- Movement and Encumbrance showed 90 yards outdoors and 90 feet indoors per round at 9″. Custom movement of 6″ changed both to 60 in their respective units. Clearing it restored both values. Help and close measured 32 × 32 px with an 8 px gap.
- The notes field reached both pane edges at 1920, 1328, 667, 390 and 360 px. The equipment catalog displayed 80 px icons on desktop and 64 px icons on phones. Its new height limit fit the available viewport.
- Dragging the rope from its lower-right square kept its original dimensions. The four highlighted cells matched the final placement, including a one-cell move. The eight-cell item behaved the same way. A collision left the original location unchanged. Bulk remains available in the item description.
- The Use, Equip and Store checks confirmed that an item can open for use, occupy a free slot or move to a selected container. Occupied slots remained intact.

final result: passed

## Spell windows · December 16, 2026

**Visual comparison**

The [selected reference](D:/Codex/Home/generated_images/01a27ddb-00f4-7752-b580-870003e18004/exec-7abf7f5f-7d68-4805-b19a-077b005224cf.png) shows Read Languages with Spell effect active, the related spell collapsed, and Edit description available. At 951 × 909 CSS pixels and 1× density, the [desktop capture](D:/Projects/.codex-tmp/glass-spell-register-261216/actual.png) contains a [935 × 582 spell window](D:/Projects/.codex-tmp/glass-spell-register-261216/detail.png). The [side-by-side comparison](D:/Projects/.codex-tmp/glass-spell-register-261216/comparison.png) scales the full 1587 × 991 reference to 949 × 593 on the left. The right side uses the unscaled browser capture with the corresponding outer margin. The original Powers path was also checked with a [known spell](D:/Projects/.codex-tmp/glass-spell-register-261216/qa-tests/register-951-known-effect-1797419723524.png).

**Findings and fixes**

- P0. The first build inherited automatic window widths. Book spells collapsed and the character window shrank to 144 px. The spell layout now uses the app’s popup sizing layer. The full title, two tabs, stats, descriptions and footer fit the corrected desktop width.
- P0. The first sizing fix kept the closed catalog dialog on screen. Restricting layout rules to open dialogs restored dismissal and immediate access to Powers. The character window delegates dismissal to its existing close control.
- P2. The first desktop comparison showed a centered tab strip and an overly wide gap before Read Magic. Left alignment, a tighter heading, and adjusted spacing bring the tabs, related link, and source line into alignment with the reference.
- P2. Long stat lists displaced the illustration in portrait view. The [mobile stat list](D:/Projects/.codex-tmp/glass-spell-register-261216/2e-start.png) and [scrolled state](D:/Projects/.codex-tmp/glass-spell-register-261216/2e-end.png) keep the illustration visible as the fields move. [Portrait at 360 × 800](D:/Projects/.codex-tmp/glass-spell-register-261216/phone.png) places the stats above the text. [Landscape at 667 × 375](D:/Projects/.codex-tmp/glass-spell-art-261216/fireball-landscape.png) keeps a smaller illustration beside the stats.
- P2. Some print layouts split the area of effect or combined several attributes on one line. Verified Magic Missile and Unceasing Vigilance of the Holy Sentinel in both sizes after correcting extraction. Original text and tables remain in Book entry.

**Interaction checks**

Offline Chromium checks exercised Creator, book browsing, learning, returning to the selected spell and scroll offset, inspecting known and prepared spells, editing character text, keyboard tab selection, Read Magic expansion, and dismissal. The [long description](D:/Projects/.codex-tmp/glass-spell-register-261216/long.png) scrolls independently, with the source and action footer fixed. No JavaScript exceptions were observed. Automated checks found nonempty reading content for all 2,675 catalog entries. The complete catalog was not individually proofread.

**Remaining differences**

The in-app serif and art differ slightly from the mockup. Mobile checks used emulated viewports.

**Spell illustrations**

[Eight examples](D:/Projects/.codex-tmp/glass-spell-art-261216/examples.png) show the artwork used in the spell windows. The 191 core spells and 2,675 book records resolve to 1,724 distinct illustrations. Reprints and spelling variants share the same art. The pictures illustrate effects and omit mechanical details such as exact creature counts. User-defined names without a matching spell leave the space available for stats.

Offline checks decoded all 30 embedded AVIF sheets. Each assigned image had distinct, nonblank pixels. The Creator, book, known and prepared windows displayed the same art for Read Languages, including after editing the description. [Fireball on a phone](D:/Projects/.codex-tmp/glass-spell-art-261216/fireball-phone.png) and [Call Lightning on desktop](D:/Projects/.codex-tmp/glass-spell-art-261216/call-lightning-951.png) show the layout at different sizes.

final result: passed

## Character Creator · selected layouts 3, 8, 11, 18, 24 and 26

[Numbered comparison of the selected mockups and browser captures](D:/Projects/.codex-tmp/glass-creator-261216/creator-comparison.html)

The [Creator gallery](D:/Codex/Handoffs/Character-Glass-Creator-Mockups-261216/index.html) supplies the reference images. Start measures 1488 × 1057. The other five measure 1579 × 996. The desktop browser ran at 1442 × 909 and 951 × 909 with additional mobile emulation at 390 × 844 and 320 × 680. All six dialogs stayed centered, with left-aligned selects, an upper-right close button and no horizontal overflow. Back and Continue stayed available under the scrollable step content. These checks used an offline Chromium test profile with demo characters.

| Choice | Design and controls | Desktop | Phone |
| --- | --- | --- | --- |
| 3 | Start | [start view](D:/Projects/.codex-tmp/glass-creator-261216/qa1442drafts.png) | [start view](D:/Projects/.codex-tmp/glass-creator-261216/qa390drafts.png) |
| 8 | Class | [class view](D:/Projects/.codex-tmp/glass-creator-261216/qa1442class.png) | [class view](D:/Projects/.codex-tmp/glass-creator-261216/qa390class.png) |
| 11 | Identity | [identity view](D:/Projects/.codex-tmp/glass-creator-261216/qa1442identity.png) | [identity view](D:/Projects/.codex-tmp/glass-creator-261216/qa390identity.png) |
| 18 | Attribute scores | [scores view](D:/Projects/.codex-tmp/glass-creator-261216/qa1442scores.png) | [scores view](D:/Projects/.codex-tmp/glass-creator-261216/qa390scores.png) |
| 24 | Appearance & personality | [appearance view](D:/Projects/.codex-tmp/glass-creator-261216/qa1442appearance.png) | [appearance view](D:/Projects/.codex-tmp/glass-creator-261216/qa390appearance.png) |
| 26 | Age & backgrounds | [age view](D:/Projects/.codex-tmp/glass-creator-261216/qa1442age.png) | [age view](D:/Projects/.codex-tmp/glass-creator-261216/qa390age.png) |

Compared with the mockups, the forms use live draft data and keep optional controls for custom entries, notes, rule explanations, rerolls, roll history and generating missing details. On narrow screens the artwork moves above the fields. The Dwarf illustrations come from the chosen designs. Additional illustrations cover the other races. The pictures are representative. The name, height and color samples follow field changes.

The first browser pass exposed stacked labels on the attributes form and pale type on the gold age button. After adjusting the alignment and contrast, I rechecked the six screens, draft list, roll history, custom culture, name and height previews, appearance rerolls, gender, notes and color samples. I applied a [manual age](D:/Projects/.codex-tmp/glass-creator-261216/qa1442manual.png), opened [scores and backgrounds](D:/Projects/.codex-tmp/glass-creator-261216/qa1442expanded.png), continued to Languages and went back. The phone flow rolled a Dwarf’s age from edited scores, reached Languages and preserved age and scores on Back, close and Resume. Browser tests reported no script exceptions.

The standalone development file measured 104,761,437 bytes. Sharing one copy of the existing serpent emblem kept the mask available to both CSS properties. All 55 scripts parsed. Mobile measurements used emulation.

final result: passed

## Creator and Vault follow-up · 17 December 2026

The [25 numbered mockups](D:/Codex/Handoffs/Character-Glass-Options-261217/index.html) are design choices for Vault shortcuts, Race, Languages and Hit points. All images loaded offline at 1442 × 909 and 390 × 844. The gallery kept one choice per group and copied the same numbers shown in the previews. The clipboard test used an isolated substitute.

Using demo drafts in Chromium on desktop and an emulated phone, I checked the [Cleric portrait](D:/Projects/.codex-tmp/glass-creator-261216/qa1442cleric17.png), Identity reroll with fixed allegiance and custom notes, [attribute rolls](D:/Projects/.codex-tmp/glass-creator-261216/qa1442history17.png), and [opening Intelligence over the roller](D:/Projects/.codex-tmp/glass-creator-261216/qa1442attribute17.png). All six names opened the correct score. The roll history survived a draft resume. A separate check loaded a historical 4d6 record and rolled 72 more times, verifying the sums, consecutive numbering and 50-record limit.

I checked [age modifiers on mobile](D:/Projects/.codex-tmp/glass-creator-261216/qa390ageAfter17.png), rolled twice from the same base scores, applied a manual age and continued to Languages. A Dwarf draft also progressed through the 40 + 5d4 roll at 951 × 909. All 55 scripts parsed.

## Vault shortcuts and Creator selections · 17 December 2026

Checked the four selected designs in offline Chromium. The desktop screenshots use the reference dimensions at 1×. Each pair shows the reference on the left and the working screen on the right at equal scale. Detail views use the same crop on each side. Phone screenshots use 390 × 844 emulation.

| Reference | Desktop viewport | App | First comparison | Final comparison | Detail | Mobile |
| --- | --- | --- | --- | --- | --- | --- |
| [05 · Vault shortcuts](D:/Codex/Handoffs/Character-Glass-Options-261217/05.png) | 1488 × 1057 | [screen](D:/Projects/.codex-tmp/glass-creator-261216/qa1488Vault18.png) | [first](D:/Projects/.codex-tmp/glass-creator-261216/pairpreVault18.png) | [final](D:/Projects/.codex-tmp/glass-creator-261216/pairfinalVault18.png) | [detail](D:/Projects/.codex-tmp/glass-creator-261216/focusfinalVault18.png) | [phone](D:/Projects/.codex-tmp/glass-creator-261216/qa390Vault18.png) |
| [13 · Race](D:/Codex/Handoffs/Character-Glass-Options-261217/13.png) | 1579 × 996 | [screen](D:/Projects/.codex-tmp/glass-creator-261216/qa1488Race18.png) | [first](D:/Projects/.codex-tmp/glass-creator-261216/pairpreRace18.png) | [final](D:/Projects/.codex-tmp/glass-creator-261216/pairfinalRace18.png) | [detail](D:/Projects/.codex-tmp/glass-creator-261216/focusfinalRace18.png) | [phone](D:/Projects/.codex-tmp/glass-creator-261216/qa390Race18.png) |
| [20 · Languages](D:/Codex/Handoffs/Character-Glass-Options-261217/20.png) | 1579 × 996 | [screen](D:/Projects/.codex-tmp/glass-creator-261216/qa1488Lang18.png) | [first](D:/Projects/.codex-tmp/glass-creator-261216/pairpreLang18.png) | [final](D:/Projects/.codex-tmp/glass-creator-261216/pairfinalLang18.png) | [detail](D:/Projects/.codex-tmp/glass-creator-261216/focusfinalLang18.png) | [phone](D:/Projects/.codex-tmp/glass-creator-261216/qa390Lang18.png) |
| [22 · Hit points](D:/Codex/Handoffs/Character-Glass-Options-261217/22.png) | 1488 × 1057 | [screen](D:/Projects/.codex-tmp/glass-creator-261216/qa1488Hp18.png) | [first](D:/Projects/.codex-tmp/glass-creator-261216/pairpreHp18.png) | [final](D:/Projects/.codex-tmp/glass-creator-261216/pairfinalHp18.png) | [detail](D:/Projects/.codex-tmp/glass-creator-261216/focusfinalHp18.png) | [phone](D:/Projects/.codex-tmp/glass-creator-261216/qa390Hp18.png) |

Compared the open Vault, Human race, Aelarin preview with Intelligence 11 and one free choice, and unrolled HP with Constitution 9. The centered dialogs retain their gold borders, dark backgrounds, serif type, bronze controls and bottom navigation. The dimmed sheet varies by draft. The real language list shows all 43 groups, the actual source of granted languages, and editable character notes. In this sample the draft had no culture selected.

- Fixed the cramped language descriptions and centered labels by separating the lines, left-aligning the controls and widening the search field.
- Corrected phone cropping for the [race portrait](D:/Projects/.codex-tmp/glass-creator-261216/qa951mobileRace18.png) and [potion](D:/Projects/.codex-tmp/glass-creator-261216/qa951mobileHppixie18.png), aligned the unavailable class icon, and balanced the [tablet race choices](D:/Projects/.codex-tmp/glass-creator-261216/qa951tabletRace18.png) in two rows.
- Minor visual differences remain in the newly illustrated scenes, app icons, type weight and corner details. No blocking visual or interaction issues remain.

### Checks

- Opened both Vault shortcuts and checked the four existing backup controls. Switched among all six races and checked their artwork, dropdown and shortcut state.
- Checked all 43 people filters, language search and empty results, both Add controls, removal, capacity limits and retention of edited notes. Verified [Elf languages on mobile](D:/Projects/.codex-tmp/glass-creator-261216/qa951mobileLangelf18.png).
- Rolled starting hit points, checked the [Elf's two tracks](D:/Projects/.codex-tmp/glass-creator-261216/qa951resultelf18.png) and [Pixie's fixed 1 HP](D:/Projects/.codex-tmp/glass-creator-261216/qa951resultpixie18.png), then returned through Back and Continue. Both kept the original values.
- Checked desktop, tablet and emulated phone layouts down to 320 × 680. The browser flows completed without script errors. All 55 scripts parsed. The installed file matches the tested copy at 104,150,365 bytes. Re-encoding two existing illustrations preserved all visible pixels.

final result: passed

## Identity, Appearance, attributes and age · 17 December 2026

Checked the Creator offline in Chromium at 951 × 909 and 1442 × 909, plus emulated phone layouts at 390 × 844 and 320 × 680. The file in development matches the tested 104,516,679-byte copy. All 55 scripts parsed and the completed test flows had no browser errors.

- [Identity](D:/Projects/.codex-tmp/glass-creator-261216/qa951Identity19.png) puts the Anuran notice beside alignment. The [deity guide](D:/Projects/.codex-tmp/glass-creator-261216/qa390Guide19.png) lists the available patrons. Clerics of Aldrua keep their fixed choice. The guide uses campaign accounts, the supplied account of Sorad’darahm and book references where identified. The records reviewed gave no clear local account for The Gargoyle, Crom or Set.
- [Attribute scores](D:/Projects/.codex-tmp/glass-creator-261216/qa390NoRoll19.png) requires a recorded roll and six valid scores. Entering six numbers alone did not enable Continue. Clearing one after rolling blocked progression again. A simulated older draft beyond this step with no roll reopened at attributes with its notes intact.
- [Appearance](D:/Projects/.codex-tmp/glass-creator-261216/qa951Appearance19.png) and [Identity](D:/Projects/.codex-tmp/glass-creator-261216/qa951Profile19.png) follow the selected gender. Verified both figures for each of six races, plus the mage and [Cleric of Aldrua](D:/Projects/.codex-tmp/glass-creator-261216/qa1442ClericF19.png). Checked 16 distinct default portraits, the Skills profile, custom gender, reroll and an uploaded portrait. Adding 17 images preserved the existing embedded artwork.
- Checked [manual age selection](D:/Projects/.codex-tmp/glass-creator-261216/qa951AgeOpen19.png) and [exact year adjustment](D:/Projects/.codex-tmp/glass-creator-261216/qa390AgeSelect19.png). Changing brackets and rolling again kept the original score base. Tested [Dwarf](D:/Projects/.codex-tmp/glass-creator-261216/qa320Banddwarf19.png) and [Hobbit](D:/Projects/.codex-tmp/glass-creator-261216/qa320Bandhobbit19.png) row taps. A draft switching races restored the original scores and required the existing confirmation before recalculating age.

final result: passed

## Character Slots, company loading, the Bestiary and age artwork · 17 December 2026

Kept [30 centered layout choices](D:/Codex/Handoffs/Character-Glass-Slots-Mockups-261217/index.html) separate from the app. Each of the four Character Slots tabs has five designs. Save / load company and Starting Fighting Style each have five more. Checked all 30 previews at four viewport sizes, including choice numbering and the text prepared for copying.

- Checked the [Character Slots tabs](D:/Projects/.codex-tmp/glass-creator-261216/company21Slots951.png) without the autosave hint. Other windows keep their current hints.
- Checked [Load company](D:/Projects/.codex-tmp/glass-creator-261216/company21Load951.png) from Character tools at 1442 × 909, 951 × 909, 390 × 844 and 320 × 680. Verified the file error, Back, [preview](D:/Projects/.codex-tmp/glass-creator-261216/company21Preview390.png), cancellation of a replacement and loading a separate unregistered draft in a disposable Vault.
- Checked all 239 [Bestiary entries](D:/Projects/.codex-tmp/glass-creator-261216/integratedBasilisk951.png) and 274 variants at 951 × 909 and 390 × 844, plus all 297 alignment references. [View source](D:/Projects/.codex-tmp/glass-creator-261216/integratedSources390.png) uses selectable text and tables with printed page citations. Compared sample passages and tables to the books. Entries with only encounter data keep that data. The separate Chainmail summaries remain labeled. Catalogue statistics and import rules are unchanged.
- Decoded the 240 embedded images and checked [every pair of figures and portraits](D:/Codex/Handoffs/Character-Glass-Slots-Mockups-261217/art.html) against five age bands, three gender choices and eight race or class sets. Checked [Appearance](D:/Projects/.codex-tmp/glass-creator-261216/q390-fig21.png), [Identity](D:/Projects/.codex-tmp/glass-creator-261216/q390-avatar21.png), the profile portrait and priority for uploaded pictures. The Pixie and Orc apparent age setting changes only the art. Pixies remain ageless. The Orc starting roll uses the youngest artwork, with the next set used until middle age.
- Tested [age bracket selection](D:/Projects/.codex-tmp/glass-creator-261216/q390-band21.png), rolling within the same bracket repeatedly, exact years, rolling a starting age and returning from Languages. Checked both endpoints of all 15 selectable ranges. Switching brackets preserved the original scores. Tested all six races in desktop and phone layouts.

Tested offline in Chromium with phone sizes emulated. The 100,825,740-byte standalone file matches the combined test copy. All 55 scripts parsed.

final result: passed

## Recovery, new monsters and youthful artwork · 17 December 2026

- Applied the selected [Recovery 3](D:/Projects/.codex-tmp/glass-creator-261216/reco22Recovery951.png), [Deleted entries 7](D:/Projects/.codex-tmp/glass-creator-261216/reco22Entries390.png), [Deleted character sheets 15](D:/Projects/.codex-tmp/glass-creator-261216/reco22Sheets390.png) and [New monster 16](D:/Projects/.codex-tmp/glass-creator-261216/reco22Monster951.png) layouts. Checked centering and fit in Chromium at 1442 × 909, 951 × 909, 390 × 844 and 320 × 680. Phone sizes were emulated.
- Verified restoring a cleared record and recovering a character as a separate unregistered draft. Checked both monster creation paths and confirmed that a blank monster gets its own sheet.
- Tested Very Young and Young for all three listed genders on [Elves](D:/Projects/.codex-tmp/glass-creator-261216/u22951elf.png) and Pixies. Switching the artwork changed both the figure and profile without changing the recorded age. [Elves](D:/Projects/.codex-tmp/glass-creator-261216/u22951elfAge.png) keep their starting years and optional backgrounds without showing age brackets. [Pixies](D:/Projects/.codex-tmp/glass-creator-261216/u22390pixieAge.png) remain ageless. Old Pixie selections beyond Young resolve to Young. Checked that Orc choices remained intact. The [art viewer](D:/Codex/Handoffs/Character-Glass-Slots-Mockups-261217/art.html) now has 204 images.
- Restored the shared Monsters & Treasure page 3 for Treasure coin references. Bestiary references continue to use transcriptions. The standalone file has 100,737,093 bytes and all 55 scripts parsed.

## Judges Guild bestiary sources and original art

- Checked the offline development build at 1200 × 909 and 390 × 844. Both passes covered 239 monsters and 274 catalogue rows. Checked the source text, captions, tab controls and imported descriptions for the 112 rows in the 96-entry review. All 44 embedded illustrations decoded successfully. Verified keyboard tab switching, tap to enlarge, selection by book and return from View source with the Death Angel entry.
- Of the 81 entries missing individual text, 29 now have complete sourced descriptions. The remaining 19 group passages and 33 encounter-only entries are identified separately. Group material is excluded from sheet descriptions. Earlier game statistics, references and saved records remain intact.
- Verified all 55 scripts, the 22 deity guide choices and aliases, and the embedded book index. The build is 104,546,818 bytes.

final result: passed

## Bestiary portraits, batch 01

- Verified the 239 distinct entry IDs and 274 stat rows against the batch list. The existing Aerial Servant and ten new portraits load in Entry and View source. All 44 published images still decode in Original art.
- Tested 1200 × 909 and 390 × 844. Checked the desktop preview, arrow keys, Home, End, zoom, captions, search and return from View source. No uncaught browser exceptions occurred.
- Verified that the inventory palette and alpha arrays reconstruct exactly. The standalone app is 104,483,102 bytes, leaving 374,498 bytes below the 100 MiB limit. Check the file size again before adding the second batch.

## Bestiary portraits, batch 02

- Checked 23 distinct portraits against the exported images in Entry and View source at 1200 × 909 and 390 × 844. Verified all 239 Bestiary entries, 274 stat rows, 44 published illustrations and 67 displayed source passages. No browser exceptions occurred.
- Compared the Type VI and Rakshasa portraits with their separate Original art tabs and checked credits, zoom, search, keyboard navigation and source variants.
- The app stores repeated inventory dye blocks once. The reconstructed RGB and alpha tables and all 411 icon masks match the previous version. All 55 scripts compiled and the embedded book index passed verification.
- The standalone app is 104,349,399 bytes, leaving 508,201 bytes below 100 MiB. Check the combined size before the next release.

## Inline Bestiary illustrations, batch 03

- Verified 239 entries and 274 stat rows in Entry and View source at 1200 × 909 and 390 × 844. All 35 illustrations match their exported files and share the Aerial Servant layout. Each enlarged and returned to its original size.
- Removed the Portrait tab. Only the 38 entries with published images (48 stat rows) offer Original art. All 44 original images decoded and 67 displayed passages matched. Checked keyboard navigation and credits.
- After adjusting the accessible description and narrow-screen column widths, checked six representative entries at 320, 390, 605, 860 and 1200 pixels. No stat cells overflowed, and no browser exceptions occurred.
- All 55 scripts compiled. The previous artwork and source records remain unchanged. The standalone file is 104,754,600 bytes, leaving 103,000 bytes before the 100 MiB limit. Revisit asset storage before batch 04.

## Inline Bestiary illustrations, batch 04

- Checked all 239 entries and 274 stat rows in Entry and View source at 1200 × 909 and 390 × 844. All 47 illustrations matched the exported images, used the Aerial Servant layout and returned to their original size after enlargement.
- Seven entries in this batch have published artwork. Only the 38 qualifying entries (48 rows) offered Original art in both views. All 44 source images decoded and 67 passages matched. The previous artwork, statistics and sources are unchanged.
- Packed consecutive inventory mask pixels that share a material layer. Reconstructed all 411 masks and compared their bytes and dye tables against batch 03. The change saved 652,701 bytes. All 55 scripts compiled and the embedded book index passed verification.
- The standalone app is 104,625,429 bytes, leaving 232,171 bytes below the 100 MiB limit. Check storage again before adding batch 05.

## Inline Bestiary illustrations, batch 05

- Checked all 239 entries and 274 stat rows in Entry and View source at 1200 × 909 and 390 × 844. All 59 illustrations matched their exports, aligned with the Aerial Servant and returned to their original sizes after enlargement. The 47 earlier images retained their positions.
- None of the twelve travelers and settlement entries have published artwork in the source index. All 38 entries with source art (48 stat rows) offered Original art in both views. All 44 source images and 67 printed passages passed verification.
- Narrow stat columns can now break at a slash in values such as Foot/horse. This leaves the stored movement and source passages unchanged.
- Packed 28 inventory image sheets into printable pairs, saving 1,268,578 bytes before adding the artwork. Verified all 12,383,387 source bytes, the previous format and the 9,823 icons. All 55 scripts compiled and the embedded book index passed. The complete file is 103,830,163 bytes, leaving 1,027,437 bytes below 100 MiB.

## Elf header, spell controls and tooltips

- Tested the Elf header with equal and different class levels and checked a human header at widths of 320, 390, 951 and 1200 pixels. Elf, Fighting-Man and Magic-User occupy three lines.
- Spells Known now lists the spells directly below the level buttons. Tested selecting levels, memorizing a spell, expanding and collapsing memorized slots, the empty state and daily abilities.
- Spells and Elf Magic open in the center at 951 × 909, 390 × 844 and during a resize to 740 × 294. Both scroll and close. Spellbooks retains its original placement. The ten alternative layouts are separate previews.
- Verified a single visible hint on the disabled spell level 2 using pointer and keyboard at desktop and phone sizes. Checked transitions among help text, native titles, clipped fields, attributes, combat and spell information, including restoration of existing accessible descriptions and titles.

## Inline Bestiary illustrations, batch 06

- Added 12 portraits for goblins’ kin and giants. Tested 239 entries and 274 stat rows on desktop and phone, including Entry and View source. All 71 portraits matched their exports, used the Aerial Servant layout and enlarged and restored correctly. The previous 59 retained their positions.
- Lizard Men and Titans have Original art in both variants. The other ten entries in this batch have no tab strip. The index still contains 44 published plates for 38 entries and 48 stat rows. The embedded Bestiary text, statistics and published artwork are unchanged.
- All 55 scripts compiled. The source index verified 3,760 magic items and 2,675 spells across 61 books. The standalone file is 104,401,157 bytes, leaving 456,443 bytes below 100 MiB. Check size before adding batch 07.

## Starting languages and help text

- Tested a Human Fighting-Man with INT 14 at 951 × 909 and 390 × 844. Law offered 30 matching divisional choices. The draft could advance with zero choices or four, and a fifth addition was blocked. Switching to Jurai and Chaos offered 86 matching options and granted Juranese plus Anuran. Stale choices remained removable and blocked Continue until corrected. Good alone offered no division. Notes survived navigation and the close control stayed clear of the scrolling filters.
- Checked 300 race, class, alignment and Intelligence cases and 13,380 individual add attempts. Only Humans could choose divisions. Checked Elf, Dwarf and Orc lists, Gnomish, racial grants, the Orc exception for both classes, duplicate grants, partial study and reduced capacity. Existing characters and the later study process were left alone.
- Tested the red culture warning at widths 320, 390 and 951, including typing, changing listed cultures and rerolling. Anuran and blank fields hid it.
- On desktop and phone each of nine unavailable spell levels had one hint with no competing native title. Checked keyboard focus, Escape, blur and dynamically added parent titles. The two known spells stayed visible without a second Known heading when toggling Spells Memorized.
- Fighting Style options 11–15 remain separate interactive previews. Verified eligible and ineligible states on desktop and phone.

## Bestiary illustrations, batch 07

- Added 12 illustrations for Folk of wood and water, including the werewolf form of Lycanthropes. Both Nixie records use one portrait.
- Checked 239 entries and 274 stat rows in Entry and View source at 1200 × 909 and 390 × 844. All 83 illustrations matched their exports and the Aerial Servant layout, enlarged and restored. All 71 prior placements were unchanged. Checked the 12 new names, three aliases, 13 stat rows and all published art. Only Hobbits and Leprechauns in this group have Original art.
- Packed the 77 core book scans losslessly, reducing the file by 2,101,335 bytes. Verified the original 20,491,952 WebP bytes, source metadata, two Treasure page overrides, offline first access, caching, page viewer and zoom. All 55 inline scripts compiled. The embedded book check verified 3,760 items and 2,675 spells from 61 books. The standalone app is 102,786,329 bytes, leaving 2,071,271 bytes below 100 MiB.

## Centered Spells and Elf Magic windows

- Applied Spells 5 (Astral dial) under Powers → Spells Known → Manage. The first Continue reviews a selection. The second prepares it or spends a daily use. Settings opens the previous advanced controls.
- Applied Elf Magic 10 (Picture ribbon). Verified the 58 Druid illustrations, keyboard selection, wraparound, eligibility, separate Elf XP tracks, learning, use, trance and the original spell reader.
- Combined build checks covered 951, 390 and 320 pixel widths and 740 × 294 landscape, empty and full slots, a single Pixie daily use, the Cleric list and no change on Back or close. Repeated the character creation language checks.
- The separate layout review opens with Fighting Style 11–15. Optional older concepts have distinct numbers in this review. Registration 16–20, DM restrictions 21–25, Legacy Boon 26–30, Lifecycle 31–35, company 36–40, and Bestiary browser 41–45. Tested navigation, centered previews and copied selection numbers on desktop and phone.

## Bestiary illustrations, batch 08

- Added the twelve steeds and winged beasts, from Heavy Horses through Shedu. All 83 preceding portraits are unchanged. The Bestiary keeps its current layout. None of the new entries has a published plate.
- Checked all 239 entries and 274 stat rows in Entry and View source at 1200 × 909 and 390 × 844. Verified 95 portraits, 67 source passages and 44 plates. The Original art tab appears for the 38 illustrated source entries. Checked the alignment text on the three horse entries and Mules at narrow widths.
- Compiled all 55 inline scripts. The embedded book check verified 3,760 magic items and 2,675 spells from 61 books. The complete standalone app is 103,301,759 bytes, leaving 1,555,841 bytes below 100 MiB.

## Fighting Style, skill tabs and spellbooks

- Applied Fighting Style 11 (Quick answer). Verified the centered dialog for a Magic-User with no grant and a Fighting-Man choosing between two rolled options. Checked the selected state, continued creation and phone sizing.
- Replaced collapsible skill headings with tabs. Checked keyboard and pointer navigation, narrow screens, language controls and Thief Skills setup.
- Cross-checked the spellbooks list against inventory. Verified split locations and carried weight, individual moves, explicit moves for linked sets, entrusted and missing sets, separate manual items and the Elf trance rule.
- Removed the generic save banner. Verified left alignment of the spell selector and its options at 951 and 390 pixels.
- The separate review contains five centered designs each for Background (46–50), Water (51–55) and Edit Starting Spells (56–60). Checked all 15 designs at three widths before and after interaction.

## Hosted images and offline download

- The initial single-file build above is the migration reference. Its SHA-256 is a72478663d06410ed8d807e9601e3cb4484a338dfe2895e5d80d9654745f3eb4.
- Split out 1,051 distinct images, including 95 Bestiary portraits, 44 original plates, 159 reference scans and 28 inventory sheets. Each asset name includes a content hash. The two small scenes and icons in the separate psionics frame stay embedded.
- Checked all 1,053 asset references against 33 packs, reconstructed the original before applying the shared download and inventory-path changes, and compiled all 55 inline scripts in the hosted build.
- The release generates a 14,285,836-byte entry page and a 103,302,397-byte offline page. The download is built from repository data alone. Downloading the app does not export the active character or Vault.

## Composite beasts and artwork integrity, batch 09

- Added 12 illustrations, bringing the Bestiary to 107 illustrated entries. The 132 remaining entries are assigned to batches 10–20. All 239 unique IDs agree with the checklist. No source plates or stat rows changed.
- Verified the 12 PNG master sizes against the Git tree, computed their SHA-256 values from the stored files and included the full paintings in the downloadable archive. Wide silhouettes use black padding in the portrait frame.
- Corrected 55 checksum fields and their matching asset paths in 17 packs after the release check caught an incorrect digest. The existing image bytes are unchanged.
- The hosted HTML is 14,287,857 bytes, with 1,065 references to 1,063 distinct image files. All 55 inline application scripts compiled.
- Before publication the workflow checks all master hashes, builds the gallery, decodes every Bestiary portrait in Chromium over HTTP and from an isolated local file, checks the 12 new dimensions, and counts the entries, stat rows and published-art tabs.

## Selected windows, scroll inventory and batch 10

- Background 49 keeps the three steps together and preserves work between steps. Water 54 puts the source first. Edit Starting Spells 59 pairs the spell portrait with its picker and records. Checked the centered windows at desktop and phone widths, including navigation and saving.
- Tested separate scrolls in a temporary browser profile. A new two-spell scroll held Fireball and Magic Missile. A found priest scroll held seven copies of Cure Light Wounds. A third scroll kept the earlier spell after a failed custom inscription. Cancel preserved the first scroll, and using and saving one spell left the other spell intact. All three records survived reload.
- Checked the published seven-spell item, level filters, full lists at 390 pixels and the add menu and spell editor at 320 pixels. The release check rejects spent-slot reuse, an eighth-level priest spell, seven spells on a new inscription and writing after failure.
- Added 12 PNG masters for Serpents and hunters. There are now 119 illustrated entries and 120 remaining. The hosted HTML has 1,077 references to 1,075 distinct assets. All 55 inline application scripts compiled. The build checks the portrait mapping and the dimensions of batches 09 and 10 in both editions.

## Spellbooks, memorization and daily needs

- Learned Read Languages, Read Magic, Fireball and Invisibility on a temporary Magic-User. The character inventory showed four separate stacks and seven volumes. Fireball occupied one row labeled Vol I–III with quantity 3 and total weight 120 Wt. Returning to Inventory after reload produced the same rows. Moving the linked set changed its recorded location. A pending set added no carried weight.
- Made a four-volume book and a Fireball scroll in Powers → Spellbooks. Both remained under Needs placement after reload. Canceling an additional book left the six existing records unchanged. The new scroll opened for editing from Spellbooks on a 390-pixel screen.
- Verified the centered prepared-spell dialog at 951 × 909 and checked that hovering the starting spell name after changing the record produced no spell preview. The separate interactive gallery offers choices 61 through 65.
- Clicking a known spell twice displayed the description without preparing a copy. Tested mouse drops onto the panel, a free slot, the description, and a mismatched level. The mismatched level preserved the slot list. Tested keyboard activation, custom description text and narrow layouts.
- Water sits below Culture Group. Confirmed the 2, 4, 6 and 8 qt requirements and one daily ration, including save and cancel. Checked the placement from 320 through 1200 pixels.

## Inline memorized spells and overlapping skill tabs (development draft)

- On a temporary Magic-User, prepared two copies of Read Languages. Clicking the second name displayed the description in the sheet and left both copies ready. Cast on the second copy spent only that copy. Remove on the first kept the spell known. The second copy stayed expended after reload.
- Selected a preparation in Settings with its level collapsed on the Powers tab. The sheet expanded the level and displayed the spell inline. No spell action dialog opened.
- Dragged a spell into an open slot, moved it to another slot, then dragged it back to Spells Known. Checked keyboard selection and casting. Checked the memorized rows for horizontal overflow at 320, 390, 721 and 951 pixels.
- Selected each of the five skill tabs at 320, 390 and 951 pixels. Hit testing near the bottom of each overlap returned the selected tab. Checked arrow keys, Home and End. The tabs form two rows on phones.

## Casting and spellbooks

- Replaced the draft row controls with a Cast toggle next to Rest. Tested two identical prepared spells. Only ready slots glow. Casting spent the selected copy and ended casting mode. Escape and Cancel cast left the slots unchanged. Right-click did nothing. An ordinary click cleared an unspent copy without removing the known spell. Spent copies remained spent after reload.
- Checked that the Settings shortcut focuses the slot without casting or clearing it. Exercised keyboard controls and recovery. Checked the selected skill tab above both adjacent tabs at 320, 390 and 951 pixels.
- Used the spell catalogue in Add spellbook to select Fireball and populate its title and level. Tested manual titles, an unlevelled spell and a level 12 spell. New physical books start unassigned and do not teach spells.
- Checked the placement of the Recovery, Spellbooks, Add spellbook and Spells dialogs. Checked all twenty [spell window previews](https://chase0351.github.io/Character-Glass/spell-windows.html#66) for centering and overflow at 951×909, 390×844, 320×608, 780×360 and 1366×768. Previews 66–70 show recovery, 71–75 spellbooks, 76–80 book creation and 81–85 spell settings. They use demonstration data only.

## Advancement, encounter checks and selected spell windows

- Selected windows 66, 72, 77 and 84 replace the previous recovery, shelf, add book and spell settings layouts. Tested opening and cancelling recovery, restoring charges, Settings navigation and saving, book selection and placement, catalogue entry and manual titles, and adding a scroll. The generic body location could not place a book without a body slot. Carry in arms now checks hand availability.
- Centered Experience. Checked 11 character profiles, including wounded characters, a Pixie with a Constitution bonus, an Elf with two HP pools, a Cleric and an Expert. Each new class level gains 1 HP plus the Constitution modifier, minimum 1. The Elf's displayed total still averages both pools. A missing starting HP total stays pending. Recorded gains survive reload and are reused on drain and regain. Checked direct awards, session reserve and cache redemption.
- Ordinary Magic-Users receive a learning reminder. Pixies can choose one eligible spell for each unclaimed advancement. A selection survived reload and could not be taken twice.
- Skills uses the character creator’s language picker. Checked all 223 catalogue entries, filtering, custom languages, saved notes and fluency, and creation limits. Verified all four paired outcomes for Avoid Surprise on a temporary sheet. The two rolls cover a chance encounter between unaware groups. Detect Ambush retains its own controls.
- Added [15 interactive previews](https://chase0351.github.io/Character-Glass/spell-windows-2.html#86). Experience 86–90, spell settings 91–95 and spellbooks 96–100 use isolated examples. Checked centering and horizontal fit at 951×909, 390×844, 320×608, 780×360 and 1366×768.
- Batch 11 brings the Bestiary to 131 illustrated entries. Desktop and phone layout tests used substitute images for the 36 most recent portraits. The release build verifies the actual master checksums, image dimensions and loading in the hosted and offline editions.

## Psionics 110

[Selected design](gallery/psionics/110.png) · [Desktop capture](D:/Codex/Handoffs/Character-Glass-Book-Spells-25/Psionics-110.png) · [Phone capture](D:/Codex/Handoffs/Character-Glass-Book-Spells-25/Psionics-110-phone.png)

Compared the 1536 × 1024 reference with a 1536 × 1024 Chromium screenshot at one pixel per CSS pixel. Mind Thrust was selected in a disposable Vault with all four example disciplines, attack at 18/24 and defense at 12/20. The dialog measured 1392 × 884 and centered within one pixel. The mockup measures approximately 1390 × 886. No density correction was needed.

- The first pass inherited the 928 px dialog width cap and filled the available height. The corner image also extended beyond its intended bounds. The window now sizes to its contents, uses the selected width and confines each ornament to its own corner. The second pass corrected the select width and restored a visible arrow. The final pass corrected the empty illustrated state and let four rows fit on a 390 × 844 screen.
- Compared the header, resource strip, selected row, illustration and action buttons at full resolution. The gold insignia, portraits and Mind Thrust painting use the selected design's artwork. The 499 px list and 817 px detail pane align with the two panels in the reference. Cream Georgia text on dark blue with gold rules keeps the labels legible. The illustrated header, title weight and row spacing match the reference closely. The browser draws standard controls. Mastery accepts named ranks as well as numbers. Powers without dedicated illustrations share one of four themes.
- Checked centering and horizontal fit at 1058 × 694, 390 × 844 and 320 × 608. Phones stack the panels. Short windows and long forms allow scrolling. Checked hover, keyboard focus, the disabled Use action, direct opening from a discipline row, adding, editing, removing, unknown costs, spending and recovery. No runtime exceptions were reported. The empty state supports first entry without giving the character example powers.
- Both the hosted build and the single-file download passed the browser checks for selecting a discipline, charging the correct pool, capping recovery and keeping the inline tracker mounted.

No outstanding blocking findings.

final result: passed

## Psionic Powers tabs and layouts 111–115

- Compared the gold tab strip with Skills at 1058 × 694. The six tabs remain accessible with the roster hidden. Combat modes and the reference matrix are under Abilities. Selecting Use on a mode opens Combat.
- Verified the inline panels at 1058 × 694, 390 × 844 and 320 × 608. A recovery value of 4.5 hours survived tab changes. Checked Home, End, left and right keyboard navigation, the Level up shortcut, Back to ledger and leaving and returning to Powers.
- Started a disposable encounter. Checked that the matrix and the bottom of the encounter remain reachable on short screens, then switched to Abilities and returned to the active encounter.
- The web and offline builds passed the browser checks. All six tab icons decoded in the offline file. The numbered gallery supports enlargement and loops from 115 back to 111.

The full window designs are previews pending selection.

## Psionic Powers 112

Compared the selected layout in `gallery/psionic-powers/112.png` with the centered tracker in the offline build. The reference and capture are both 1547 × 1017 pixels, at a browser viewport of 1547 × 1017 CSS pixels and DPR 1. Captures are in `D:/Projects/.codex-tmp/glass-spell-picker25/`.

- `offline112at1547.png` shows Ilyra Voss at level 5 with psychic potential 37, strength 68/106, 38 spent and attack and defense at 34/53. The rendered frame is 1380 × 845 at (84, 86), within five pixels of the reference dimensions. The character picker, dial, recovery form and bottom tabs fit without scrolling.
- Fixed two first-pass issues in `astroFirst.png`. Both pools now display half the remaining strength and the recovery controls stay on screen. The next comparison in `match112at1547.png` revealed wrapped activity and hours labels. These now stay on one line.
- Checked centering and width at 1058 × 694, 390 × 844 and 320 × 608. `offline112at320.png` shows stacked recovery fields and two rows of tabs. The narrow inline panel can scroll vertically, keeping the tabs available.
- Adjusted strength, then recorded an hour of walking. The meter rose from 68 to 74, with 37 in each pool. A notification inherited a bottom offset and obscured the dial. Verified the corrected compact message in `recovery112.png`.
- Opened the character menu and Manage, then used Escape to return. Changed tabs and closed the centered view during a test encounter. The same encounter remained available inline. Checked all six tabs, input retention and the centered dialog in both web and offline builds.

The working version uses the character's actual portrait, existing Skills-style icons and new dial artwork. The artwork, lettering and decorative borders vary slightly from the mockup. No blocking differences remain.

final result: passed

## Psionic Powers tabs 117, 125, 129, 132 and 139

Compared the five selected gallery images with the centered tracker at 1546 × 1017 and the Journal at 1536 × 1024. Also checked the working controls at 1058 × 694 and narrow screens down to 320 × 608. The same tracker stays mounted between the inline and expanded views.

- Abilities 117 uses three shared illustrations for related powers. Checked the arch layout with three known abilities, the mode disclosure, the editor and use dialog. Tightened the narrow layout after measuring two pixels of overflow. The final 320 pixel view in `smallcards5147.png` has no horizontal overflow.
- Level up 125 shows the actual rate and the recorded and next chances. At potential 37 the level 5 and 6 checks showed 30% and 36%. A manual roll of 99 led to the review step with no new ability. Checked the first level action on a linked character at potential 55 in `levelOne5149.png`.
- Combat 129 shows both strength pools and the selected pairing in `declared5146.png`. Tested Initiative, Matrix and Encounter tools. Blast against Mind Blank at 93 strength dealt 13 damage using the existing rules. Checked the attack and defense costs, improved the field hints and fitted all five defense columns on a phone in `matrixXS5146.png`.
- Monsters 132 opens to the Lich when there is no saved creature. Qualification remains optional. Verified images and citations on all 23 profiles. Generated Vesper and checked the roster and detail view. The open book is shown in `book5148.png` and the stacked view in `bookXS5148.png`.
- Journal 139 groups activity by local date. Moved the text below the ink bottle after the initial check. Verified the writing area in `quill5146.png` and `j5146-320.png`. Tested Cancel, blank input, saved text with special characters and separate drafts for two characters during the session.

The illustrations, typography and borders differ slightly from the previews. The combat table retains the existing rules and ordering. The web and self-contained builds passed the release checks with 1,209 assets.

final result: passed

## Psionic Powers and Telekinesis 141–145

- Checked the top tabs, character settings and Guide. The Guide lists each tab and distinguishes custom sheet pools from the tracker's strength. Choosing a mode opens Combat. A separate example character remains available in Settings.
- At 1058 × 694, the initiative help is now readable and the active exchange fits with the turn controls visible. Measured zero overflow in the test matrix after a Psionic Blast against Mental Barrier at 390 × 844, 768 × 910, 1058 × 694 and 1442 × 909. Longer expanded rules and history remain accessible. See `matrix390-5159.png` and `offlineCombat5161.png` in the local review folder.
- All 37 ability illustrations decoded. Learned Telekinesis and opened its use dialog in both builds. Verified that a saved exchange opens from Encounter tools in the offline file.
- Checked previews 141 through 145 at 1058 × 694. Each dialog was centered with zero content overflow. Turn changes updated the point cost. The preview gallery is separate from the working sheet.

final result: passed

## Telekinesis 144

The compact dialog uses the current tracker strength to set the duration range. Its two class entries share the same cost, weight limit calculation and journal logic. I checked the centered layout at widths of 320, 390, 700, 850 and 1058 pixels. The rules and note sections expand in place. The desktop capture is `strip1058-5174.png` and the narrow capture is `strip320-5174.png` in the D: review folder.

Checked the slider, number field, step buttons, presets, overspending, fractional turns and all three dismissal paths. A six-turn use spent 18 strength and saved one journal entry with the note. Reopening adjusted the maximum duration. Other powers retained the existing editor.

final result: passed

## Psionic tabs and combat modes

The Astral set (146–152) appears on the seven tabs. The separate symbol picker covers 146–166 and allows mixing individual symbols. Guide and the settings gear are gone. Character management, import and export are available under Strength → Characters & backups.

The web and offline release checks passed, including keyboard navigation and draft retention. The matrix stays visible and Use opens Combat. With all ten modes displayed in a disposable offline test, each card had a distinct 392 × 392 illustration. No cards overflowed at widths of 320, 768 or 1058 pixels. Desktop and phone captures include `offlineModes5184.png` and `small5184.png` in the local review folder.

At 1058 × 694 the staged Psychic Potential table measured 474 pixels across, half the content width. It opened and closed on click. At 390 × 844 the expanded table used 318 pixels and fit both columns. See `rates5182.png` and `narrowrates5182.png`.

final result: passed

## Powers scrolling and spell access

At 1058 × 694, an upward wheel motion inside the original embedded tracker left the outer Powers panel at its maximum scroll position. Reopening Powers also kept the tracker in front. With the fix, both return to the spell books. Selecting Combat explicitly brings the duel into view while keeping the spell shortcuts available.

In a disposable offline Magic-User sheet, Charm Person and Shield appeared in Spells Known. Shield also appeared in Spells Memorized with one ready slot. At the bottom of Powers the spell shortcuts and Magic Abilities stayed visible above the 392-pixel psionic panel. Both shortcuts, reselecting Powers and switching tabs worked. The recovery draft survived. On a phone, jumping to the memorized book left Cast and Rest visible.

Checked the live combat matrix after an exchange at 390 × 844, 768 × 910, 1058 × 694 and 1442 × 909. The matrix and segment controls fit without horizontal or vertical overflow in the tracker at all four sizes. Captures include `topSpells5194.png`, `powersWithSpells5194.png` and `duelSm5193.png` in the local review folder. The full web and offline checks passed on rerun.

final result: passed

## Combined psionic combat and Level up choices 167–171

The embedded panel has six tabs. Combat groups the exchange, attack and defense modes and the matrix lookup. Mode counts show known modes and open slots. The Strength tab ends after recovery. The Powers tab uses +Power.

At 1058 × 694 a disposable character used Telekinesis training to earn another attack slot. The badge showed “1 known · 1 open”. A Psionic Blast against Mental Barrier left the full live exchange and segment rail visible with the spell shortcuts above. The lookup changed immediately between Matrix A, Special and B. The selected Matrix A survived Next round and End encounter. Keyboard focus and pointer hover opened explanations for failed saves. Matrix A fit at widths of 320, 390, and 768 pixels. Captures in the local review folder include `duel5201.png`, `hover5198.png` and `finalTip5201.png`.

The separate Level-Up.html gallery shows five centered designs, numbered 167–171, for a staged level 5 check at 30%. Checked navigation and sizing at desktop and phone widths. The app still uses the existing Level up design pending selection.

The hosted and single-file builds passed the browser checks on rerun. Some earlier headless runs returned the hosted DOM before the probe supplied a result.

final result: passed

## Level up 167 · Orbit

The selected layout opens in the sheet viewport when a psionic level check begins. The existing level picker and subsequent awards stay in the tracker. Closing the dialog keeps the pending check. Resuming during the session restores an entered roll. Discard uses the existing confirmation. The gain table expands in place with compact odds and the current bracket highlighted.

Hosted and offline browser checks passed, including validation of d100 input, closing, resuming and resolving a threshold roll. At 1058 × 694 the dialog centered at (529, 347) and measured 458 × 657 pixels. With rates expanded it measured 458 × 636 pixels. Both fit without scrolling. Checked narrow screens at 320 and 390 pixels. In disposable ledgers a 30 succeeded at 30%, a 31 missed, a blank field rolled in the app and a capped chance required no die. An external ledger update closed an outdated dialog. See `orbitFinal5204.png`, `orbitTable5204.png` and `phoneFinal5204.png` in the local review folder.

final result: passed

## Psionic Powers and combat · Level up previews 172–176

The spell preview keeps its illustration, statistics and source. The 473 × 294 desktop card uses a quarter of the previous area and leaves the original spell index in the full reader. The preview uses the available width on phones. The Powers tab keeps both spell shortcuts. Strength and recovery now lead the five-tab tracker. Wheel, touch and keyboard scrolling remain available without visible tracks.

The embedded tracker follows the vault and character IDs and reflects sheet renames. A new sheet asks for Psychic Potential. Existing standalone records and the separate manual pools in the + Psionic Power editor retain their data. Combat puts the linked character and opponent above the mode cards and situation choices. The opponent links to Monsters. An incompatible matrix is labeled as a preview and leaves the current exchange intact. Encounter records and reminders are in Journal.

At 1058 × 694 a live Matrix B exchange with one attack and one defense mode fit in the tracker without scrolling. Checked the three situations, opponent setup and editing, a saved encounter, character setup and renaming, and Matrix A at 390 × 844. The local review folder contains `shield5210.png`, `live5210.png` and `phoneA5210.png`. The five centered Resume level up prototypes are separate from the Orbit 167 roll dialog. Both distributions passed the browser checks.

final result: passed

## Resume level up 174 · The threshold

The centered dialog opens for a pending ability check. It shows up to five levels ending with the pending level, the character’s Psychic Potential, the calculation and the chance capped at 100%. Resume returns to Orbit 167 and restores a roll entered during the same session. Discard still requires confirmation.

Both local distributions passed the browser checks. In the offline file, the dialog centered at (529, 347) in a 1058 × 694 viewport and fit with the gain table open. It also fit at 390 × 844 and 320 × 640. A roll of 30 survived closing the dialog and switching to Journal and back, then succeeded against 30%. Checked the 100% case at level 11, the current gain bracket, and both canceling and confirming Discard in a separate test. See `resume5215.png`, `phoneTable5215.png` and `capTable5214.png` in the local review folder.

final result: passed

## Creator psionics, saved drafts and Psychic Potential layouts 177–181

Human race selection explains eligibility before class selection. The Glass race buttons and portrait arrows share a hidden value. The new check follows Attribute scores and precedes Appearance. It reads the unmodified scores, offers a voluntary percentile test, and records Psychic Potential separately. The finished sheet supplies the initial value for its linked tracker. See Eldritch Wizardry, pp. 1–4.

Checked scores of 14 and 15, an ineligible dwarf, declining the test, rolling in the app, rejecting 101, retaining a failed 90 after reopening, a successful 91 and a second roll of 00. At 1058 × 694, a Magic-User completed the full offline flow with 100 potential and 200 strength. The tracker showed one matching record without granting powers or modes. Checked the new dialog at 390 × 844. The local review folder contains `test5227.png`, `ok5227.png`, `link5227.png` and `mob5224.png`.

The draft manager toggles selection, confirms the count and moves selected drafts into the existing recovery archive. Tested canceling, then archiving two of three test drafts including the active one. Both original sheets and the unselected draft remained. The unselected draft resumed. See `trash5225.png` and `sure5225.png`.

Both local distributions passed the browser checks. The five Set Psychic Potential designs are separate choices in the handoff gallery. Verified all five images, numbered links and navigation wraparound. The custom Ninja class is pending its original rules.

final result: passed for implemented changes

## Set Psychic Potential 178 and Ninja creation

Layout 178 uses the main window for centering. The arch and orbit are decorative. The character, input, options and buttons are live controls. The tracker still checks that the same character is selected at save time.

Checked at 1058 × 694 and 390 × 844. Blank input needs Force Qualification. The editor rejected zero, a fraction and 101. Escape and Cancel left the sheet unlinked. A manual 37 with the Helm gave 114 total strength. An offline blank forced roll created one matching ledger record.

The Human class list now includes Ninja. Checked the Black Lotus example with Jest, Safe Fall, Faction Knowledge and Slide Along Rope, then repeated the training step and checked that only one free Tonfa was in Inventory. Completed a level 1 NPC with the Jurai language, manual age, starting gold and clan details on Skills → Feats. Checked that Shijima sets Yama on mobile and that changing to Magic-User clears the clan. In a separate level 2 test, Telekinesis appeared on Powers with 3 effective PSPs for each use. These feats do not grant attack or defense modes.

The existing catalogue calls Jurai “Juranese”. The creator uses the Human age bands because the class chart gives no starting-age dice. Clan duties and situational feat effects are resolved by the referee. The local verification folder includes final178-5237.png, ntrain5236.png, nfinal5236.png and nphone5237.png.

## Awaken, Record and combat modes

The header toggles both the tracker and its summary. Awaken reopens it and checks only the linked sheet. Unfinished qualification rolls survive a ledger reload. Manual Set Psychic Potential and the normal Level up tab remain available. The two paths share the existing advancement rules. The review describes class costs for the referee to apply.

Checked a 90 on qualification, a 93 followed by 90 potential, and a 7 against a 6% level check. Resuming led to the saved outcome. Checked both outcomes of the bonus roll, Psionic Blast, Record and a completed level. The illustrated guide walks through learning Invisibility. Clicking the mode portrait opened a choice of attacks. Choosing Mind Thrust updated the matrix preview without spending points. Checked Matrix A and Special with the matching violet and gold styles.

The separate Learn ability and Use Invisibility galleries contain interactive layout choices 182–191. Checked all ten at 1058 × 694 and 390 × 844. Their controls simulate a choice without changing a character.

Both local web and offline browser checks passed.

Verification passed.

## Learn ability 186 and Use Invisibility 190

The illustrated deck serves Powers, Awaken and Level up. A guided draw uses the staged level, class and eligible powers. Pausing keeps the previous rolls. Entering a known potential from Awaken continues to the level check. Finishing a paused check after the sheet advances offers the new sheet level.

Checked both dialogs at 1058 × 694 and 390 × 844. The check for a Fighting-Man went from qualification 93 to potential 90, then a successful gain, Invisibility and Psionic Blast. Canceling a two-turn use left 194 points. Confirming cost 4 points and recorded the note once. Also checked a missed first level, changing to level 2, resuming from Level up, and returning to Awaken for the bonus roll.

Both packaged browser checks passed, including the new deck, duration, cancellation and spending checks.
