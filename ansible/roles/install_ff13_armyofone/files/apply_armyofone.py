#!/usr/bin/env python3
"""Headless Ansible driver for KarpTheMagikarp/ArmyOfOne (FF XIII trilogy).

Imports ArmyOfOne's stdlib-only `patcher` package from `--tool-dir`, applies or
reverts bundled fixes + optional staged Nexus archives idempotently, seeds
maxed 4K settings once per install, and prints a structured summary ending with
`changed: true` or `changed: false`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SETTINGS_SEED_MARKER = ".dg-aoo-settings-seeded-v1.json"
NEXUS_INSTALL_MARKER = ".dg-aoo-nexus-installed-v1.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_non_zip(archive: Path, dest: Path) -> None:
    """Extract .rar / .7z reliably on Linux using unrar / 7z / bsdtar."""
    suffix = archive.suffix.lower()
    dest.mkdir(parents=True, exist_ok=True)
    cmds: list[list[str]] = []
    if suffix == ".rar":
        if shutil.which("unrar"):
            cmds.append(["unrar", "x", "-o+", "-idq", str(archive), str(dest) + "/"])
        if shutil.which("7z"):
            cmds.append(["7z", "x", "-y", f"-o{dest}", str(archive)])
    else:
        if shutil.which("7z"):
            cmds.append(["7z", "x", "-y", f"-o{dest}", str(archive)])
    if shutil.which("bsdtar"):
        cmds.append(["bsdtar", "-xf", str(archive), "-C", str(dest)])

    errors: list[str] = []
    for cmd in cmds:
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 and any(dest.iterdir()):
            return
        errors.append(f"{cmd[0]} rc={proc.returncode}: {(proc.stderr or proc.stdout).strip()[:240]}")
        shutil.rmtree(dest, ignore_errors=True)
        dest.mkdir(parents=True, exist_ok=True)
    raise RuntimeError(f"failed to unpack {archive.name}: {'; '.join(errors)}")


def mod_still_installed(bridge, ui_id: str, entry: dict) -> bool:
    kind = entry.get("kind")
    mod_name = (entry.get("modName") or "").lower()
    if not mod_name:
        return False
    if kind == "loader":
        rows = bridge.loader_mods(ui_id)
        return any(str(r.get("name", "")).lower() == mod_name and not r.get("missing") for r in rows)
    if kind == "files":
        rows = bridge.file_mods(ui_id)
        return any(str(r.get("name", "")).lower() == mod_name for r in rows)
    if kind == "disk":
        rows = bridge.disk_mods(ui_id)
        return any(str(r.get("name", "")).lower() == mod_name for r in rows)
    return False


def run_apply(tool_dir: Path, spec: dict) -> bool:
    from patcher import launcher_skip, novafix_config
    from patcher.app import run_full_automated_patch
    from patcher.bridge import UiBridge
    from patcher.engine import PatchStatus
    from patcher.manifest import load_manifest
    from patcher.paths import discover_manifests, migrate_legacy_data, state_path_for, undo_store_for

    migrate_legacy_data()
    manifests = discover_manifests()
    changed_any = False

    bridge = UiBridge(steam_library_paths=[Path(spec["steam_library_root"])])

    for g in spec["games"]:
        game_id = g["game_id"]
        ui_id = g["ui_id"]
        game_dir = Path(g["game_dir"])
        proxy_rel = g["proxy_rel"]
        enabled_ids = set(g["enabled_patches"])
        manifest = load_manifest(manifests[game_id])
        state_path = state_path_for(game_id)
        store = undo_store_for(game_dir)

        setup_xml = game_dir / "setup.xml"
        setup_before = setup_xml.read_bytes() if setup_xml.is_file() else None

        outcome = run_full_automated_patch(
            manifest,
            state_path=state_path,
            manual_path=game_dir,
            steam_library_paths=[Path(spec["steam_library_root"])],
            enabled_patch_ids=enabled_ids,
        )
        if not outcome.resolution.found or outcome.results is None:
            raise RuntimeError(f"{game_id}: install not resolved ({outcome.resolution.error})")

        for res in outcome.results:
            if res.patch_id not in enabled_ids:
                continue
            print(f"[{game_id}] patch {res.patch_id}: {res.status} ({res.detail})")
            if res.status == PatchStatus.APPLIED or res.status == PatchStatus.REPAIRED:
                changed_any = True
            elif res.status != PatchStatus.ALREADY_APPLIED:
                raise RuntimeError(
                    f"{game_id}: patch {res.patch_id} ended with unexpected status "
                    f"{res.status}: {res.detail}"
                )

        if novafix_config.first_look(game_dir, proxy_rel, store):
            print(f"[{game_id}] novafix first_look defaults applied")
            changed_any = True

        # Seed maxed-out 4K / RTX 5090 settings once so player F8 changes survive reruns.
        seed_marker = store / SETTINGS_SEED_MARKER
        desired_settings = g.get("settings") or {}
        seed_payload = json.dumps(desired_settings, sort_keys=True)
        existing_seed = seed_marker.read_text(encoding="utf-8") if seed_marker.is_file() else None
        novafix_ini = novafix_config.config_path(game_dir, proxy_rel, "novafix")
        if desired_settings and (existing_seed != seed_payload or not novafix_ini.is_file()):
            before_files = {
                which: novafix_config.config_path(game_dir, proxy_rel, which).read_bytes()
                if novafix_config.config_path(game_dir, proxy_rel, which).is_file()
                else None
                for which in novafix_config.CONFIG_FILES
            }
            applied = novafix_config.apply_changes(game_dir, proxy_rel, game_id, desired_settings)
            if not applied.get("ok"):
                raise RuntimeError(f"{game_id}: novafix_config.apply_changes failed: {applied}")
            after_files = {
                which: novafix_config.config_path(game_dir, proxy_rel, which).read_bytes()
                if novafix_config.config_path(game_dir, proxy_rel, which).is_file()
                else None
                for which in novafix_config.CONFIG_FILES
            }
            store.mkdir(parents=True, exist_ok=True)
            seed_marker.write_text(seed_payload, encoding="utf-8")
            if before_files != after_files or existing_seed != seed_payload:
                print(f"[{game_id}] seeded settings: {applied.get('changed')}")
                changed_any = True

        # Re-run launcher_skip.follow after NovaFix.ini owns graphics so setup.xml flips confirm_mode=true.
        launcher_skip.follow(game_dir, manifest)
        setup_after = setup_xml.read_bytes() if setup_xml.is_file() else None
        if setup_before != setup_after:
            print(f"[{game_id}] setup.xml confirm_mode updated")
            changed_any = True

        # Install staged Nexus archives (4K HD Fonts & GUI, LR DLC Restoration) idempotently.
        nexus_archives = g.get("nexus_archives") or []
        if nexus_archives:
            marker_path = store / NEXUS_INSTALL_MARKER
            try:
                recorded = json.loads(marker_path.read_text(encoding="utf-8")) if marker_path.is_file() else {}
            except ValueError:
                recorded = {}

            marker_dirty = False
            for item in nexus_archives:
                key = item["key"]
                arch = Path(item["archive"])
                digest = sha256_file(arch)
                prev = recorded.get(key)
                if (
                    isinstance(prev, dict)
                    and prev.get("sha256") == digest
                    and mod_still_installed(bridge, ui_id, prev)
                ):
                    print(f"[{game_id}] nexus {key}: already_applied ({prev.get('modName')})")
                    continue

                tmp_root = None
                try:
                    if arch.suffix.lower() in (".rar", ".7z"):
                        tmp_root = Path(tempfile.mkdtemp(prefix=f"aoo-{key}-"))
                        extract_non_zip(arch, tmp_root)
                        res = bridge.install_mod(ui_id, str(tmp_root), origin=str(arch))
                    else:
                        res = bridge.install_mod(ui_id, str(arch), origin=str(arch))
                finally:
                    if tmp_root is not None:
                        shutil.rmtree(tmp_root, ignore_errors=True)

                if not res.get("ok"):
                    raise RuntimeError(f"{game_id}: nexus mod {key} ({arch.name}) failed: {res}")

                matched_existing = bool(res.get("matchedExisting"))
                recorded[key] = {
                    "sha256": digest,
                    "archive": arch.name,
                    "kind": res.get("kind"),
                    "modName": res.get("modName"),
                }
                marker_dirty = True
                if not matched_existing:
                    changed_any = True
                print(
                    f"[{game_id}] nexus {key}: "
                    f"{'already_applied' if matched_existing else 'applied'} "
                    f"({res.get('kind')}: {res.get('modName')})"
                )

            if marker_dirty:
                store.mkdir(parents=True, exist_ok=True)
                marker_path.write_text(json.dumps(recorded, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return changed_any


def run_revert(tool_dir: Path, spec: dict) -> bool:
    from patcher.manifest import load_manifest
    from patcher.paths import discover_manifests, migrate_legacy_data, state_path_for, undo_store_for
    from patcher.revert import revert_all

    migrate_legacy_data()
    manifests = discover_manifests()
    changed_any = False

    for g in spec["games"]:
        game_id = g["game_id"]
        game_dir = Path(g["game_dir"])
        if not game_dir.is_dir():
            continue
        manifest = load_manifest(manifests[game_id])
        state_path = state_path_for(game_id)
        results = revert_all(game_dir, manifest, state_path)
        for r in results:
            print(f"[{game_id}] revert {r.patch_id} ({r.label}): ok={r.ok} ({r.detail})")
            if not r.ok:
                raise RuntimeError(f"{game_id}: revert failed on {r.patch_id}: {r.detail}")
            changed_any = True

        store = undo_store_for(game_dir)
        for marker_name in (SETTINGS_SEED_MARKER, NEXUS_INSTALL_MARKER):
            m = store / marker_name
            if m.is_file():
                m.unlink()
                changed_any = True

    return changed_any


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tool-dir", required=True, type=Path)
    ap.add_argument("--mode", choices=("apply", "revert"), required=True)
    ap.add_argument("--spec-json", required=True, type=Path)
    args = ap.parse_args()

    tool_dir = args.tool_dir.resolve()
    sys.path.insert(0, str(tool_dir))
    spec = json.loads(args.spec_json.read_text(encoding="utf-8"))

    if args.mode == "apply":
        changed = run_apply(tool_dir, spec)
    else:
        changed = run_revert(tool_dir, spec)

    print(f"changed: {str(changed).lower()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
