import json
import subprocess
from pathlib import Path

import pytest

from syntopica.mcp_server_status import Run, mcp_server_status

# The shapes `claude mcp get` 2.1 and `codex mcp get --json` 0.180 print.
CLAUDE = """atrium:
  Scope: User config (available in all your projects)
  Type: stdio
  Command: uv
  Args: run --project /my w/engines/atrium atrium-mcp
  Environment:
    SYNTOPICA_DATA=/my w
"""
CODEX = json.dumps(
    {
        "transport": {
            "args": ["run", "--project", "/my w/engines/atrium", "atrium-mcp"],
            "env": {"SYNTOPICA_DATA": "/my w"},
        }
    }
)


def _run(returncode: int, stdout: str = "") -> Run:
    return lambda argv: subprocess.CompletedProcess(argv, returncode, stdout, "")


def _status(client: str, stdout: str, data: str, returncode: int = 0) -> str:
    checkout = Path(data) / "engines/atrium"
    return mcp_server_status(client, _run(returncode, stdout), Path(data), checkout)


def test_absent_when_the_client_has_no_such_server() -> None:
    assert _status("claude", "", "/my w", returncode=1) == "absent"


@pytest.mark.parametrize(("client", "stdout"), [("claude", CLAUDE), ("codex", CODEX)])
def test_matches_this_instance_and_checkout(client: str, stdout: str) -> None:
    assert _status(client, stdout, "/my w") == "matches"


@pytest.mark.parametrize(("client", "stdout"), [("claude", CLAUDE), ("codex", CODEX)])
@pytest.mark.parametrize("other", ["/other", "/my", "/my w/engines"])
def test_another_wiki_or_a_path_prefix_is_a_conflict(client: str, stdout: str, other: str) -> None:
    assert _status(client, stdout, other) == "conflict"


@pytest.mark.parametrize("client", ["claude", "codex"])
def test_a_server_of_another_kind_is_a_conflict(client: str) -> None:
    assert _status(client, "atrium:\n  Type: http\n", "/my w") == "conflict"
