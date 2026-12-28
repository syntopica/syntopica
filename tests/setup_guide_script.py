"""Print AGENTS.md's shell blocks as one script, for CI to run on a disposable host.

`python -m tests.setup_guide_script <checkout> | bash`. Only what a CI runner
cannot do literally is changed, and each change must still find its line in the
guide, so an edit to the guide fails here instead of being skipped in silence.
"""

import re
import shlex
import sys
from pathlib import Path

PAGE = """cat > pages/start.md <<'PAGE'
---
title: Start
type: concept
updated: 2026-09-17
summary: 'The starting point for this wiki.'
sources: []
---

The only page, for now.
PAGE
"""
TRANSCRIPT = """mkdir -p ~/.claude/projects/fixture
cat > ~/.claude/projects/fixture/s1.jsonl <<'JSONL'
{"type":"user","sessionId":"fixture-1","timestamp":"2026-09-17T08:00:00Z","cwd":"/tmp/fixture","message":{"role":"user","content":"How is the wiki indexed?"}}
{"type":"assistant","sessionId":"fixture-1","timestamp":"2026-09-17T08:01:00Z","message":{"role":"assistant","content":"brain index rewrites index.md from each page summary."}}
JSONL
"""


def setup_guide_script(guide: str, checkout: Path) -> str:
    """Return the guide's bash blocks in order, adapted for a runner."""
    blocks = re.findall(r"^```bash\n(.*?)^```$", guide, re.MULTILINE | re.DOTALL)
    script = "\n".join(blocks)
    changes = (
        # The hub under test is this checkout, not the published one.
        (
            "uv tool install git+https://github.com/syntopica/syntopica\n",
            f"uv tool install {shlex.quote(str(checkout))}\n",
        ),
        # Every component, so every later block has what it needs.
        ("syntopica init --with brain ", "syntopica init --with brain,clips,atrium "),
        # Step 5 asks the reader to write the page, step 6 assumes a history.
        ("engines/brain/bin/brain index\n", PAGE + "engines/brain/bin/brain index\n"),
        ('data="$PWD"\n', TRANSCRIPT + 'data="$PWD"\n'),
        (
            "# or: syntopica client codex\n",
            "# or: syntopica client codex\nsyntopica client codex\n",
        ),
        # launchd exists on macOS only.
        ("syntopica schedule\n", "echo 'skipped: syntopica schedule needs launchd'\n"),
        ("/abs/path/to/engines/atrium", '"$data/engines/atrium"'),
    )
    for old, new in changes:
        if script.count(old) != 1:
            raise ValueError(f"the guide no longer has exactly one {old!r}")
        script = script.replace(old, new)
    # A second run would find the first one's wiki, so this is for CI alone.
    return 'set -euxo pipefail\n: "${CI:?run this on a disposable CI host only}"\n' + script


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    print(setup_guide_script((root / "AGENTS.md").read_text(encoding="utf-8"), root))
