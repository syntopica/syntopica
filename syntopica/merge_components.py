"""Add the sections of a component set to a configuration, keeping what it says."""

from collections.abc import Mapping
from typing import cast

from syntopica.build_config_document import build_config_document


def merge_components(
    document: Mapping[str, object], components: tuple[str, ...], engines_relative: str
) -> dict[str, object]:
    """Return the document with every missing section and engine filled in."""
    fresh = build_config_document(components, engines_relative)
    merged = {**fresh, **document}
    for key in ("brain", "engines"):
        merged[key] = {
            **cast(Mapping[str, object], fresh[key]),
            **cast(Mapping[str, object], document.get(key, {})),
        }
    return merged
