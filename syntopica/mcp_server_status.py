"""Compare the client's registered atrium server with this instance."""

import subprocess
from collections.abc import Callable
from pathlib import Path

from syntopica.registered_atrium_paths import registered_atrium_paths

Run = Callable[[tuple[str, ...]], subprocess.CompletedProcess[str]]


def mcp_server_status(client: str, run: Run, data: Path, checkout: Path) -> str:
    """'absent', 'matches' or 'conflict' for the server named atrium.

    A name test alone answered yes for a server pointing at another wiki, and
    an entry merely beginning with `atrium` satisfied it too, so the hub
    reported a connection the client did not have. The registration stores the
    two absolute paths that decide which wiki answers, so both are compared as
    resolved paths: a substring test accepted `/w-old` for `/w`.
    """
    flags = ("--json",) if client == "codex" else ()
    result = run((client, "mcp", "get", "atrium", *flags))
    if result.returncode != 0:
        return "absent"
    registered = registered_atrium_paths(client, result.stdout)
    if registered is None:
        return "conflict"
    actual = tuple(Path(path).resolve() for path in registered)
    return "matches" if actual == (checkout.resolve(), data.resolve()) else "conflict"
