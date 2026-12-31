#!/usr/bin/env python3
"""Verify Darwin archives. Pass --large after AR RANLIB for a 4 GiB write."""
import argparse
import os
import pathlib
import runpy
import struct
import subprocess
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
    index = None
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
            assert index is None
            index = {}
            count = struct.unpack_from('<I', data, payload)[0]
            strings = payload + 4 + count + 4
            assert count % 8 == 0
            for pos in range(payload + 4, payload + 4 + count, 8):
                strx, member_offset = struct.unpack_from('<2I', data, pos)
                symbol = data[strings + strx:end].split(b'\0', 1)[0].decode()
                index[symbol] = member_offset
        else:
            decoded = name.decode()
            assert decoded not in found
            assert data[payload:end] == objects[decoded][0], decoded
            found[decoded] = start
        offset = end + (size & 1)
    assert list(found) == list(objects)
    assert index == {symbol: found[name] for name, (_, symbol) in objects.items()
                     if symbol is not None}
    assert offset == len(data)


def check_unindexed_members(ar, ranlib, root, objects):
    # The original fixture only references an undefined symbol.  Its odd
    # length contributes padding even though it contributes no map entry.
    path = root / 'reference.o'
    fixture(path)
    reference = {path.name: (path.read_bytes(), None)}
    mixed = {'a.o': objects['a.o'], **reference, 'third.o': objects['third.o']}
    for name, group in (('empty-index.a', reference), ('mixed.a', mixed)):
        archive = root / name
        subprocess.run([ar, 'rcsD', archive, *(root / key for key in group)], check=True)
        verify(archive, group)
        original = archive.read_bytes()
        subprocess.run([ranlib, '-D', archive], check=True)
        assert archive.read_bytes() == original


def check_unclaimed_bitcode(ar, ranlib, root):
    # Header-only fixtures cannot supply symbols through an LLVM plugin.
    raw = b'BC\xc0\xde'
    wrapped = struct.pack('<5I', 0x0b17c0de, 0, 20, len(raw), 0xffffffff) + raw
    member = root / 'unclaimed.o'
    for kind, data in (('raw', raw), ('wrapped', wrapped)):
        member.write_bytes(data)
        for group, files in (('only', [member]), ('last', [root / 'a.o', member]),
                             ('first', [member, root / 'a.o'])):
            archive = root / f'{kind}-{group}.a'
            subprocess.run([ar, 'rcSD', archive, *files], check=True)
            original = archive.read_bytes()
            for command in ([ranlib, '-D', archive], [ar, 'sD', archive]):
                result = subprocess.run(command, capture_output=True,
                                        env=dict(os.environ, LC_ALL='C'))
                assert result.returncode > 0 and b'LLVM bitcode' in result.stderr
                assert archive.read_bytes() == original


def check_wide_maps(ar, ranlib, archive, objects):
    """Replace the 32-bit map with an independent Darwin ranlib_64 fixture."""
    original = archive.read_bytes()
    entries = struct.unpack_from('<I', original, 80)[0]
    strsize = struct.unpack_from('<I', original, 84 + entries)[0]
    strings = original[88 + entries:88 + entries + strsize]
    members_start = 68 + int(original[56:66])
    for name, length in ((b'__.SYMDEF_64', 0), (b'__.SYMDEF_64', 12),
                         (b'__.SYMDEF_64', 20),
                         (b'__.SYMDEF_64 SORTED', 20)):
        header = bytearray(original[:68])
        field = f'#1/{length}'.encode() if length else name
        header[8:24] = field.ljust(16)
        header[24:36] = b'123'.ljust(12)
        size = length + 16 + 2 * entries + strsize
        header[56:66] = str(size).encode().ljust(10)
        wide = header + (name.ljust(length, b'\0') if length else b'')
        wide += struct.pack('<Q', 2 * entries)
        for pos in range(84, 84 + entries, 8):
            index, offset = struct.unpack_from('<II', original, pos)
            wide += struct.pack('<QQ', index, offset + 68 + size - members_start)
        wide += struct.pack('<Q', strsize) + strings + original[members_start:]
        archive.write_bytes(wide)
        listing = subprocess.check_output([ar, 't', str(archive)], text=True)
        assert listing.splitlines() == list(objects)
        subprocess.run([ranlib, '-D', '-t', str(archive)], check=True)
        wide[24:36] = original[24:36]
        assert archive.read_bytes() == wide
        subprocess.run([ranlib, '-D', str(archive)], check=True)
        assert archive.read_bytes() == original

    # A high word must never be silently dropped from a size or offset.
    for pos in (0, 8, 16, 8 + 2 * entries):
        corrupt = bytearray(wide)
        corrupt[68 + length + pos + 4] = 1
        archive.write_bytes(corrupt)
        result = subprocess.run([ranlib, '-U', '-t', str(archive)], capture_output=True)
        assert result.returncode > 0 and archive.read_bytes() == corrupt
    archive.write_bytes(original)


def check_map_names(ar, ranlib, root, archive, objects):
    # Older sorted maps occupy all 16 bytes of the inline name field.
    original = archive.read_bytes()
    header = bytearray(original[:68])
    header[8:24] = b'__.SYMDEF SORTED'
    header[56:66] = str(int(header[56:66]) - 12).encode().ljust(10)
    inline = header + original[80:]
    count = struct.unpack_from('<I', inline, 68)[0]
    for pos in range(76, 76 + count, 8):
        offset = struct.unpack_from('<I', inline, pos)[0]
        struct.pack_into('<I', inline, pos, offset - 12)
    archive.write_bytes(inline)
    subprocess.run([ranlib, '-D', '-t', archive], check=True)
    subprocess.run([ranlib, '-D', archive], check=True)
    assert archive.read_bytes() == original

    # Ordinary members can share a prefix with the reserved map names.
    for name in ('__.SYMDEF sub.o', '__.SYMDEF_64x.o'):
        member = root / name
        member.write_bytes(objects['a.o'][0])
        test = root / (name + '.a')
        subprocess.run([ar, 'rcSD', test, member], check=True)
        subprocess.run([ranlib, '-D', test], check=True)
        assert subprocess.check_output([ar, 'p', test, name]) == member.read_bytes()


def check_large_archive(ar, ranlib, root, objects):
    # Only the input is sparse.  GNU ar writes the entire output archive.
    first, last = root / 'a.o', root / 'third.o'
    archive = root / 'large.a'
    with first.open('r+b') as stream:
        stream.truncate(1 << 32)
    subprocess.run([ar, 'rcsD', archive, first, last], check=True)
    subprocess.run([ranlib, '-D', '-t', archive], check=True)
    with archive.open('rb') as stream:
        header = stream.read(80)
        assert header[68:] == b'__.SYMDEF_64'
        count, i, a, j, b, size = struct.unpack('<6Q', stream.read(48))
        assert count == 32 and a == 68 + int(header[56:66]) and b > 0xffffffff
        strings = stream.read(size)
        for path, index, offset in ((first, i, a), (last, j, b)):
            data, symbol = objects[path.name]
            assert strings[index:].split(b'\0', 1)[0] == symbol.encode()
            stream.seek(offset)
            length = int(stream.read(60)[3:16])
            assert stream.read(length).rstrip(b'\0') == path.name.encode()
            assert stream.read(len(data)) == data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ar')
    parser.add_argument('ranlib')
    parser.add_argument('--large', action='store_true', help='write a 4 GiB archive')
    options = parser.parse_args()
    ar, ranlib = options.ar, options.ranlib
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        objects = members(root)
        archive = root / 'arm64e.a'
        subprocess.run([ar, 'rcsD', archive, *(root / name for name in objects)], check=True)
        verify(archive, objects)
        original = archive.read_bytes()
        check_unindexed_members(ar, ranlib, root, objects)
        check_unclaimed_bitcode(ar, ranlib, root)
        check_wide_maps(ar, ranlib, archive, objects)
        check_map_names(ar, ranlib, root, archive, objects)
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
        if options.large:
            check_large_archive(ar, ranlib, root, objects)
    print('Darwin alignment, 32/64-bit indexes, exact members, reindex and timestamp checks passed')


if __name__ == '__main__':
    main()
