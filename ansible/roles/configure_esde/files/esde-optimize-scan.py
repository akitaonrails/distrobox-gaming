#!/usr/bin/env python3
"""Optimize ES-DE startup ROM scanning over NAS directories.

Performs two idempotent maintenance passes from a JSON config payload:
1. Places ES-DE `noload.txt` markers inside non-ROM directories that live
   under scanned ES-DE system roots:
   - explicit non-ROM dump directories (`noload_dirs`, e.g. UltraTears TOTK
     extracted exefs/romfs dump inside `switch/`),
   - scraper art / Synology thumbnail subdirectories (`media/`, `images/`,
     `@eaDir/`, plus per-game `<GameDir>/@eaDir/`) that hold no matching ROMs,
   - immediate asset subdirectories beside a top-level unpacked game
     executable (`default.xex` in `xbox360/<Title>/`, `eboot.bin` in
     `ps4/<CUSA>/`) so ES-DE still discovers the game executable without
     recursively `stat()`ing tens of thousands of asset files over NFS or
     indexing internal `$SystemUpdate/*.xex` / `*.lua.bin` files.
2. When `--prune-gamelists` is passed (while ES-DE is closed) and a system's
   ROM root is mounted and non-empty, removes orphaned `<game>` / `<folder>`
   entries from `ES-DE/gamelists/<system>/gamelist.xml` (including ES-DE's
   multi-root `<alternativeEmulator>` + `<gameList>` format) whose target path
   no longer exists on disk or now resides under a `noload.txt`-excluded
   folder, eliminating hundreds of negative NFS lookup stalls while preserving
   `<alternativeEmulator>`, play counts, timestamps, favorites, and metadata.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NOLOAD_CONTENT = (
    "Managed by distrobox-gaming (configure_esde): tells ES-DE to skip "
    "recursively scanning non-ROM assets in this directory.\n"
)

XML_DECL_RE = re.compile(r"^\s*<\?xml[^>]*\?>\s*", re.IGNORECASE)


def ensure_noload(directory: Path) -> bool:
    """Create `<directory>/noload.txt` if `directory` exists and lacks one."""
    if not directory.is_dir() or directory.is_symlink():
        return False
    marker = directory / "noload.txt"
    if marker.exists():
        return False
    marker.write_text(NOLOAD_CONTENT, encoding="utf-8")
    return True


def has_top_level_rom(directory: Path, extensions: set[str]) -> bool:
    try:
        with os.scandir(directory) as it:
            for entry in it:
                if entry.is_file(follow_symlinks=False):
                    _, ext = os.path.splitext(entry.name)
                    if ext in extensions:
                        return True
    except OSError:
        return True
    return False


def is_under_noload(target: Path, rom_root: Path) -> bool:
    """Return True if any directory from target's parent (or target itself if
    a directory) up to rom_root (exclusive) contains `noload.txt`."""
    try:
        rel = target.resolve(strict=False).relative_to(rom_root.resolve(strict=False))
    except ValueError:
        return False
    cur = rom_root
    parts = rel.parts
    limit = len(parts) if target.is_dir() else max(0, len(parts) - 1)
    for part in parts[:limit]:
        cur = cur / part
        if (cur / "noload.txt").is_file():
            return True
    return False


def prune_gamelist(gamelist_file: Path, rom_root: Path, backup_dir: Path) -> int:
    """Remove missing or noload-excluded <game>/<folder> entries when rom_root
    is mounted and non-empty. Handles ES-DE's multi-root XML files
    (<alternativeEmulator> followed by <gameList>)."""
    if not gamelist_file.is_file() or not rom_root.is_dir():
        return 0
    try:
        with os.scandir(rom_root) as it:
            if next(it, None) is None:
                return 0
    except OSError:
        return 0

    raw_xml = gamelist_file.read_text(encoding="utf-8", errors="replace")
    body = XML_DECL_RE.sub("", raw_xml, count=1)
    try:
        wrapper = ET.fromstring(f"<_esde_wrap>{body}</_esde_wrap>")
    except ET.ParseError as exc:
        print(f"warn: could not parse {gamelist_file}: {exc}", file=sys.stderr)
        return 0

    gamelist_el = wrapper.find("gameList")
    if gamelist_el is None:
        return 0

    removed = 0
    for elem in list(gamelist_el):
        if elem.tag not in ("game", "folder"):
            continue
        raw_path = (elem.findtext("path") or "").strip()
        if not raw_path:
            continue
        if raw_path.startswith("./"):
            candidate = rom_root / raw_path[2:]
        elif os.path.isabs(raw_path):
            candidate = Path(raw_path)
        else:
            candidate = rom_root / raw_path

        if not candidate.exists() or is_under_noload(candidate, rom_root):
            gamelist_el.remove(elem)
            removed += 1

    if removed == 0:
        return 0

    backup_dir.mkdir(parents=True, exist_ok=True)
    bak = backup_dir / f"{gamelist_file.parent.name}-gamelist.xml.bak"
    shutil.copy2(gamelist_file, bak)

    chunks = ['<?xml version="1.0"?>']
    for top_el in list(wrapper):
        ET.indent(top_el, space="\t")
        chunks.append(ET.tostring(top_el, encoding="unicode"))
    gamelist_file.write_text("\n".join(chunks) + "\n", encoding="utf-8")
    return removed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-json", required=True, help="JSON configuration string")
    parser.add_argument(
        "--prune-gamelists",
        action="store_true",
        help="Prune dead or noload-excluded entries from ES-DE gamelists",
    )
    args = parser.parse_args()
    cfg = json.loads(args.config_json)

    created = 0
    pruned_entries = 0
    pruned_files = 0

    # 1. Explicit non-ROM directories (e.g. extracted recomp dumps inside a ROM root).
    for raw_dir in cfg.get("noload_dirs", []):
        if raw_dir and ensure_noload(Path(raw_dir)):
            created += 1

    nonrom_subdirs: list[str] = cfg.get("nonrom_subdirs", [])
    unpacked_markers: dict[str, list[str]] = cfg.get("unpacked_title_markers", {})
    gamelists_root = Path(cfg["gamelists_root"])
    backup_dir = gamelists_root / ".backups"

    for system in cfg.get("systems", []):
        if not system.get("enabled", True):
            continue
        name = system["name"]
        rom_root = Path(system["path"])
        if not rom_root.is_dir():
            continue
        exts = set((system.get("extension") or "").split())

        # 2. Top-level scraper art / NAS thumbnail folders.
        for subname in nonrom_subdirs:
            subdir = rom_root / subname
            if not subdir.is_dir() or subdir.is_symlink():
                continue
            if subname == "@eaDir" or not has_top_level_rom(subdir, exts):
                if ensure_noload(subdir):
                    created += 1

        # Also mark any nested `<GameFolder>/@eaDir` Synology thumbnail dirs.
        try:
            with os.scandir(rom_root) as it:
                top_dirs = [e for e in it if e.is_dir(follow_symlinks=False)]
        except OSError:
            top_dirs = []

        for td in top_dirs:
            eadir = Path(td.path) / "@eaDir"
            if eadir.is_dir() and not eadir.is_symlink():
                if ensure_noload(eadir):
                    created += 1

        # 3. Asset subdirectories inside unpacked multi-file game directories.
        markers = unpacked_markers.get(name, [])
        if markers:
            for td in top_dirs:
                td_path = Path(td.path)
                if any((td_path / m).is_file() for m in markers):
                    try:
                        with os.scandir(td_path) as sub_it:
                            for sub in sub_it:
                                if sub.is_dir(follow_symlinks=False):
                                    if ensure_noload(Path(sub.path)):
                                        created += 1
                    except OSError:
                        continue

        # 4. Optional gamelist orphan/noload pruning (only when ES-DE is closed).
        if args.prune_gamelists:
            gl_file = gamelists_root / name / "gamelist.xml"
            removed = prune_gamelist(gl_file, rom_root, backup_dir)
            if removed > 0:
                pruned_entries += removed
                pruned_files += 1

    print(
        f"esde-optimize-scan: noload_created={created} "
        f"gamelist_entries_pruned={pruned_entries} "
        f"gamelist_files_updated={pruned_files}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
