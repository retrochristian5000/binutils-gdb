#!/usr/bin/env python3
"""Verify GNU ar writes Darwin-compatible maps and exact, aligned objects."""
import os
import pathlib
import runpy
import struct
import subprocess
import sys
import tempfile
import time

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
        # Touch only the date of an existing Darwin index; preserve all
        # member bytes and the complete symbol table.
        date = slice(24, 36)
        assert int(original[date]) == 0
        os.utime(archive, (1000000000, 1000000000))
        subprocess.run([ranlib, '-U', '-t', str(archive)], check=True)
        touched = archive.read_bytes()
        assert int(touched[date]) >= int(time.time()) - 1
        assert touched[:24] + touched[36:] == original[:24] + original[36:]
        verify(archive, objects)
        mtime = archive.stat().st_mtime_ns
        subprocess.run([ranlib, '-U', '-t', str(archive)], check=True)
        assert archive.read_bytes() == touched
        assert archive.stat().st_mtime_ns == mtime
        subprocess.run([ranlib, '-D', '-t', str(archive)], check=True)
        assert archive.read_bytes() == original
        subprocess.run([ranlib, '-U', '-t', str(archive)], check=True,
                       env=dict(os.environ, SOURCE_DATE_EPOCH='1234567890'))
        assert int(archive.read_bytes()[date]) == 1234567950
        subprocess.run([ranlib, '-D', '-t', str(archive)], check=True)
        for args in (['-D'], ['-t'], ['--invalid-option', str(archive)]):
            assert subprocess.run([ranlib, *args], capture_output=True).returncode != 0
        # Reject an oversized string table or an unterminated symbol
        # name, rather than indexing bytes outside the Darwin map.
        mapdata = 80  # 8-byte magic + 60-byte header + 12-byte map name.
        count = struct.unpack_from('<I', original, mapdata)[0]
        pos = mapdata + 4 + count
        for kind in ('size', 'nul'):
            malformed = root / f'malformed-{kind}.a'
            corrupt = bytearray(original)
            if kind == 'size':
                struct.pack_into('<I', corrupt, pos, 0xffffffff)
            else:
                n = struct.unpack_from('<I', corrupt, pos)[0]
                corrupt[pos + 4:pos + 4 + n] = b'X' * n
            malformed.write_bytes(corrupt)
            assert subprocess.run([ranlib, '-U', '-t', str(malformed)],
                                  capture_output=True).returncode != 0
            assert malformed.read_bytes() == corrupt
        # Reopen an existing archive with an extended-name map and replace a
        # long-name member.  Its exact contents and updated index must survive.
        longname = 'long member with spaces.o'
        replacement = root / longname
        replacement.write_bytes(objects[longname][0] + b'\0\0\0')
        objects[longname] = (replacement.read_bytes(), objects[longname][1])
        subprocess.run([ar, 'rD', str(archive), str(replacement)], check=True)
        verify(archive, objects)
    print('Darwin alignment, index, exact members, deterministic reindex and timestamp checks passed')


if __name__ == '__main__':
    main()
