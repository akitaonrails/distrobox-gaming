#!/usr/bin/env python3
"""Disable Steam's built-in screensaver, idle suspend, and controller auto-off.

Steam's 2026 Big Picture / GamepadUI client enables `CScreensaverController`
by default (`IdleScreensaverACSeconds = 300`, `Customization/Screensaver/WhileInGame = 1`)
and sets a 15-minute controller idle shutoff (`CSettingsPanelGameController.Timeout = 15`).
During long cutscenes with no controller input, Steam spawns `ScreensaverPopupView`,
routes controller input away from the game (`AppID 769` / `413080`), steals
window focus, and can crash `steamwebhelper`.

Run this helper while Steam is NOT running (e.g. from `bin/steam-launch` right
before `exec steam`) so Steam loads the disabled timers into memory at startup.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import tempfile
from pathlib import Path


KV_RE_TEMPLATE = r'^\t+"(?P<key>{key})"\s+"(?P<val>[^"]*)"\s*$'


def find_matching_brace(lines: list[str], open_index: int) -> int:
    depth = 0
    for idx in range(open_index, len(lines)):
        stripped = lines[idx].strip()
        if stripped == "{":
            depth += 1
        elif stripped == "}":
            depth -= 1
            if depth == 0:
                return idx
    raise ValueError(f"no matching closing brace for line {open_index + 1}")


def ensure_block_path(lines: list[str], path: tuple[str, ...]) -> tuple[int, int, int]:
    """Ensure nested VDF block `path` exists; return (body_start, close_idx, child_depth)."""
    child_start, end = 0, len(lines)
    for depth, key in enumerate(path):
        idx = child_start
        found = False
        while idx + 1 < end:
            if lines[idx + 1].strip() != "{":
                # Skip flat key/value lines; only inspect block headers.
                idx += 1
                continue
            close = find_matching_brace(lines, idx + 1)
            if lines[idx].strip().lower() == f'"{key}"'.lower():
                child_start, end = idx + 2, close
                found = True
                break
            idx = close + 1
        if not found:
            if depth == 0:
                raise ValueError(f"missing root block {key!r}")
            indent = "\t" * depth
            new_block = [
                f'{indent}"{key}"\n',
                f"{indent}{{\n",
                f"{indent}}}\n",
            ]
            lines[end:end] = new_block
            child_start = end + 2
            end = end + 2
    return child_start, end, len(path)


def get_or_set_kv(
    lines: list[str],
    block_path: tuple[str, ...],
    key: str,
    value: str,
    *,
    check_only: bool = False,
) -> bool:
    """Ensure `key` inside `block_path` equals `value`. Return True if changed/needed."""
    try:
        body_start, body_end, depth = ensure_block_path(
            lines if not check_only else list(lines), block_path
        )
    except ValueError:
        return False

    target_lines = lines
    if check_only:
        # Re-walk on a copy only to inspect current value without mutating `lines`.
        temp = list(lines)
        body_start, body_end, depth = ensure_block_path(temp, block_path)
        target_lines = temp

    indent = "\t" * depth
    desired_line = f'{indent}"{key}"\t\t"{value}"\n'
    key_re = re.compile(KV_RE_TEMPLATE.format(key=re.escape(key)), re.IGNORECASE)

    idx = body_start
    while idx < body_end:
        if idx + 1 < body_end and target_lines[idx + 1].strip() == "{":
            idx = find_matching_brace(target_lines, idx + 1) + 1
            continue
        match = key_re.match(target_lines[idx].rstrip("\r\n"))
        if match:
            if match.group("val") == value:
                return False
            if not check_only:
                lines[idx] = desired_line
            return True
        idx += 1

    if not check_only:
        lines[body_end:body_end] = [desired_line]
    return True


def atomic_write(path: Path, content: str) -> None:
    backup = path.with_suffix(path.suffix + ".bak-dg-idle")
    if not backup.exists():
        shutil.copy2(path, backup)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    tmp_path = Path(tmp_name)
    try:
        st = path.stat()
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
        os.chmod(tmp_path, st.st_mode & 0o777)
        os.replace(tmp_path, path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def patch_config_vdf(config_vdf: Path, *, check_only: bool = False) -> bool:
    if not config_vdf.is_file():
        return False
    lines = config_vdf.read_text(encoding="utf-8", errors="surrogateescape").splitlines(
        keepends=True
    )
    specs = [
        (("InstallConfigStore", "Customization", "Screensaver"), "WhileInGame", "0"),
        (
            ("InstallConfigStore", "Software", "Valve", "Steam", "System"),
            "IdleScreensaverACSeconds",
            "0",
        ),
        (
            ("InstallConfigStore", "Software", "Valve", "Steam", "System"),
            "IdleScreensaverBatterySeconds",
            "0",
        ),
        (
            ("InstallConfigStore", "Software", "Valve", "Steam", "System"),
            "IdleSuspendACSeconds",
            "0",
        ),
        (
            ("InstallConfigStore", "Software", "Valve", "Steam", "System"),
            "IdleSuspendBatterySeconds",
            "0",
        ),
    ]
    changed = False
    for block_path, key, val in specs:
        changed = get_or_set_kv(lines, block_path, key, val, check_only=check_only) or changed
    if changed and not check_only:
        atomic_write(config_vdf, "".join(lines))
    return changed


def patch_localconfig_vdf(localconfig_vdf: Path, *, check_only: bool = False) -> bool:
    if not localconfig_vdf.is_file():
        return False
    lines = localconfig_vdf.read_text(
        encoding="utf-8", errors="surrogateescape"
    ).splitlines(keepends=True)
    specs = [
        (("UserLocalConfigStore",), "CSettingsPanelGameController.Timeout", "9999"),
        (("UserLocalConfigStore",), "CSettingsPanelGameController.TurnOff", "0"),
    ]
    changed = False
    for block_path, key, val in specs:
        changed = get_or_set_kv(lines, block_path, key, val, check_only=check_only) or changed
    if changed and not check_only:
        atomic_write(localconfig_vdf, "".join(lines))
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--steam-dir",
        type=Path,
        default=Path.home() / ".local/share/Steam",
        help="Path to Steam root directory (default: ~/.local/share/Steam)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report whether changes are needed without modifying files",
    )
    args = parser.parse_args()

    steam_dir = args.steam_dir.expanduser()
    if not steam_dir.is_dir():
        print("steam_dir=missing")
        return 0

    changed_files: list[str] = []
    config_vdf = steam_dir / "config" / "config.vdf"
    if patch_config_vdf(config_vdf, check_only=args.check):
        changed_files.append(str(config_vdf))

    userdata_dir = steam_dir / "userdata"
    if userdata_dir.is_dir():
        for localconfig_vdf in sorted(userdata_dir.glob("*/config/localconfig.vdf")):
            if patch_localconfig_vdf(localconfig_vdf, check_only=args.check):
                changed_files.append(str(localconfig_vdf))

    key = "needs_update" if args.check else "changed"
    print(f"{key}={str(bool(changed_files)).lower()} count={len(changed_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
