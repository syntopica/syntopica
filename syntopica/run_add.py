"""add: put more components into an existing configuration."""

import os
import sys
from pathlib import Path, PurePosixPath
from typing import cast

from syntopica.engine_repositories import ENGINE_REPOSITORIES
from syntopica.engines_for_components import engines_for_components
from syntopica.find_data_directory import find_data_directory
from syntopica.merge_components import merge_components
from syntopica.missing_engine_checkouts import missing_engine_checkouts
from syntopica.parse_components import parse_components
from syntopica.read_config_document import read_config_document
from syntopica.read_engine_schema import read_engine_schema
from syntopica.selected_components import selected_components
from syntopica.validate_document import validate_document
from syntopica.write_instance import write_instance


def run_add(components: str, data: str | None) -> int:
    """Return 0 once the configuration selects the components, 1 with the reason on stderr."""
    try:
        root = find_data_directory(data, os.environ, Path.cwd())
        requested = parse_components(components)
    except (FileNotFoundError, ValueError) as error:
        print(f"add: {error}", file=sys.stderr)
        return 1
    document = read_config_document(root)
    present = selected_components(document)
    added = tuple(name for name in requested if name not in present)
    if not added:
        print(f"nothing to add: {', '.join(present)} already selected")
        return 0
    engines = cast(dict[str, dict[str, str]], document.get("engines", {}))
    # New engines go beside the brain checkout the instance already uses.
    brain = engines.get("brain", {}).get("path", "engines/brain")
    engines_relative = str(PurePosixPath(brain).parent)
    chosen = parse_components(",".join((*present, *added)))
    wanted = [name for name in engines_for_components(chosen) if name not in engines]
    missing = missing_engine_checkouts(root / engines_relative, tuple(wanted))
    if missing:
        for name in missing:
            print(
                f"add: missing checkout {engines_relative}/{name}; run: "
                f"git clone {ENGINE_REPOSITORIES[name]} {root / engines_relative / name}",
                file=sys.stderr,
            )
        return 1
    merged = merge_components(document, chosen, engines_relative)
    try:
        brain_path = cast(dict[str, dict[str, str]], merged["engines"])["brain"]["path"]
        validate_document(merged, read_engine_schema(root / brain_path))
    except (FileNotFoundError, ValueError) as error:
        print(f"add: {error}", file=sys.stderr)
        return 1
    write_instance(root, merged)
    print(f"added {', '.join(added)} to {root / 'syntopica.config.json'}")
    print("next: syntopica doctor")
    return 0
