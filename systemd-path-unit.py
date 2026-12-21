#!/usr/bin/env python3
"""Convert absolute Linux mount paths to escaped systemd mount unit names"""
import json
import sys

jsonl = sys.argv[1:2] == ['--jsonl']
if jsonl:
    del sys.argv[1]

if sys.argv[1:] in (["-h"], ["--help"]):
    print("Usage: python3 systemd-path-unit.py [--jsonl] /PATH [/PATH ...]")
    print(__doc__)
    print('Use --jsonl first for one JSON object per result.')
    print('Preview the unit name for an absolute path. Slashes become hyphens and literal hyphens are escaped. Does not resolve symlinks or install units.')
    print('Example: python3 systemd-path-unit.py /mnt/backup-disk')
    sys.exit(0)

if not sys.argv[1:]:
    sys.exit('Provide at least one absolute path')
units = []
for path in sys.argv[1:]:
    parts = [part for part in path.split('/') if part and part!='.']
    if not path.startswith('/') or '..' in parts:
        sys.exit('Use a normalized absolute path without ..')
    chars = '/'.join(parts).encode('utf8')
    name = ''
    for i,b in enumerate(chars):
        c = chr(b)
        if c=='/':
            name += '-'
        elif c.isascii() and (c.isalnum() or c in ':_' or (c=='.' and i)):
            name += c
        else:
            name += f'\\x{b:02x}'
    unit = (name or '-') + '.mount'
    if len(unit) > 255:
        sys.exit('Escaped mount unit exceeds 255 bytes')
    units.append(unit)
for path, unit in zip(sys.argv[1:], units):
    if jsonl:
        print(json.dumps({
            'path': path,
            'unit': unit,
        }, allow_nan=False))
    else:
        print(unit)
