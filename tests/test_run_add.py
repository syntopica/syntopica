import json
from pathlib import Path

import pytest

from syntopica.run_add import run_add
from syntopica.run_init import run_init
from tests.make_stub_engines import make_stub_engines


def test_adds_components_and_keeps_what_the_person_wrote(tmp_path: Path) -> None:
    make_stub_engines(tmp_path, ("brain", "clips", "atrium", "scribe"))
    assert run_init("brain", str(tmp_path), "engines") == 0
    config = tmp_path / "syntopica.config.json"
    written = json.loads(config.read_text())
    written["instanceId"] = "theirs"
    config.write_text(json.dumps(written))
    assert run_add("clips,atrium", str(tmp_path)) == 0
    document = json.loads(config.read_text())
    assert document["instanceId"] == "theirs"
    assert set(document["engines"]) == {"brain", "clips", "atrium", "scribe"}
    assert {"clips", "runners", "atrium", "conversations"} <= set(document)
    assert (tmp_path / "clips").is_dir()
    before = config.read_text()
    assert run_add("clips", str(tmp_path)) == 0
    assert config.read_text() == before


def test_a_missing_checkout_leaves_the_configuration_alone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    make_stub_engines(tmp_path, ("brain",))
    assert run_init("brain", str(tmp_path), "engines") == 0
    before = (tmp_path / "syntopica.config.json").read_text()
    assert run_add("clips", str(tmp_path)) == 1
    assert "git clone https://github.com/syntopica/clips.git" in capsys.readouterr().err
    assert (tmp_path / "syntopica.config.json").read_text() == before
