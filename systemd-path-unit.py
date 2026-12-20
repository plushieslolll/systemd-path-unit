#!/usr/bin/env python3
"""Convert absolute Linux mount paths to escaped systemd mount unit names"""
import sys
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
    print(unit)
