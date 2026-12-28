import subprocess
from pathlib import Path

import pytest

from tests.setup_guide_script import setup_guide_script

ROOT = Path(__file__).resolve().parents[1]


def test_the_guide_still_yields_a_script_bash_can_parse() -> None:
    script = setup_guide_script((ROOT / "AGENTS.md").read_text(encoding="utf-8"), ROOT)
    subprocess.run(["bash", "-n"], input=script, text=True, check=True)


def test_a_guide_without_an_adapted_line_is_refused() -> None:
    with pytest.raises(ValueError, match="no longer has exactly one"):
        setup_guide_script("```bash\ntrue\n```\n", ROOT)
