#!/usr/bin/env sh
# Check the repo-managed, upstream-pinned EMULATOR & TOOL releases for updates.
#
# `update-gaming` (inside the box) updates pacman + AUR + RetroArch, but it does
# NOT touch the emulators/tools pinned by sha256 in ansible/group_vars/all/ —
# rpcs3, xbased, ymir, supermodel, fritchii, and eden-cheats-manager.
#
# Report-only: compares the pinned asset name in group_vars against the current
# upstream GitHub release and prints OK / OUTDATED. Uses GITHUB_TOKEN or
# `gh auth token` via process env (never CLI args) to avoid 60/hr rate limits.
set -eu

here="$(cd "$(dirname "$0")" && pwd)"
gv="$here/../ansible/group_vars/all"

gh_token="${GITHUB_TOKEN:-}"
if [ -z "$gh_token" ] && command -v gh >/dev/null 2>&1; then
  gh_token="$(MISE_QUIET=1 gh auth token 2>/dev/null | tail -n1 || true)"
fi
export GH_SWEEP_TOKEN="$gh_token"

pin_of() { # <yml-file> <key>
  python3 - "$gv/$1" "$2" <<'PY'
import re, sys, yaml
with open(sys.argv[1], encoding="utf-8") as fh:
    d = yaml.safe_load(fh)
val = str(d[sys.argv[2]])
print(re.sub(r"\{\{\s*(\w+)\s*\}\}", lambda m: str(d[m.group(1)]), val))
PY
}

latest_asset() { # <api-url> <suffix> <substr>
  python3 - "$1" "$2" "$3" <<'PY'
import json, os, re, sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

url, suffix, flt = sys.argv[1], sys.argv[2], sys.argv[3]
headers = {"Accept": "application/vnd.github+json", "User-Agent": "distrobox-gaming-emu-sweep"}
tok = os.environ.get("GH_SWEEP_TOKEN", "").strip()
if re.fullmatch(r"(?:gh[opsur]_|github_pat_)[A-Za-z0-9_]+", tok):
    headers["Authorization"] = f"Bearer {tok}"
try:
    with urlopen(Request(url, headers=headers), timeout=25) as resp:
        d = json.load(resp)
except (HTTPError, URLError, TimeoutError, OSError, ValueError):
    print("")
    sys.exit(0)
names = [
    a["name"] for a in d.get("assets", [])
    if a["name"].endswith(suffix) and flt in a["name"] and "-dbg-" not in a["name"]
]
print(names[0] if names else "")
PY
}

rc=0
report() { # <name> <pinned> <latest>
  if [ -z "$3" ]; then printf '  ?  %-20s pin %s (could not read upstream)\n' "$1" "$2"; rc=1; return; fi
  if [ "$2" = "$3" ]; then printf '  ✓  %-20s %s\n' "$1" "$2"
  else printf '  ↑  %-20s OUTDATED: %s -> %s\n' "$1" "$2" "$3"; rc=1; fi
}

echo "emulator-appimage-updates:"
report rpcs3               "$(pin_of rpcs3.yml dg_rpcs3_asset_name)"                              "$(latest_asset 'https://api.github.com/repos/RPCS3/rpcs3-binaries-linux/releases/latest' '.AppImage' 'linux64')"
report xbased              "$(pin_of xbased.yml dg_xbased_asset_name)"                            "$(latest_asset 'https://api.github.com/repos/crazyriddler/xbased/releases/latest' '.AppImage' 'x86_64')"
report ymir                "$(pin_of ymir.yml dg_ymir_asset_name)"                                "$(latest_asset 'https://api.github.com/repos/ymir-emu/Ymir/releases/latest' '.tar.xz' 'linux-x86_64-AVX2')"
report supermodel          "$(pin_of supermodel.yml dg_supermodel_asset_name)"                    "$(latest_asset 'https://api.github.com/repos/trzy/Supermodel/releases/latest' '-linux.tar.gz' 'supermodel-')"
report fritchii            "$(pin_of lichii.yml dg_fritchii_asset_name)"                          "$(latest_asset 'https://api.github.com/repos/Frizti/Fritchii/releases/latest' '-Linux-x86_64.tar.gz' 'Fritchii-')"
report eden-cheats-manager "$(pin_of eden_cheats_manager.yml dg_eden_cheats_manager_asset_name)"  "$(latest_asset 'https://api.github.com/repos/ChrisA95G/eden-cheats-manager/releases/latest' '.AppImage' 'amd64')"

if [ "$rc" -ne 0 ]; then
  echo "Bump the pin (asset name + version + sha256 from the GitHub asset digest) in" >&2
  echo "ansible/group_vars/all/<emu>.yml, then run the matching playbook." >&2
fi
exit "$rc"
