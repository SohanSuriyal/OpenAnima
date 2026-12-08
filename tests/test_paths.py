import os
import subprocess
import sys
from pathlib import Path

from openanima_app.runtime import paths


def _xdg_home(variable, fallback):
    value = os.getenv(variable)
    if value and Path(value).is_absolute():
        return Path(value)
    return fallback


def test_source_mode_keeps_resources_repo_local_and_uses_platform_data_dirs():
    repo_root = Path(__file__).resolve().parent.parent

    assert paths.BASE_DIR == repo_root
    assert paths.BUNDLE_DIR == repo_root
    assert paths.BUNDLED_ASSETS_DIR == repo_root / "assets"

    if sys.platform == "win32":
        expected_data_dir = Path(
            os.getenv("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
        ) / "OpenAnima"
        assert paths.APP_DATA_DIR == expected_data_dir
        assert paths.CONFIG_PATH == expected_data_dir / "config.json"
        assert paths.LOG_DIR == expected_data_dir / "logs"
        assert paths.ICON_PATH == repo_root / "icon.ico"
    elif sys.platform.startswith("linux"):
        expected_data_dir = _xdg_home(
            "XDG_DATA_HOME", Path.home() / ".local" / "share"
        ) / "OpenAnima"
        expected_config_dir = _xdg_home(
            "XDG_CONFIG_HOME", Path.home() / ".config"
        ) / "OpenAnima"
        expected_state_dir = _xdg_home(
            "XDG_STATE_HOME", Path.home() / ".local" / "state"
        ) / "OpenAnima"
        expected_cache_dir = _xdg_home(
            "XDG_CACHE_HOME", Path.home() / ".cache"
        ) / "OpenAnima"

        assert paths.APP_DATA_DIR == expected_data_dir
        assert paths.CONFIG_DIR == expected_config_dir
        assert paths.CONFIG_PATH == expected_config_dir / "config.json"
        assert paths.STATE_DIR == expected_state_dir
        assert paths.LOG_DIR == expected_state_dir / "logs"
        assert paths.CACHE_DIR == expected_cache_dir
        assert paths.ICON_PATH == repo_root / "icon.png"
    else:
        expected_data_dir = Path.home() / "AppData" / "Local" / "OpenAnima"
        assert paths.APP_DATA_DIR == expected_data_dir

    assert paths.DEFAULT_ASSETS_DIR == expected_data_dir / "assets"
    assert paths.ASSETS_DIR == expected_data_dir / "assets"
    assert paths.LOG_PATH == paths.LOG_DIR / "openanima.log"


def test_runtime_directories_are_created_under_configured_platform_dirs(tmp_path):
    env = os.environ.copy()
    root = tmp_path / "runtime"
    env["LOCALAPPDATA"] = str(root / "localappdata")
    env["XDG_CONFIG_HOME"] = str(root / "config")
    env["XDG_STATE_HOME"] = str(root / "state")
    env["XDG_CACHE_HOME"] = str(root / "cache")
    env["XDG_DATA_HOME"] = str(root / "data")
    code = (
        "from openanima_app.runtime import paths; "
        "assert paths.APP_DATA_DIR.is_dir(); "
        "assert paths.CONFIG_DIR.is_dir(); "
        "assert paths.STATE_DIR.is_dir(); "
        "assert paths.LOG_DIR.is_dir(); "
        "assert paths.ASSETS_DIR.is_dir(); "
        "assert paths.CACHE_DIR.is_dir(); "
        "assert paths.SESSIONS_DIR.is_dir()"
    )

    subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parent.parent,
        env=env,
        check=True,
    )
