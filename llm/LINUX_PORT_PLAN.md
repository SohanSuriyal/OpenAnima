# Fedora Linux Port Plan (GNOME)

## Goal and scope

Port OpenAnima to Fedora GNOME while preserving Windows behavior. The first target is a source install in a Python virtual environment on GNOME Wayland. The chosen product scope is **Wayland-first, best-effort**: do not promise compositor-controlled overlay behavior that the app cannot guarantee. GNOME on Xorg may be evaluated separately, but it is not the primary target.

The application uses **PySide6**, not PyQt6. Fedora 45's Python 3.15 cannot install the existing PySide6 6.11.0, Pillow 12.0.0, or PyInstaller 6.20.0 pins. `requirements.txt` now selects the Python-3.15-compatible releases only on Python 3.15+, retaining the existing pins below 3.15. The target dependency set resolves and installs on Python 3.15; the full tests pass there. Python 3.11 is the documented minimum, but that interpreter is unavailable on the current host and still needs validation. Keep the existing Qt/Pillow asset and rendering stack unless a verified Fedora runtime limitation requires a change. Treat RPM packaging as a follow-up to a working source install.

## Findings from the current code

- `openanima_app/runtime/paths.py` now uses XDG config, state, cache, and data directories on Linux while retaining the Windows paths.
- `openanima_app/runtime/startup.py` now writes/removes a user XDG autostart entry on Linux; the settings page exposes the control on Linux and Windows.
- `openanima_app/overlay/window_flags.py` already limits DWM calls to Windows. Its frameless, topmost and click-through flags are Qt requests, not guarantees that GNOME/Mutter will honor.
- `openanima_app/overlay/window.py` already sets the translucent-background attribute before showing overlays. The plan should test rendering rather than prescribe duplicating this change.
- `openanima_app/app.py` now checks whether a system tray is available and keeps the control panel visible for recovery when it is not. GNOME tray integration still needs validation on the target session.
- `requirements.txt` is now UTF-8, with `pywin32-ctypes` conditional on Windows.
- Linux source runs now select `icon.png`; `OpenAnima.spec` includes both PNG and ICO resources. Full Linux packaging remains follow-up work.

## Phase 1 — Wayland feasibility gate

Validate the existing overlay on Fedora GNOME Wayland when that environment is available, and record the results for:

1. Transparent pixels render without an opaque background.
2. Always-on-top behavior works against normal and fullscreen application windows.
3. Overlay placement, saved positions, dragging, and multi-monitor placement behave as intended.
4. Click-through actually sends pointer input to the window underneath, while the overlay can still be recovered.
5. Right-click/context menus, dialogs, control-panel activation, and keyboard focus remain usable.
6. WebM playback initializes and renders using the Fedora Qt Multimedia backend and available codecs.

Wayland clients generally cannot set arbitrary global window positions, guarantee stacking above other applications, or define unrestricted global input regions. Qt window flags alone do not bypass these compositor rules. Record any unmet behavior as a platform limitation; do not silently substitute a no-op and report success.

If a behavior fails or cannot be guaranteed, retain Wayland best-effort behavior and document the limitation in the UI and README. Do not add a GNOME Shell extension or claim feature parity as part of this port. Keep GNOME on Xorg as a possible separately tested compatibility mode, not a required fallback.

Do not use wlroots-only layer-shell protocols as a GNOME/Mutter solution.

## Phase 2 — Platform and runtime portability

1. [x] Audit `main.py`, `requirements.txt`, and relevant application call sites for Win32 APIs, Windows paths/startup, Qt overlay flags, tray behavior, and single-instance/global-hook behavior. Windows-specific DWM and startup operations are guarded; Linux paths and autostart are implemented; Wayland compositor behavior remains best-effort.
2. [x] Keep Windows imports and calls behind platform checks. Make `pywin32-ctypes` conditional on Windows. Do not catch broad exceptions or turn unsupported Linux features into success-shaped no-ops; surface actionable errors through existing logging/UI patterns.
3. [x] Move Linux data to XDG locations: configuration under `$XDG_CONFIG_HOME` (default `~/.config`), logs/session files under `$XDG_STATE_HOME` (default `~/.local/state`), cache under `$XDG_CACHE_HOME` (default `~/.cache`), and imported assets under `$XDG_DATA_HOME` (default `~/.local/share`). Ignore non-absolute overrides and retain an `OpenAnima` application subdirectory.
4. [x] Preserve source and frozen-build resource lookup while selecting a Linux PNG icon and retaining the ICO for Windows. Full Linux packaged-resource validation remains open.
5. [x] Add Linux startup integration through an XDG autostart desktop entry in the user's config directory. Quote/escape executable and script paths correctly, remove the entry when disabled, and only expose the setting where the operation is supported. Do not invoke a shell merely to create the entry.
6. Keep tray support optional. The app checks whether `QSystemTrayIcon` is available and preserves control-panel recovery without one; verify this behavior on the target GNOME session.
7. Verify Qt platform plugins and Qt Multimedia playback on a clean Fedora install. Document required Fedora packages/codecs only after confirming the actual missing runtime components; do not assume that installing a Python wheel supplies system codecs.
8. Add or adjust Linux packaging only after the source install works. Build a Linux-specific PyInstaller configuration or RPM as appropriate; do not reuse the Windows `.spec` assumptions blindly.

## Phase 3 — Tests and acceptance

- [x] Add focused tests for XDG path defaults/overrides and Linux startup-entry creation/removal.
- [x] Run the existing test suite and the targeted new tests on this Fedora Linux host.
- [ ] Run Windows path/startup tests on Windows and validate the documented Python 3.11 minimum.
- Manually test a clean Fedora GNOME Wayland session and, if supported, GNOME on Xorg. Record GNOME version, session type, Qt/PySide6 version, and results for each Phase 1 behavior.
- Confirm resource loading, logging, asset import, session restore, control-panel recovery, and application exit on both source and packaged installs.
- Document any Wayland limitations in the user-facing README and settings UI before calling the port complete.
