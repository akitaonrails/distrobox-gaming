#!/usr/bin/env python3
"""Check https://portal.henrikomagnifico.dev/ for updated or new 4K texture packs.

Compares the public versions published on Henriko Magnifico's download portal
against the SHA256-pinned entries in:
  - ansible/group_vars/all/hd_textures.yml  (dg_hd_texture_packs + dg_henriko_staged_only_packs)
  - ansible/group_vars/all/dusk.yml         (dg_dusk_textures_*)

Report-only: prints CURRENT, OUTDATED, or NEW_PACK (when Henriko adds a brand-new
pack to the portal that is not yet listed in group_vars). Early-access entries
locked behind Patreon (early: true) are noted informationally without failing;
once unlocked publicly on the portal, they flip to OUTDATED (exit 1).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

import yaml

ROOT = Path(__file__).resolve().parents[1]
VARS_DIR = ROOT / "ansible/group_vars/all"
DEFAULT_PORTAL_URL = "https://portal.henrikomagnifico.dev/"


class _JSParser:
    """Minimal recursive-descent parser for portal.henrikomagnifico.dev's PACKS literal."""

    _TOKEN_RE = re.compile(
        r"""
        (?P<ws>\s+)
      | (?P<lcomment>//[^\r\n]*)
      | (?P<bcomment>/\*[\s\S]*?\*/)
      | (?P<str>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
      | (?P<num>-?\d+(?:\.\d+)?)
      | (?P<ident>[A-Za-z_$][A-Za-z0-9_$]*)
      | (?P<punct>[\[\]{}:,+])
        """,
        re.VERBOSE,
    )

    def __init__(self, text: str, consts: dict[str, str]) -> None:
        self.consts = consts
        self.tokens: list[tuple[str, str]] = []
        pos = 0
        while pos < len(text):
            m = self._TOKEN_RE.match(text, pos)
            if not m:
                snippet = text[pos : pos + 40]
                raise ValueError(f"Unexpected JS token near: {snippet!r}")
            kind = m.lastgroup
            val = m.group()
            pos = m.end()
            if kind in ("ws", "lcomment", "bcomment"):
                continue
            assert kind is not None
            self.tokens.append((kind, val))
        self.idx = 0

    def _peek(self) -> tuple[str, str] | None:
        return self.tokens[self.idx] if self.idx < len(self.tokens) else None

    def _next(self) -> tuple[str, str]:
        tok = self.tokens[self.idx]
        self.idx += 1
        return tok

    @staticmethod
    def _unquote(raw: str) -> str:
        body = raw[1:-1]
        out: list[str] = []
        i = 0
        escapes = {"n": "\n", "r": "\r", "t": "\t", "\\": "\\", '"': '"', "'": "'", "/": "/"}
        while i < len(body):
            ch = body[i]
            if ch != "\\":
                out.append(ch)
                i += 1
                continue
            i += 1
            esc = body[i]
            if esc in escapes:
                out.append(escapes[esc])
                i += 1
            elif esc == "u":
                out.append(chr(int(body[i + 1 : i + 5], 16)))
                i += 5
            elif esc == "x":
                out.append(chr(int(body[i + 1 : i + 3], 16)))
                i += 3
            else:
                out.append(esc)
                i += 1
        return "".join(out)

    def parse_value(self):
        tok = self._peek()
        if tok is None:
            raise ValueError("Unexpected end of JS input")
        kind, val = tok
        if kind == "punct" and val == "[":
            return self._parse_array()
        if kind == "punct" and val == "{":
            return self._parse_object()
        val_out = self._parse_atom()
        while (nxt := self._peek()) and nxt == ("punct", "+"):
            self._next()
            rhs = self._parse_atom()
            val_out = str(val_out) + str(rhs)
        return val_out

    def _parse_atom(self):
        kind, val = self._next()
        if kind == "str":
            return self._unquote(val)
        if kind == "num":
            return float(val) if "." in val else int(val)
        if kind == "ident":
            if val == "true":
                return True
            if val == "false":
                return False
            if val in ("null", "undefined"):
                return None
            if val in self.consts:
                return self.consts[val]
            raise ValueError(f"Unknown JS identifier: {val}")
        raise ValueError(f"Unexpected JS atom: {kind} {val!r}")

    def _parse_array(self) -> list:
        self._next()  # [
        items = []
        while True:
            nxt = self._peek()
            if nxt is None:
                raise ValueError("Unterminated JS array")
            if nxt == ("punct", "]"):
                self._next()
                return items
            items.append(self.parse_value())
            nxt = self._peek()
            if nxt == ("punct", ","):
                self._next()
            elif nxt != ("punct", "]"):
                raise ValueError(f"Expected ',' or ']' in array, got {nxt}")

    def _parse_object(self) -> dict:
        self._next()  # {
        obj: dict[str, object] = {}
        while True:
            nxt = self._peek()
            if nxt is None:
                raise ValueError("Unterminated JS object")
            if nxt == ("punct", "}"):
                self._next()
                return obj
            k_kind, k_val = self._next()
            if k_kind == "ident":
                key = k_val
            elif k_kind == "str":
                key = self._unquote(k_val)
            else:
                raise ValueError(f"Invalid JS object key: {k_kind} {k_val!r}")
            colon = self._next()
            if colon != ("punct", ":"):
                raise ValueError(f"Expected ':' after key {key!r}, got {colon}")
            obj[key] = self.parse_value()
            nxt = self._peek()
            if nxt == ("punct", ","):
                self._next()
            elif nxt != ("punct", "}"):
                raise ValueError(f"Expected ',' or '}}' in object, got {nxt}")


def extract_packs_literal(html: str) -> tuple[str, list[dict]]:
    consts: dict[str, str] = {}
    for m in re.finditer(r'const\s+([A-Z0-9_]+)\s*=\s*"([^"]*)"\s*;', html):
        consts[m.group(1)] = m.group(2)
    base_url = consts.get("BASE_URL", "https://download.henrikomagnifico.dev").rstrip("/")

    m = re.search(r"const\s+PACKS\s*=\s*(\[)", html)
    if not m:
        raise ValueError("Could not locate `const PACKS = [` in portal HTML")
    start = m.start(1)
    # Find matching closing bracket of PACKS array while respecting strings/comments
    depth = 0
    i = start
    in_str: str | None = None
    while i < len(html):
        ch = html[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
        else:
            if ch in ('"', "'"):
                in_str = ch
            elif html.startswith("//", i):
                nl = html.find("\n", i)
                i = len(html) if nl == -1 else nl
            elif html.startswith("/*", i):
                endc = html.find("*/", i + 2)
                i = len(html) if endc == -1 else endc + 1
            elif ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    literal = html[start : i + 1]
                    packs = _JSParser(literal, consts).parse_value()
                    return base_url, packs
        i += 1
    raise ValueError("Unterminated `const PACKS = [` array in portal HTML")


def url_for(base_url: str, file_path: str) -> str:
    if re.match(r"^https?://", file_path, re.IGNORECASE):
        return file_path
    parts = [quote(p, safe="") for p in file_path.lstrip("/").split("/")]
    return f"{base_url}/{'/'.join(parts)}"


def load_local_pins() -> list[dict]:
    hd_vars = yaml.safe_load((VARS_DIR / "hd_textures.yml").read_text())
    dusk_vars = yaml.safe_load((VARS_DIR / "dusk.yml").read_text())

    pins: list[dict] = []
    for entry in hd_vars.get("dg_hd_texture_packs") or []:
        if "portal_name" not in entry:
            continue
        pins.append(
            {
                "slug": entry["slug"],
                "role": f"install_hd_textures ({entry.get('emu', 'dolphin')})",
                "portal_name": entry["portal_name"],
                "portal_variant": entry.get("portal_variant", "4K"),
                "version": str(entry["version"]),
                "portal_file": entry["portal_file"],
            }
        )
    for entry in hd_vars.get("dg_henriko_staged_only_packs") or []:
        pins.append(
            {
                "slug": entry["slug"],
                "role": f"staged ({entry.get('target_note', 'nas')})",
                "portal_name": entry["portal_name"],
                "portal_variant": entry.get("portal_variant", "4K"),
                "version": str(entry["version"]),
                "portal_file": entry["portal_file"],
            }
        )
    if dusk_vars.get("dg_dusk_textures_portal_name"):
        pins.append(
            {
                "slug": "twilight-princess-dusklight",
                "role": "install_dusk",
                "portal_name": dusk_vars["dg_dusk_textures_portal_name"],
                "portal_variant": dusk_vars.get("dg_dusk_textures_portal_variant", "4K (Dusklight Version)"),
                "version": str(dusk_vars["dg_dusk_textures_version"]),
                "portal_file": dusk_vars["dg_dusk_textures_portal_file"],
            }
        )
    return pins


def select_variant(ver_entry: dict, wanted_label: str) -> tuple[str, str]:
    files = ver_entry.get("files") or []
    if not files:
        return str(ver_entry.get("file", "")), str(ver_entry.get("size", ""))
    for f in files:
        if f.get("label") == wanted_label:
            return str(f.get("file", "")), str(f.get("size", ""))
    raise KeyError(
        f"Variant {wanted_label!r} not found in {[f.get('label') for f in files]}"
    )


def normalize_name(name: str) -> str:
    return name.replace("\u2019", "'").strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default=DEFAULT_PORTAL_URL, help="Portal page URL")
    ap.add_argument("--html", type=Path, help="Read portal HTML from local file instead of network")
    ap.add_argument("--no-fail", action="store_true", help="Exit 0 even when updates or new packs are found")
    args = ap.parse_args()

    if args.html:
        html = args.html.read_text(encoding="utf-8")
    else:
        req = Request(args.url, headers={"User-Agent": "Mozilla/5.0 (distrobox-gaming update check)"})
        with urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="replace")

    base_url, packs = extract_packs_literal(html)
    portal_by_name = {normalize_name(str(p["name"])): p for p in packs}
    local_pins = load_local_pins()

    rc = 0
    covered_portal_names: set[str] = set()
    counts = {"CURRENT": 0, "OUTDATED": 0, "NEW_PACK": 0, "ERROR": 0}

    print(f"henriko-texture-packs ({args.url}):")
    for pin in local_pins:
        pname = normalize_name(pin["portal_name"])
        covered_portal_names.add(pname)
        pack = portal_by_name.get(pname)
        if not pack:
            print(f"  ERROR      {pin['slug']:<30} portal card {pname!r} not found")
            counts["ERROR"] += 1
            rc = 1
            continue

        versions = pack.get("versions") or []
        pub = next((v for v in versions if not v.get("early")), None)
        early = versions[0] if versions and versions[0].get("early") else None
        early_note = ""
        if early:
            pub_date = f", public {early['publicDate']}" if early.get("publicDate") else ""
            early_note = f"  [early-access locked: {early['version']}{pub_date}]"

        if not pub:
            print(f"  CURRENT    {pin['slug']:<30} {pin['version']} (no public version on portal){early_note}")
            counts["CURRENT"] += 1
            continue

        try:
            pub_file, pub_size = select_variant(pub, pin["portal_variant"])
        except KeyError as exc:
            print(f"  ERROR      {pin['slug']:<30} {exc}")
            counts["ERROR"] += 1
            rc = 1
            continue

        pub_ver = str(pub["version"])
        dl_url = url_for(base_url, pub_file)
        if pub_ver == pin["version"] and pub_file == pin["portal_file"]:
            print(f"  CURRENT    {pin['slug']:<30} {pub_ver:<8} ({pin['role']}){early_note}")
            counts["CURRENT"] += 1
        else:
            print(
                f"  OUTDATED   {pin['slug']:<30} {pin['version']} -> {pub_ver} ({pub_size})  {dl_url}{early_note}"
            )
            counts["OUTDATED"] += 1
            rc = 1

    for pname, pack in portal_by_name.items():
        if pname in covered_portal_names:
            continue
        versions = pack.get("versions") or []
        pub = next((v for v in versions if not v.get("early")), None)
        if not pub:
            continue
        counts["NEW_PACK"] += 1
        rc = 1
        print(f"  NEW_PACK   {pname:<30} {pub.get('version')}  {pack.get('info', '')}")

    summary = ", ".join(f"{k}={v}" for k, v in counts.items() if v)
    print(f"Summary: {summary}")
    if rc != 0:
        print(
            "Update pins + SHA256 in ansible/group_vars/all/{hd_textures,dusk}.yml, "
            "then run: (cd ansible && ansible-playbook install-hd-textures.yml install-dusk.yml)",
            file=sys.stderr,
        )
    return 0 if args.no_fail else rc


if __name__ == "__main__":
    sys.exit(main())
