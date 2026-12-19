"""The rename of studon-client to studon-kit (2026-12).

The advertise record names the former alias, skill and menu entry in
`replaces`, and --install / --remove retire the former alias and menu entry
themselves when they start this checkout. The script is studon_kit.py, so a
fresh clone in a folder named studon-kit is found; studon_client.py stays as a
forwarder for what still starts it. Everything runs in a temporary HOME.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studon_kit as s  # noqa: E402

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "studon_kit.py"
FORMER_SCRIPT = HERE / "studon_client.py"


def test_the_record_carries_the_new_names_and_the_former_ones():
    out = subprocess.run([sys.executable, str(SCRIPT), "--advertise"],
                         capture_output=True, text=True, timeout=10, check=True).stdout
    (entry,) = json.loads(out)
    assert (entry["alias"], entry["skill_name"], entry["desktop_file"]) == (
        "studon-kit", "studon-kit", "studon-kit.desktop")
    assert entry["replaces"] == ["studon-client", "studon_client"]


def test_advertise_keeps_the_kit_protocol():
    # The probe a cli-tools-kit installer runs: JSON only, within its time limit.
    testing = pytest.importorskip("cli_tools_kit.testing")
    testing.assert_advertises(str(SCRIPT))


def test_the_repo_is_named_after_the_tool():
    # Fails on a clone whose origin still says studon-client:
    # git remote set-url origin https://github.com/Probst1nator/studon-kit.git
    testing = pytest.importorskip("cli_tools_kit.testing")
    if not hasattr(testing, "assert_repo_named_after_tool"):
        pytest.skip("needs cli-tools-kit 1.10")
    testing.assert_repo_named_after_tool(str(SCRIPT))


def test_the_former_script_forwards_to_this_one():
    import studon_client
    assert studon_client is s
    out = [subprocess.run([sys.executable, str(script), "--advertise"], capture_output=True,
                          text=True, timeout=10, check=True).stdout
           for script in (SCRIPT, FORMER_SCRIPT)]
    assert out[0] == out[1] and json.loads(out[0])[0]["alias"] == "studon-kit"


@pytest.fixture
def home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("TOOLS_INSTALLER_IDENTITY", raising=False)
    monkeypatch.setenv("TOOLS_INSTALLER_SKIP_DEPS", "1")
    return home


def _install_former(script, **over):
    """What --install of studon-client wrote: the alias and the menu entry."""
    from cli_tools_kit import ToolInstaller, ToolMetadata
    meta = dict(name="StudOn Client", desktop_file="studon_client.desktop", icon="x",
                desc="old", args=["--gui"], tags=["CLI", "GUI", "Icon"],
                alias="studon-client", alias_args=["--clip"])
    meta.update(over)
    ToolInstaller(script_path=str(script), metadata=ToolMetadata(**meta)).install()


def _state(home):
    apps = home / ".local" / "share" / "applications"
    desktops = sorted(p.name for p in apps.glob("*.desktop")) if apps.exists() else []
    aliases = [l.split("=", 1)[0] for l in (home / ".tools_aliases").read_text().splitlines()
               if l.startswith("alias ")]
    return desktops, aliases


def test_install_retires_the_former_alias_and_menu_entry(home):
    _install_former(FORMER_SCRIPT)
    s._install_alias()
    assert s._retire_former_names() == ["menu entry studon_client.desktop", "alias studon-client"]
    assert _state(home) == (["studon-kit.desktop"], ["alias studon-kit"])
    assert s._retire_former_names() == []          # nothing left the second time


def test_an_alias_without_its_menu_entry_goes_too(home):
    _install_former(FORMER_SCRIPT, tags=["CLI"])
    s._install_alias()
    assert s._retire_former_names() == ["alias studon-client"]
    assert _state(home) == (["studon-kit.desktop"], ["alias studon-kit"])


def test_former_names_of_another_checkout_stay(home, tmp_path):
    other = tmp_path / "other" / "studon_client.py"
    other.parent.mkdir()
    other.write_text("", encoding="utf-8")
    _install_former(other)
    s._install_alias()
    assert s._retire_former_names() == []
    desktops, aliases = _state(home)
    assert "studon_client.desktop" in desktops and "alias studon-client" in aliases


def test_names_written_through_the_old_folder_name_go_too(home, tmp_path):
    # After `mv studon-client studon-kit && ln -s studon-kit studon-client`
    # the old alias starts this checkout through the link.
    link = tmp_path / "studon-client"
    link.symlink_to(HERE, target_is_directory=True)
    _install_former(link / "studon_client.py")
    s._install_alias()
    assert s._retire_former_names() == ["menu entry studon_client.desktop", "alias studon-client"]
    assert _state(home) == (["studon-kit.desktop"], ["alias studon-kit"])
