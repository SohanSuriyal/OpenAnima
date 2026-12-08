import sys
from pathlib import Path

import pytest
from openanima_app.runtime import startup


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux autostart only")
def test_linux_startup_entry_uses_escaped_source_command_and_can_be_removed(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(startup.sys, "platform", "linux")
    monkeypatch.setattr(startup.sys, "executable", "/opt/Open $Anima/venv/bin/python")
    monkeypatch.setattr(startup.sys, "frozen", False, raising=False)
    monkeypatch.setattr(startup, "BASE_DIR", Path("/opt/Open Anima"))
    monkeypatch.setattr(startup, "CONFIG_HOME", tmp_path / "config")

    startup.set_startup_enabled(True)

    entry = startup.startup_entry_path()
    assert entry is not None
    assert startup.startup_enabled()
    assert entry.read_text(encoding="utf-8").splitlines() == [
        "[Desktop Entry]",
        "Type=Application",
        "Name=OpenAnima",
        'Exec="/opt/Open \\$Anima/venv/bin/python" "/opt/Open Anima/main.py"',
        "TryExec=/opt/Open $Anima/venv/bin/python",
        "Terminal=false",
        "X-GNOME-Autostart-enabled=true",
    ]

    startup.set_startup_enabled(False)
    assert not startup.startup_enabled()
    startup.set_startup_enabled(False)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux autostart only")
def test_linux_frozen_startup_entry_uses_application_executable(tmp_path, monkeypatch):
    monkeypatch.setattr(startup.sys, "platform", "linux")
    monkeypatch.setattr(startup.sys, "executable", "/opt/Open Anima/OpenAnima")
    monkeypatch.setattr(startup.sys, "frozen", True, raising=False)
    monkeypatch.setattr(startup, "CONFIG_HOME", tmp_path / "config")

    startup.set_startup_enabled(True)

    entry = startup.startup_entry_path()
    assert entry is not None
    assert 'Exec="/opt/Open Anima/OpenAnima"' in entry.read_text(encoding="utf-8")
