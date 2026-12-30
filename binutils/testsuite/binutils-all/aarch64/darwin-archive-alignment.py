#!/usr/bin/env python3
"""Verify GNU ar writes Darwin-compatible maps and exact, aligned objects."""
import pathlib
import runpy
import struct
import subprocess
import sys
import tempfile

fixture = runpy.run_path(str(pathlib.Path(__file__).with_name(
    'arm64e-macho-relocs.py')))['fixture']


def members(root):
    objects = {}
    for i, name in enumerate(('a.o', 'long member with spaces.o', 'third.o')):
        path = root / name
        fixture(path, subtype=0 if i == 2 else 0x80000002,
                flags=0x0E if i == 2 else 0xBE)
        data = bytearray(path.read_bytes())
        sym_offset = struct.unpack_from('<I', data, 192)[0]
        str_offset = struct.unpack_from('<I', data, 200)[0]
        # Make the indexed symbol external and defined in section one.
        data[sym_offset + 4:sym_offset + 6] = b'\x0f\x01'
        data[str_offset + 1:str_offset + 8] = f'_sym{i:03d}'.encode()
        data.extend(b'\0' * i)
        path.write_bytes(data)
        objects[name] = (bytes(data), f'_sym{i:03d}')
    return objects


def verify(path, objects):
    data = path.read_bytes()
    assert data.startswith(b'!<arch>\n')
    offset = 8
    index = {}
    found = {}
    while offset < len(data):
        start = offset
        hdr = data[offset:offset + 60]
        assert len(hdr) == 60 and hdr[58:] == b'`\n'
        size = int(hdr[48:58])
        name = hdr[:16].rstrip()
        offset += 60
        ext = 0
        if name.startswith(b'#1/'):
            ext = int(name[3:])
            name = data[offset:offset + ext].split(b'\0', 1)[0]
        payload = offset + ext
        assert payload % 8 == 0, (name, payload)
        end = offset + size
        assert end <= len(data)
        if name == b'__.SYMDEF':
            count = struct.unpack_from('<I', data, payload)[0]
            strings = payload + 4 + count + 4
            assert count % 8 == 0
            for pos in range(payload + 4, payload + 4 + count, 8):
                strx, member_offset = struct.unpack_from('<2I', data, pos)
                symbol = data[strings + strx:end].split(b'\0', 1)[0].decode()
                index[symbol] = member_offset
        else:
            decoded = name.decode()
            expected, symbol = objects[decoded]
            assert data[payload:end] == expected, decoded
            found[symbol] = start
        offset = end + (size & 1)
    assert index == found == {symbol: found[symbol] for _, symbol in objects.values()}
    assert offset == len(data)


def main():
    ar, ranlib = sys.argv[1:]
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        objects = members(root)
        archive = root / 'arm64e.a'
        subprocess.run([ar, 'rcsD', str(archive), *map(str, (root / name for name in objects))], check=True)
        verify(archive, objects)
        original = archive.read_bytes()
        subprocess.run([ranlib, '-D', str(archive)], check=True)
        verify(archive, objects)
        assert archive.read_bytes() == original
        # Reopen an existing archive with an extended-name map and replace a
        # long-name member.  Its exact contents and updated index must survive.
        longname = 'long member with spaces.o'
        replacement = root / longname
        replacement.write_bytes(objects[longname][0] + b'\0\0\0')
        objects[longname] = (replacement.read_bytes(), objects[longname][1])
        subprocess.run([ar, 'rD', str(archive), str(replacement)], check=True)
        verify(archive, objects)
    print('Darwin archive alignment, symbol index, exact members and deterministic reindex passed')


if __name__ == '__main__':
    main()
