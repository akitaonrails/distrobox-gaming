# Proton prefix migration failure: stale `Application Data BACKUP`

## Symptom

A Steam game that previously launched suddenly does **nothing** when you press
Play — no window, no error dialog, the Play button just returns to green after a
moment. Switching the compatibility tool (e.g. default Proton ⇄ GE-Proton)
does **not** help: it fails identically on every Proton version, which rules out
a Proton-version or game-data problem.

Observed on **TMNT: The Cowabunga Collection** (appid 1659600) on 2026-12-15,
but the cause is game-agnostic.

## Cause

When a prefix is opened by a different Proton version than the one that last
touched it, Proton runs a prefix "upgrade". Part of that upgrade normalises the
old Windows layout: it does

```
os.rename("drive_c/users/steamuser/Application Data",
          "drive_c/users/steamuser/Application Data BACKUP")
```

and then recreates `Application Data` as a relative symlink to the canonical
location:

```
Application Data -> ./AppData/Roaming
```

If a **non-empty** `Application Data BACKUP` directory is already present from a
previous interrupted migration, the `os.rename` fails with:

```
OSError: [Errno 39] Directory not empty:
  '.../Application Data' -> '.../Application Data BACKUP'
```

(visible in the prefix's `console-linux.txt`). The exception aborts the whole
launch sequence before the game ever starts — hence "press Play, nothing".

A healthy prefix has `Application Data` as the relative symlink above and **no**
`Application Data BACKUP` directory.

## Fix

Only with the game **not running**, in
`<steamapps>/compatdata/<appid>/pfx/drive_c/users/steamuser/`:

1. **Back up the saves first.** Compare the three possible copies
   (`Application Data/`, `Application Data BACKUP/`, `AppData/Roaming/`) and
   confirm they are byte-identical (`md5sum`) before touching anything. Copy the
   live save folder somewhere safe.
2. Remove the stale `Application Data BACKUP` directory and any non-symlink
   `Application Data` directory.
3. Recreate the canonical symlink:
   ```sh
   ln -s "./AppData/Roaming" "Application Data"
   ```
4. Verify it matches a healthy prefix (`ls -ld "Application Data"` →
   `Application Data -> ./AppData/Roaming`) and that saves are visible through
   it, then press Play with any Proton version.

This is a one-off live-prefix repair; there is no repo artifact for it. It most
often affects games on the removable STEAM / iSCSI drive, whose prefixes this
repo does not manage. Never delete the save data — always confirm an intact copy
exists first.
