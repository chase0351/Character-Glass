# Character Glass monster art plan

Every Bestiary entry has one illustration beside its statistics, using the Aerial Servant as the layout reference. The 239 entries cover 274 stat rows. Aliases and variants share the entry’s illustration. Generated interpretations stay separate from the illustrated pages of the source books.

## Progress

| Work | Entries | Result |
| --- | ---: | --- |
| Existing reference and batches 01–02 | 23 | Retained the Aerial Servant and the first 22 illustrations |
| First chunk of the layout update, batch 03 | 12 | Added undead and unseen beings and applied the display rules to every entry |
| Batch 04 | 12 | Added constructs and animated matter |
| Batch 05 | 12 | Added travelers and settlements |
| Batch 06 | 12 | Added goblins’ kin and giants |
| Batch 07 | 12 | Added folk of wood and water |
| Batch 08 | 12 | Added steeds and winged beasts |
| Batch 09 | 12 | Added composite beasts |
| Batch 10 | 12 | Added serpents and hunters |
| Batch 11 | 12 | Added strange forms and rare names |
| Batch 12 | 12 | Added oozes, fungi and ambushers |
| Batch 13 | 12 | Added insects and burrowers |
| Batch 14 | 12 | Added river life and undersea folk |
| Batch 15 | 12 | Added marine giants |
| Batch 16 | 12 | Added Sharks I |
| Batch 17 | 12 | Added Sharks II and rays |
| Batch 18 | 12 | Added eels and unusual aquatic forms |
| Batch 19 | 12 | Added freshwater and open-water fish |
| Batch 20 | 12 | Added specialized fish |

All 239 Bestiary entries have a portrait. Of those, 38 also have published illustrations in the Original art tab. All 274 stat rows use their entry’s portrait.

## Layout and source rules

- Place the illustration to the right of the statistics on both desktop and phone. Use one shared layout for all entries, including Aerial Servants. A click, tap or keyboard activation enlarges the image in place and a second activation restores it.
- Keep the Portrait tab out of both the Bestiary entry and the source viewer. Show Entry and Original art, or Sources and Original art, only when an illustrated source has a verified illustration. Preserve the artist, book and page for each plate.
- If no original exists, show the entry or sources directly. Never present a generated image as a published original.

## Maintaining the illustration collection

1. Check each entry’s source text, aliases, variants and published illustrations. Pick one representative form when an entry covers several. Keep campaign events, characters and identifying possessions out of the art.
2. Create one complete subject on black in a 3∶4 frame with a warm key light and cool edges. Compare the twelve silhouettes together at thumbnail size. Inspect anatomy, scale, contrast and edges at full resolution.
3. Save each PNG as `artwork/monsters-NN/entry-id.png`. Record the caption and alt text in the illustration map and the master path, length and SHA-256 in `artwork/monsters-NN.json`. Follow batch 09. The first 16 digits of the master checksum identify the AVIF in the asset path. Leave original plates and source passages unchanged.
4. Create `gallery/monster-art-NN.html`. Run `python -B scripts/build_artwork.py _site` with FFmpeg installed. The build creates 540 × 720 AVIFs with black padding for wide paintings, a gallery and an archive of the masters. Check both the hosted page and the offline download.
5. Test all 274 stat rows on desktop and phone. Match the Aerial Servant layout, check the image enlargement and keyboard behavior, and verify that the Original art tab appears exactly where published illustrations exist.
6. Update the checklist, gallery and downloadable master archive. Confirm the 239 entry IDs are unique, each has a distinct portrait and the 38 entries with published illustrations still show them separately.

The first batch uses a red dragon and a crowned spirit for general entries. In batch 02 a single Type VI demon covers both source rows for Demon Type VI / Balrogs, and the Rakshasa appears in tiger form. In batch 03 a drowned mariner represents a Spectre, while dust and leaves reveal the shape of an Invisible Stalker. In batch 04 a basalt guardian represents Golems and a water elemental represents Elementals. Batch 05 uses a traveler with a pack for Men, a mounted steppe archer for Nomads and a woodland archer for Elves. Batch 06 depicts the early gnome and troll version of the Gnoll and uses a hill giant for Giants. Batch 07 uses a werewolf for Lycanthropes. The Su-Monster hangs from a branch by its hind feet, and a single Nixie represents both records. Batch 08 shows a dapple-gray saddle horse for Medium Horses and a single winged bull for Shedu. Batch 09 uses the five-headed form for Hydras. In batch 10, the Spirit Naga has a human face, the Minotaur Lizard has long rending claws, and the Stirge follows Greyhawk’s feathered description. Batch 11 shows the four-legged black form of the Intellect Devourer from Eldritch Wizardry. An aura makes the invisible Cerebral Parasites visible. The short Judges Guild tables do not establish anatomy for Cecrops, Ea or the Denebian Slime Devil. Their portraits are interpretations using a serpent king, a Mesopotamian water deity and a webbed marsh creature. The Masher combines the coral diet in Blackmoor with the spines described in the AD&D Monster Manual. These are visual interpretations.

## Batches

### Batch 01 · First collection

Compare gold feathers, translucent jelly, vapor, wet foliage and scales against the Aerial Servant. Check each at thumbnail size and at full resolution.

- [x] Death Angels (`death-angels`)
- [x] Goblins (`goblins`)
- [x] Dragons (`dragons`)
- [x] Gelatinous Cubes (`gelatinous-cubes`)
- [x] Great Hammerhead (`great-hammerhead`)
- [x] Shambling Mounds (`shambling-mounds`)
- [x] Giant Wasps (`giant-wasps`)
- [x] Ghosts (`ghosts`)
- [x] Draft Horses (`draft-horses`)
- [x] Ropers (`ropers`)

### Batch 02 · Demons and genies

Start with Types I–VI in a single comparison sheet. Check limbs, wings, horns and posture against the relevant text. Then paint the two named demons, the succubus, the djinn, the efreet and the rakshasa.

- [x] Demogorgon (`demogorgon`)
- [x] Demon Type I (`demon-type-i`)
- [x] Demon Type II (`demon-type-ii`)
- [x] Demon Type III (`demon-type-iii`)
- [x] Demon Type IV (`demon-type-iv`)
- [x] Demon Type V (`demon-type-v`)
- [x] Demon Type VI / Balrogs (`demon-type-vi-balrogs`)
- [x] Orcus (`orcus`)
- [x] Succubi (`succubi`)
- [x] Djinn (`djinn`)
- [x] Efreet (`efreet`)
- [x] Rakshasa (`rakshasa`)

### Batch 03 · Undead and unseen beings

Give each a different outline and density. Show invisibility through its effect on dust, fabric, or light. Avoid interchangeable hooded figures.

- [x] Ghouls (`ghouls`)
- [x] Liches (`liches`)
- [x] Mummies (`mummies`)
- [x] Shadows (`shadows`)
- [x] Skeletons (`skeletons`)
- [x] Spectres (`spectres`)
- [x] Vampires (`vampires`)
- [x] Wights (`wights`)
- [x] Wraiths (`wraiths`)
- [x] Zombies (`zombies`)
- [x] Will-o’-Wisps (`will-o-wisps`)
- [x] Invisible Stalkers (`invisible-stalkers`)

### Batch 04 · Constructs and animated matter

Separate carved stone, fired clay, cast iron, flesh, bark, and wind through texture and reflected light. Check generic entries against specific forms.

- [x] Clay Golems (`clay-golems`)
- [x] Flesh Golems (`flesh-golems`)
- [x] Golems (`golems`)
- [x] Homunculi (`homunculi`)
- [x] Iron Golems (`iron-golems`)
- [x] Magic Statues (`magic-statues`)
- [x] Stone Golems (`stone-golems`)
- [x] Elementals (`elementals`)
- [x] Wind Walkers (`wind-walkers`)
- [x] Gargoyles (`gargoyles`)
- [x] Salamanders (`salamanders`)
- [x] Treants (`treants`)

### Batch 05 · Travelers and settlements

Use clothing, tools, bearing, and occupation for identification. Keep all faces and equipment independent of the campaign.

- [x] Bandits (`bandits`)
- [x] Berserkers (`berserkers`)
- [x] Brigands (`brigands`)
- [x] Buccaneers (`buccaneers`)
- [x] Cavemen (`cavemen`)
- [x] Dervishes (`dervishes`)
- [x] Druids (`druids`)
- [x] Men (`men`)
- [x] Nomads (`nomads`)
- [x] Pirates (`pirates`)
- [x] Dwarves (`dwarves`)
- [x] Elves (`elves`)

### Batch 06 · Goblins’ kin and giants

Compare proportions on a common scale. Use a few rocks or tree trunks for height without adding identifiable people or places.

- [x] Bugbears (`bugbears`)
- [x] Gnolls (`gnolls`)
- [x] Orcs (`orcs`)
- [x] Trolls (`trolls`)
- [x] Hobgoblins (`hobgoblins`)
- [x] Kobolds (`kobolds`)
- [x] Lizard Men (`lizard-men`)
- [x] Ogre Magi (`ogre-magi`)
- [x] Ogres (`ogres`)
- [x] Titans (`titans`)
- [x] Storm Giants (`storm-giants`)
- [x] Giants (`giants`)

### Batch 07 · Folk of wood and water

Check limbs, human and animal proportions, and size. Make water and woodland cues legible with a single detail at the feet.

- [x] Aquatic Elves (`aquatic-elves`)
- [x] Centaurs (`centaurs`)
- [x] Dryads (`dryads`)
- [x] Harpies (`harpies`)
- [x] Leprechauns (`leprechauns`)
- [x] Lycanthropes (`lycanthropes`)
- [x] Wererats / Rat Men (`wererats-rat-men`)
- [x] Gnomes (`gnomes`)
- [x] Hobbits (`hobbits`)
- [x] Su-Monsters (`su-monsters`)
- [x] Pixies (`pixies`)
- [x] Nixies / Water Sprites (`nixies-water-sprites`)

### Batch 08 · Steeds and winged beasts

Compare body weight, neck, stance, and hooves on a shared ground line. Check wing attachments and keep the entire outline in frame.

- [x] Heavy Horses (`heavy-horses`)
- [x] Light Horses (`light-horses`)
- [x] Medium Horses (`medium-horses`)
- [x] Mules (`mules`)
- [x] Pegasi (`pegasi`)
- [x] Unicorns (`unicorns`)
- [x] Griffons (`griffons`)
- [x] Hippogriffs (`hippogriffs`)
- [x] Rocs (`rocs`)
- [x] Ki-Rin (`ki-rin`)
- [x] Lammasu (`lammasu`)
- [x] Shedu (`shedu`)

### Batch 09 · Composite beasts

Make a quick anatomy diagram before painting. Count heads and limbs, trace each neck, and keep wings clear of faces.

- [x] Basilisks (`basilisks`)
- [x] Catoblepas (`catoblepas`)
- [x] Chimeras (`chimeras`)
- [x] Cockatrices (`cockatrices`)
- [x] Couatl (`couatl`)
- [x] Displacer Beasts (`displacer-beasts`)
- [x] Gorgons (`gorgons`)
- [x] Manticores (`manticores`)
- [x] Owl Bears (`owl-bears`)
- [x] Fire Lizards (`fire-lizards`)
- [x] Hydras (`hydras`)
- [x] Wyverns (`wyverns`)

### Batch 10 · Serpents and hunters

Compare the three nagas together. Use head shape, coil, and posture to distinguish them. Check the minotaur and minotaur lizard separately.

- [x] Guardian Nagas (`guardian-nagas`)
- [x] Spirit Nagas (`spirit-nagas`)
- [x] Water Nagas (`water-nagas`)
- [x] Medusae (`medusae`)
- [x] Hell Hounds (`hell-hounds`)
- [x] Blink Dogs (`blink-dogs`)
- [x] Doppelgangers (`doppelgangers`)
- [x] Yeti (`yeti`)
- [x] Minotaurs (`minotaurs`)
- [x] Brain Moles (`brain-moles`)
- [x] Minotaur Lizards (`minotaur-lizards`)
- [x] Stirges (`stirges`)

### Batch 11 · Strange forms and rare names

[Gallery](https://chase0351.github.io/Character-Glass/monster-art-11.html) · [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-11.zip)

- [x] Beholders (`beholders`)
- [x] Cerebral Parasites (`cerebral-parasites`)
- [x] Floating Eyes (`floating-eyes`)
- [x] Intellect Devourers (`intellect-devourers`)
- [x] Mind Flayers (`mind-flayers`)
- [x] Morkoths (`morkoths`)
- [x] Thought Eaters (`thought-eaters`)
- [x] Cecrops (`cecrops`)
- [x] Ea (`ea`)
- [x] Denebian Slime Devils (`denebian-slime-devils`)
- [x] Ixitxachitl (`ixitxachitl`)
- [x] Mashers (`mashers`)

### Batch 12 · Oozes, fungi, and ambushers

[Gallery](https://chase0351.github.io/Character-Glass/monster-art-12.html) · [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-12.zip)

The pudding, slime and jelly have distinct silhouettes and textures. The piercer, trapper and lurker each show how the creature blends into the stone around it.

- [x] Black Pudding (`black-pudding`)
- [x] Gray Ooze (`gray-ooze`)
- [x] Green Slime (`green-slime`)
- [x] Ochre Jelly (`ochre-jelly`)
- [x] Slithering Trackers (`slithering-trackers`)
- [x] Yellow Mold (`yellow-mold`)
- [x] Shriekers (`shriekers`)
- [x] Lurkers Above (`lurkers-above`)
- [x] Piercers (`piercers`)
- [x] Trappers (`trappers`)
- [x] Carrion Crawlers (`carrion-crawlers`)
- [x] Giant Slugs (`giant-slugs`)

### Batch 13 · Insects and burrowers

[Gallery](https://chase0351.github.io/Character-Glass/monster-art-13.html) · [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-13.zip)

A giant ant and a small viper represent the two broad animal categories in *Monsters & Treasure*. The winged Remorhaz follows *The Dragon*, volume I, issue 2. The water spider uses *Blackmoor*’s air bell in submerged weeds.

- [x] Ankhegs (`ankhegs`)
- [x] Bulettes (`bulettes`)
- [x] Giant Beetles (`giant-beetles`)
- [x] Giant Ticks (`giant-ticks`)
- [x] Large Insects / Animals (`large-insects-animals`)
- [x] Small Insects / Animals (`small-insects-animals`)
- [x] Phase Spiders (`phase-spiders`)
- [x] Water Spiders (`water-spiders`)
- [x] Rust Monsters (`rust-monsters`)
- [x] Umber Hulks (`umber-hulks`)
- [x] Remorhaz (`remorhaz`)
- [x] Purple Worms (`purple-worms`)

### Batch 14 · River life and undersea folk

[Gallery](https://chase0351.github.io/Character-Glass/monster-art-14.html) · [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-14.zip)

The giant crocodile represents both crocodile stat rows. The Sahuagin follows the description in *Blackmoor*, pp. 21–22. The Kraken has eight arms and two barbed tentacles, following *Monster Manual II*, p. 79.

- [x] Giant Frogs (`giant-frogs`)
- [x] Giant Toads (`giant-toads`)
- [x] Mermen (`mermen`)
- [x] Giant Octopi (`giant-octopi`)
- [x] Giant Squid (`giant-squid`) · pelagic
- [x] Kraken (`kraken`)
- [x] Giant Beavers (`giant-beavers`)
- [x] Giant Otters (`giant-otters`)
- [x] Giant Crocodiles / Crocodiles (`giant-crocodiles-crocodiles`)
- [x] Sahuagin (`sahuagin`)
- [x] Tritons (`tritons`)
- [x] Locathah (`locathah`)

### Batch 15 · Marine giants

[Gallery](https://chase0351.github.io/Character-Glass/monster-art-15.html) · [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-15.zip)

Blackmoor describes a long-necked Elasmosaurus and a short-necked, large-headed Plesiosaurus. Modron’s Makara uses both pincers and its bite. A crested sea serpent represents both Sea Monsters rows. The marine mammals have horizontal flukes. The Dragon Turtle’s published plates remain in their own source tabs.

- [x] Dragon Turtles (`dragon-turtles`)
- [x] Elasmosaurus (`elasmosaurus`)
- [x] Loch Ness Monster (`loch-ness-monster`)
- [x] Makara (`makara`)
- [x] Mosasaurus (`mosasaurus`)
- [x] Plesiosaurus (`plesiosaurus`)
- [x] Sea Monsters (`sea-monsters`)
- [x] Zeuglodon (`zeuglodon`)
- [x] Sea Turtle (`sea-turtle`)
- [x] Dolphins (`dolphins`)
- [x] Killer Whales (`killer-whales`)
- [x] Whales (`whales`)

### Batch 16 · Sharks I

[Gallery](https://chase0351.github.io/Character-Glass/monster-art-16.html) · [Download the PNG masters](https://chase0351.github.io/Character-Glass/Character-Glass-Batch-16.zip)

The bronze Bay Shark, yellow Lemon Shark and cobalt Maco follow the color notes in Modron, p. 28. The Bay Shark and Brown Whaler use the dusky shark and sandbar shark as visual models. A scarred prehistoric shark represents the Giant Sharks of Blackmoor, p. 14. The Black-Tip, Great Blue and Maco variants share one portrait per entry across their six stat rows.

- [x] Basking/Bone Shark (`basking-bone-shark`)
- [x] Bay Shark (`bay-shark`)
- [x] Black-Tip Sharks (`black-tip-sharks`) · small, large
- [x] Bronze Whaler (`bronze-whaler`)
- [x] Brown Whaler (`brown-whaler`)
- [x] Bull Shark (`bull-shark`)
- [x] Ganges River Shark (`ganges-river-shark`)
- [x] Giant Sharks (`giant-sharks`)
- [x] Great Blue Shark (`great-blue-shark`) · river, deep
- [x] Great White Shark (`great-white-shark`)
- [x] Lemon Shark (`lemon-shark`)
- [x] Maco Shark (`maco-shark`) · river, deep

### Batch 17 · Sharks II and rays

The Porbeagle and Tiger Sharks each use one portrait for both their river and deep variants. Modron, p. 28, gives the Tiger its black spots and the sand shark its yellow-brown coloring. The Sand/Spiny entry uses a sand tiger as its visual model. The Swan River Whaler uses a bull shark viewed from above, and the White-Tipped Shark uses an oceanic whitetip.

Modron, p. 29, gives the Stingaree three stingers. The Round Stingray has a short tail and a circular disc. The Devil Ray shows its pale underside. Blackmoor, pp. 13 and 20–21, describes the Pungi’s grasslike green spines and the Manta’s enormous mouth, seafloor camouflage and tail sting.

- [x] Nurse Shark (`nurse-shark`)
- [x] Porbeagle Shark (`porbeagle-shark`) · river, deep
- [x] Sand/Spiny Shark (`sand-spiny-shark`)
- [x] Swan River Whaler (`swan-river-whaler`)
- [x] Tiger Shark (`tiger-shark`) · river, deep
- [x] Whale Shark (`whale-shark`)
- [x] White-Tipped Shark (`white-tipped-shark`)
- [x] Devil Ray (`devil-ray`)
- [x] Manta Rays (`manta-rays`)
- [x] Pungi Rays (`pungi-rays`)
- [x] Round Stingray (`round-stingray`)
- [x] Stingarees (`stingarees`)

### Batch 18 · Eels and unusual aquatic forms

Modron, pp. 28–29, gives the sizes of the marine creatures and distinguishes the venomous Conger and Moray from the electric Giant Eel in Blackmoor, p. 19. The Porcupine Puffer is shown inflated. The Lantern Fish carries its lights along its body.

The twelve portraits cover sixteen stat rows. The Portuguese Man-o’-War, Giant Seahorse, Giant Crab and Giant Leech each share a portrait across Modron and Blackmoor, pp. 15–16 and 19–20. The sea snake and leech retain their separate published illustrations.

- [x] Conger Eel (`conger-eel`)
- [x] Giant Eels (`giant-eels`)
- [x] Giant Sea Snakes (`giant-sea-snakes`)
- [x] Moray Eel (`moray-eel`)
- [x] Portuguese Man-o’-War (`portuguese-man-o-war`)
- [x] Sea Horses / Giant Seahorses (`sea-horses-giant-seahorses`)
- [x] Lantern Fish (`lantern-fish`)
- [x] Porcupine Puffer (`porcupine-puffer`)
- [x] Ocean Sunfish (`ocean-sunfish`)
- [x] Giant Clam (`giant-clam`)
- [x] Giant Crabs (`giant-crabs`)
- [x] Giant Leeches (`giant-leeches`)

### Batch 19 · Freshwater and open-water fish

The Giant Fish uses an arapaima as a visual model. Its open mouth suggests the swallowing attack in Modron, p. 28. Book III, The Underworld & Wilderness Adventures, p. 35, allows several forms. The related Field Guide to Encounters, Vol. 2, p. 35, supplies the silvery tan color and freshwater habitat. Its published illustration remains separate.

Modron, p. 29, specifies Black Jewfish. This batch also includes the flat Atlantic Halibut, the long-billed Blue Marlin and the broad-snouted Paddlefish from the same page. Each of the twelve portraits corresponds to a single stat row.

- [x] Atlantic Halibut (`atlantic-halibut`)
- [x] Black Drums (`black-drums`)
- [x] Blue Marlin (`blue-marlin`)
- [x] Bluefin Tuna (`bluefin-tuna`)
- [x] Catfish (`catfish`)
- [x] Giant Fish (`giant-fish`)
- [x] Great Barracuda (`great-barracuda`)
- [x] Jewfish (`jewfish`)
- [x] Muskellunge (`muskellunge`)
- [x] Paddlefish (`paddlefish`)
- [x] Sea Bass (`sea-bass`)
- [x] Tarpon (`tarpon`)

### Batch 20 · Specialized fish

Modron, p. 29, describes the Needlefish’s swordlike snout, the Remora’s grip and the Star Gazer’s stunning shock. The illustrations distinguish the Goosefish’s lure from the Star Gazer’s upward-facing eyes and mouth.

The twelve portraits cover thirteen stat rows. The Lamprey’s circular sucker represents both the Modron entry and the Lampreys in Blackmoor, p. 19. The Weed Eel stays in its seafloor burrow, swaying like a reed as described in Blackmoor, p. 21.

- [x] Blackwing Flying Fish (`blackwing-flying-fish`)
- [x] Goosefish (`goosefish`)
- [x] Needlefish (`needlefish`)
- [x] Pilot Fish (`pilot-fish`)
- [x] Ratfish (`ratfish`)
- [x] Remoras (`remoras`)
- [x] Sea Raven (`sea-raven`)
- [x] Star Gazer (`star-gazer`)
- [x] Wolfish (`wolfish`)
- [x] Hagfish (`hagfish`)
- [x] Lampreys (`lampreys`)
- [x] Weed Eels (`weed-eels`)

### Existing · Style reference

Keep the existing Aerial Servant. Compare new portraits with its dark field and distinct silhouette.

- [x] Aerial Servants (`aerial-servants`)