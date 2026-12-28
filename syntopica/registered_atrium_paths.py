"""Read the checkout and data paths out of a client's description of its atrium server."""

import json
import re


def registered_atrium_paths(client: str, description: str) -> tuple[str, str] | None:
    """(checkout, data) as registered, or None when either cannot be read.

    Codex masks environment values in its text output, so it is read as JSON;
    Claude Code has no JSON form, so its labelled lines are parsed.
    """
    if client == "codex":
        try:
            transport = json.loads(description)["transport"]
            args = transport["args"]
            return args[args.index("--project") + 1], transport["env"]["SYNTOPICA_DATA"]
        except (ValueError, KeyError, IndexError, TypeError):
            return None
    checkout = re.search(r"^\s*Args: .*?--project (.+) atrium-mcp$", description, re.MULTILINE)
    data = re.search(r"^\s*SYNTOPICA_DATA=(.+)$", description, re.MULTILINE)
    return (checkout[1], data[1]) if checkout and data else None
