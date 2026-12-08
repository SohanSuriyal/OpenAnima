import os
import subprocess
import sys
from pathlib import Path

from .paths import BASE_DIR, CONFIG_HOME


APP_NAME = "OpenAnima"


def startup_shortcut_path():
    appdata = os.environ.get("APPDATA")
    if not appdata:
        return None
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / f"{APP_NAME}.lnk"


def startup_entry_path():
    if sys.platform.startswith("linux"):
        return CONFIG_HOME / "autostart" / f"{APP_NAME}.desktop"
    return None


def _desktop_exec_arg(value):
    escaped = (
        str(value)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("`", "\\`")
        .replace("$", "\\$")
    )
    return f'"{escaped}"'


def startup_enabled():
    if sys.platform.startswith("linux"):
        entry = startup_entry_path()
        return bool(entry and entry.exists())

    shortcut = startup_shortcut_path()
    return bool(shortcut and shortcut.exists())


def set_startup_enabled(enabled):
    if sys.platform.startswith("linux"):
        entry = startup_entry_path()
        if entry is None:
            raise RuntimeError("Linux autostart is unavailable on this platform.")

        if not enabled:
            entry.unlink(missing_ok=True)
            return

        command = [str(Path(sys.executable).resolve())]
        if not getattr(sys, "frozen", False):
            command.append(str((BASE_DIR / "main.py").resolve()))

        entry.parent.mkdir(parents=True, exist_ok=True)
        contents = "\n".join(
            (
                "[Desktop Entry]",
                "Type=Application",
                f"Name={APP_NAME}",
                f"Exec={' '.join(_desktop_exec_arg(arg) for arg in command)}",
                "TryExec=" + command[0].replace("\\", "\\\\"),
                "Terminal=false",
                "X-GNOME-Autostart-enabled=true",
                "",
            )
        )
        entry.write_text(contents, encoding="utf-8")
        return

    if sys.platform != "win32":
        return

    shortcut = startup_shortcut_path()
    if shortcut is None:
        return

    if not enabled:
        if shortcut.exists():
            shortcut.unlink()
        return

    shortcut.parent.mkdir(parents=True, exist_ok=True)
    target = Path(sys.executable).resolve()
    script = BASE_DIR / "main.py"
    arguments = "" if getattr(sys, "frozen", False) else f'"{script}"'
    command = (
        "$shell = New-Object -ComObject WScript.Shell; "
        f"$shortcut = $shell.CreateShortcut('{shortcut}'); "
        f"$shortcut.TargetPath = '{target}'; "
        f"$shortcut.Arguments = '{arguments}'; "
        f"$shortcut.WorkingDirectory = '{BASE_DIR}'; "
        "$shortcut.Save()"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
