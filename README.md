# systemd-path-unit

Convert absolute Linux mount paths to escaped systemd mount unit names.

Preview the unit name for an absolute path. Slashes become hyphens and literal hyphens are escaped. Does not resolve symlinks or install units.

## Try it

Requires Python 3.10+ with no third-party packages. Run from the downloaded repository.

```sh
python3 systemd-path-unit.py /mnt/backup-disk
```

```text
mnt-backup\x2ddisk.mount
```

## Test

Run `python3 test_cli.py` to check the command line examples.

## Input notes

The 255-byte unit name limit includes the .mount suffix. Check after escaping because one literal hyphen becomes four ASCII characters.
