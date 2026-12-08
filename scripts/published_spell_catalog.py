"""Index published spells and their source locators for the standalone preview."""

import argparse
from pathlib import Path

import published_book_catalog as catalog


MODULES = (
    "odnd_spell_entries", "adnd1_spell_entries", "adnd2_spell_entries",
    "adnd2_setting_spell_entries", "adnd2_faiths_spell_entries",
    "adnd2_priest_compendium_entries", "magic_encyclopedia_spell_entries",
)
MARKER = "  const publishedSpells = "
FIELDS = ("id", "readerBook", "name", "type", "level", "edition", "book", "printing", "page", "endPage", "pageLabel", "variant")


def sources():
    return catalog.sources(MODULES)


def records(spell_sources):
    return catalog.records({}, spell_sources, id_prefix="published-spell", deduplicate=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=catalog.PROJECT / "index.html")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    count = catalog.sync_index(arguments.index, arguments.output, MARKER, records(sources()), FIELDS)
    print(f"Indexed {count:,} published spells.")
