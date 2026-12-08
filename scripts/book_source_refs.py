"""Printed rules referenced by catalog descriptions and treasure tables."""

from magic_encyclopedia_entries import INDEX_REFERENCES

CORE = "odnd-spells-men-and-magic"
GREYHAWK = "odnd-spells-greyhawk"
ELDRITCH = "odnd-spells-eldritch-wizardry"

SPELL_REFERENCES = {
    CORE: {
        "magic-user-1-read-languages": (CORE, "magic-user-1-read-magic"),
        "magic-user-2-wizard-lock": (CORE, "magic-user-1-hold-portal"),
        "magic-user-3-hold-person": (CORE, "magic-user-1-charm-person"),
        "magic-user-3-clairvoyance": (CORE, "magic-user-2-esp"),
        "magic-user-3-clairaudience": (CORE, "magic-user-3-clairvoyance"),
        "magic-user-3-lightning-bolt": (CORE, "magic-user-3-fire-ball"),
        "magic-user-3-protection-from-evil-10-radius": (CORE, "magic-user-1-protection-from-evil"),
        "magic-user-3-invisibility-10-radius": (CORE, "magic-user-2-invisibility"),
        "magic-user-3-haste-spell": (CORE, "magic-user-3-slow-spell"),
        "magic-user-4-charm-monster": (CORE, "magic-user-1-charm-person"),
        "magic-user-5-hold-monster": (CORE, "magic-user-3-hold-person"),
        "cleric-1-detect-magic": (CORE, "magic-user-1-detect-magic"),
        "cleric-1-detect-evil": (CORE, "magic-user-2-detect-evil"),
        "cleric-1-protection-from-evil": (CORE, "magic-user-1-protection-from-evil"),
        "cleric-1-light": (CORE, "magic-user-1-light"),
        "cleric-2-hold-person": (CORE, "magic-user-3-hold-person"),
        "cleric-3-remove-curse": (CORE, "magic-user-4-remove-curse"),
        "cleric-3-locate-object": (CORE, "magic-user-2-locate-object"),
        "cleric-3-continual-light": (CORE, "magic-user-2-continual-light"),
        "cleric-4-protection-from-evil-10-radius": (CORE, "magic-user-3-protection-from-evil-10-radius"),
        "cleric-5-dispel-evil": (CORE, "magic-user-3-dispel-magic"),
        "cleric-5-quest": (CORE, "magic-user-6-geas"),
    },
    GREYHAWK: {
        "magic-user-5-extension-ii": (GREYHAWK, "magic-user-4-extension-i"),
        "magic-user-6-extension-iii": (GREYHAWK, "magic-user-5-extension-ii"),
        "magic-user-7-delayed-blast-fire-ball": (CORE, "magic-user-3-fire-ball"),
        "magic-user-7-phase-door": (CORE, "magic-user-5-passwall"),
        "magic-user-7-mass-invisibility": (CORE, "magic-user-2-invisibility"),
        "magic-user-8-power-word-blind": (GREYHAWK, "magic-user-7-power-word-stun"),
        "magic-user-9-power-word-kill": (GREYHAWK, "magic-user-8-power-word-blind"),
        "cleric-7-astral-spell": (GREYHAWK, "magic-user-9-astral-spell"),
        "cleric-7-symbol": (GREYHAWK, "magic-user-8-symbol"),
        "cleric-7-part-water": (CORE, "magic-user-6-part-water"),
        "cleric-7-control-weather": (CORE, "magic-user-6-control-weather"),
        "cleric-7-raise-dead-fully": (CORE, "cleric-5-raise-dead"),
    },
    ELDRITCH: {
        "druid-1-locate-animals": (CORE, "magic-user-2-locate-object"),
        "druid-1-detect-snares-pits": (CORE, "cleric-2-find-traps"),
        "druid-1-detect-magic": (CORE, "magic-user-1-detect-magic"),
        "druid-1-purify-water": (CORE, "cleric-1-purify-food-water"),
        "druid-2-locate-plants": (ELDRITCH, "druid-1-locate-animals"),
        "druid-2-speak-with-animals": (CORE, "cleric-2-speak-with-animals"),
        "druid-2-cure-light-wounds": (CORE, "cleric-1-cure-light-wounds"),
        "druid-2-create-water": (CORE, "cleric-4-create-water"),
        "druid-3-pyrotechnics": (GREYHAWK, "magic-user-2-pyrotechnics"),
        "druid-3-cure-disease": (CORE, "cleric-3-cure-disease"),
        "druid-3-hold-animal": (CORE, "magic-user-5-hold-monster"),
        "druid-3-plant-growth": (CORE, "magic-user-4-growth-of-plants"),
        "druid-3-water-breathing": (CORE, "magic-user-3-water-breathing"),
        "druid-3-neutralize-poison": (CORE, "cleric-4-neutralize-poison"),
        "druid-4-protection-from-lightning": (ELDRITCH, "druid-3-protection-from-fire"),
        "druid-4-speak-with-plants": (CORE, "cleric-4-speak-with-plants"),
        "druid-4-insect-plague": (CORE, "cleric-5-insect-plague"),
        "druid-4-cure-serious-wounds": (CORE, "cleric-4-cure-serious-wounds"),
        "druid-4-animal-summoning-i": (GREYHAWK, "cleric-6-conjure-animals"),
        "druid-4-dispel-magic": (CORE, "magic-user-3-dispel-magic"),
        "druid-5-wall-of-fire": (CORE, "magic-user-4-wall-of-fire"),
        "druid-5-hold-plant": (CORE, "magic-user-5-hold-monster"),
        "druid-5-animal-growth": (CORE, "magic-user-5-growth-of-animals"),
        "druid-5-anti-plant-shell": (CORE, "magic-user-6-anti-magic-shell"),
        "druid-5-transmute-rock-to-mud": (CORE, "magic-user-5-transmute-rock-to-mud"),
        "druid-5-turn-sticks-to-snakes": (CORE, "cleric-4-turn-sticks-to-snakes"),
        "druid-5-animal-summoning-ii": (ELDRITCH, "druid-4-animal-summoning-i"),
        "druid-6-conjure-fire-elemental": (CORE, "magic-user-5-conjure-elemental"),
        "druid-6-transport-via-plants": (ELDRITCH, "druid-5-pass-plant"),
        "druid-6-anti-animal-shell": (ELDRITCH, "druid-5-anti-plant-shell"),
        "druid-6-animal-summoning-iii": (ELDRITCH, "druid-4-animal-summoning-i"),
        "druid-6-finger-of-death": (CORE, "anti-cleric-5-finger-of-death"),
        "druid-6-feeblemind": (CORE, "magic-user-5-feeblemind"),
        "druid-7-control-weather": (CORE, "magic-user-6-control-weather"),
        "druid-7-conjure-earth-elemental": (CORE, "magic-user-5-conjure-elemental"),
        "druid-7-animate-rock": (GREYHAWK, "cleric-6-animate-objects"),
        "druid-7-reincarnation": (CORE, "magic-user-6-reincarnation"),
        "druid-7-confusion": (CORE, "magic-user-4-confusion"),
    },
}

# The later descriptions alter the creature level. The first description
# provides the common summoning procedure.
for level, suffix in enumerate(("ii", "iii", "iv", "v", "vi", "vii"), start=4):
    SPELL_REFERENCES[GREYHAWK][f"magic-user-{level}-monster-summoning-{suffix}"] = (
        GREYHAWK, "magic-user-3-monster-summoning-i",
    )

GREYHAWK_ITEMS = "published-magic:od-d:supplement-i-greyhawk:"
MONSTERS_TREASURE = "published-magic:od-d:dungeons-dragons-book-ii-monsters-treasure:"
ITEM_REFERENCES = {
    f"{GREYHAWK_ITEMS}{variant}": f"{MONSTERS_TREASURE}{original}"
    for variant, original in {
        0: 0,    # General magic sword rules
        27: 72,  # Protection
        28: 77,  # Protection, 5-foot radius
        29: 75,  # Water Walking
        30: 78,  # Regeneration
        31: 82,  # Spell Turning
        32: 83,  # Spell Storing
        33: 84,  # Many Wishes
    }.items()
}
ITEM_REFERENCES.update({
    "published-magic:1e:dungeon-masters-guide:374":
        "published-magic:1e:dungeon-masters-guide:372",
    "published-magic:extra:adnd1-unearthed-arcana:sword-6-defender":
        "published-magic:1e:dungeon-masters-guide:372",
    "published-magic:extra:adnd1-unearthed-arcana:sword-6-holy-avenger":
        "published-magic:1e:dungeon-masters-guide:375",
    "published-magic:extra:adnd1-unearthed-arcana:sword-vorpal-weapon":
        "published-magic:1e:dungeon-masters-guide:387",
})


# Unearthed Arcana prints these variants in its expanded treasure tables.
# The DMG records below carry the general rules for those item categories.
for names, shared in (
    (("buckler-1", "buckler-2", "buckler-3"), 288),
    ((
        "arrow-4", "axe-4", "battle-axe-2", "battle-axe-3", "bolt-1", "bolt-3",
        "bullet-sling-1", "bullet-sling-2", "bullet-sling-3", "dagger-1",
        "dagger-2", "dagger-3", "dart-1", "dart-2", "dart-3", "flail-2",
        "hammer-4", "javelin-1", "javelin-3", "knife-1", "knife-2",
        "lance-1", "mace-3", "morning-star-2", "pole-arm-1", "spear-4", "spear-5",
    ), 318),
):
    for name in names:
        ITEM_REFERENCES[f"published-magic:extra:adnd1-unearthed-arcana:{name}"] = (
            f"published-magic:1e:dungeon-masters-guide:{shared}"
        )


def reference_id(entry_id):
    if entry_id.startswith("published-spell:"):
        _, book, key = entry_id.split(":", 2)
        target = SPELL_REFERENCES.get(book, {}).get(key)
        if target:
            return "published-spell:" + ":".join(target)
    return ITEM_REFERENCES.get(entry_id) or INDEX_REFERENCES.get(entry_id)


def with_references(entry_id, result, read_entry):
    """Append exact supporting rules with their own source citations."""
    indexed_entry = INDEX_REFERENCES.get(entry_id)
    seen = {entry_id}
    related = []
    while (entry_id := reference_id(entry_id)) and entry_id not in seen:
        seen.add(entry_id)
        entry = read_entry(entry_id)
        citation = {key: entry[key] for key in ("book", "edition", "printing")}
        if entry_id == indexed_entry and entry.get("incomplete"):
            result = {**result, "incomplete": True}
            if entry.get("sourceNote"):
                result["sourceNote"] = entry["sourceNote"]
        for section in entry["sections"]:
            if section not in result["sections"] and (
                entry_id == indexed_entry or section.get("text") or (
                    entry_id.startswith("published-spell:")
                    and not (section.get("title") or "").startswith(("Spells Table", "Monster Level Table"))
                )
            ):
                source = section.get("source", citation) if entry_id == indexed_entry else citation
                related.append({**section, "source": source})
    if related:
        return {**result, "sections": [*result["sections"], *related]}
    return result
