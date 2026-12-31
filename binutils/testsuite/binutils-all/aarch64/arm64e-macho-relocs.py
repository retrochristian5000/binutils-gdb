#!/usr/bin/env python3
"""Check BFD ARM64e object inspection and lossless relocation copying.

Run with the absolute paths to GNU objdump and objcopy built with the
mach-o-arm64 target.  No Apple SDK or executable ARM64e host is needed.
"""
import pathlib
import struct
import subprocess
import sys
import tempfile


def fixture(path, *, subtype=0x80000002, flags=0xBE, symbol=0):
    # ARM64_RELOC_AUTHENTICATED_POINTER: type 11, extern, length 3, !pcrel.
    # Pointer authentication metadata: key DB, address diversity,
    # discriminator 0x1234, signed addend -4.
    value = 0x80071234FFFFFFFC
    data_offset = 32 + 152 + 24
    reloc_offset = data_offset + 16
    sym_offset = reloc_offset + 16
    str_offset = sym_offset + 16
    strings = b'\0_target\0'
    header = struct.pack('<8I', 0xFEEDFACF, 0x0100000C, subtype,
                         1, 2, 176, 0, 0)
    seg = struct.pack('<II16s4Q4I', 0x19, 152, b'', 0, 16,
                      data_offset, 16, 7, 7, 1, 0)
    sec = struct.pack('<16s16s2Q8I', b'__data', b'__DATA', 0, 16,
                      data_offset, 3, reloc_offset, 2, 0, 0, 0, 0)
    symtab = struct.pack('<6I', 2, 24, sym_offset, 1, str_offset,
                         len(strings))
    # Relocations are in descending address order.
    records = struct.pack('<4I', 8, (flags << 24) | symbol, 0, 0x0E000000)
    nlist = struct.pack('<IBBHQ', 1, 1, 0, 0, 0)
    path.write_bytes(header + seg + sec + symtab
                     + struct.pack('<2Q', 0, value) + records + nlist
                     + strings)
    return value


def inspect(path):
    contents = path.read_bytes()
    header = struct.unpack_from('<8I', contents)
    assert header[0] == 0xFEEDFACF
    assert header[1] == 0x0100000C
    off = 32
    for _ in range(header[4]):
        cmd, size = struct.unpack_from('<2I', contents, off)
        if cmd == 0x19:
            for i in range(struct.unpack_from('<I', contents, off + 64)[0]):
                start = off + 72 + i * 80
                name, _, _, sz, data, _, reloc, count = struct.unpack_from(
                    '<16s16s2Q4I', contents, start)
                if name.rstrip(b'\0') == b'__data':
                    return (header[2], contents[data:data + sz],
                            [struct.unpack_from('<2I', contents, reloc + j * 8)
                             for j in range(count)])
        off += size
    raise AssertionError('missing data section')


def run(*args):
    return subprocess.run(args, text=True, capture_output=True)


def main():
    objdump, objcopy = sys.argv[1:]
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        source, copied = root / 'auth.o', root / 'copy.o'
        fixture(source)
        result = run(objdump, '-r', str(source))
        assert result.returncode == 0, result.stderr
        assert 'AUTHENTICATED_POINTER' in result.stdout, result.stdout
        assert '_target' in result.stdout, result.stdout
        result = run(objdump, '-f', str(source))
        assert 'architecture: aarch64:arm64e' in result.stdout, result.stdout
        result = run(objcopy, str(source), str(copied))
        assert result.returncode == 0, result.stderr
        assert inspect(source) == inspect(copied), (inspect(source), inspect(copied))
        # The writer must preserve the existing ARM64 relocation forms,
        # and plain ARM64 files must not be relabelled as ARM64e.
        for i, flags in enumerate((0x08, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E,
                                   0x0F, 0x1C, 0x1E, 0x2D, 0x3D,
                                   0x4C, 0x5D, 0x6C, 0x7D, 0x8D, 0x9C)):
            ordinary = root / f'ordinary-{i}.o'
            ordinary_copy = root / f'ordinary-{i}-copy.o'
            fixture(ordinary, subtype=0, flags=flags)
            result = run(objcopy, str(ordinary), str(ordinary_copy))
            assert result.returncode == 0, result.stderr
            assert inspect(ordinary) == inspect(ordinary_copy), flags
        # Thread-local Mach-O references must remain distinct from GOT and
        # ordinary page relocations, on both arm64 and arm64e.
        for subtype in (0, 0x80000002, 0x81000002):
            for flags, name in ((0x8D, 'TLVP_LOAD_PAGE21'),
                                (0x9C, 'TLVP_LOAD_PAGEOFF12')):
                tlv = root / f'tlv-{subtype}-{flags}.o'
                copied = root / 'tlv-copy.o'
                fixture(tlv, subtype=subtype, flags=flags)
                result = run(objdump, '-r', str(tlv))
                assert result.returncode == 0 and name in result.stdout, result.stderr
                result = run(objcopy, str(tlv), str(copied))
                assert result.returncode == 0 and inspect(tlv) == inspect(copied), result.stderr
        # A universal Mach-O file may contain both slices; inspect their
        # actual architecture independently in either order.
        for order in ((0, 0x81000002), (0x81000002, 0)):
            fat = root / 'universal.o'
            blobs = []
            for index, subtype in enumerate(order):
                thin = root / f'thin-{index}.o'
                fixture(thin, subtype=subtype, flags=0x8D)
                blobs.append(thin.read_bytes())
            for magic, slots in ((0xCAFEBABE, (4096, 8192)),
                                 (0xCAFEBABF, (4096, 8192)),
                                 (0xCAFEBABF, (4096, 2**32 + 8192))):
                header = struct.pack('>2I', magic, 2)
                for subtype, slot, blob in zip(order, slots, blobs):
                    if magic == 0xCAFEBABF:
                        header += struct.pack('>IIQQII', 0x0100000C, subtype,
                                              slot, len(blob), 12, 0)
                    else:
                        header += struct.pack('>5I', 0x0100000C, subtype,
                                              slot, len(blob), 12)
                # A sparse file proves the >4 GiB seek without allocating
                # or reading gigabytes of padding.
                with fat.open('wb') as stream:
                    stream.write(header)
                    for slot, blob in zip(slots, blobs):
                        stream.seek(slot)
                        stream.write(blob)
                result = run(objdump, '-f', str(fat))
                assert result.returncode == 0, result.stderr
                assert 'architecture: aarch64:arm64e' in result.stdout, result.stdout
                assert 'architecture: aarch64,' in result.stdout, result.stdout
                result = run(objdump, '-r', str(fat))
                assert result.returncode == 0, result.stderr
                assert result.stdout.count('TLVP_LOAD_PAGE21') == 2, result.stdout
            fat.unlink()
        # Invalid wide offsets must not wrap to the low 32 bits or permit
        # sections outside the actual member/file.
        for entry in ((2**63, 512, 12), (4096, 2**63, 12),
                      (2**32 + 4096, 512, 12), (4097, 512, 12),
                      (4096, 512, 64)):
            offset, size, align = entry
            header = struct.pack('>2I', 0xCAFEBABF, 1)
            header += struct.pack('>IIQQII', 0x0100000C, 0x81000002,
                                  offset, size, align, 0)
            fat.write_bytes(header + bytes(4096-len(header)) + blobs[0])
            result = run(objdump, '-f', str(fat))
            assert result.returncode != 0, (entry, result.stdout, result.stderr)
        for addend in (0, 1, 0x7fffff, 0x800000, 0xffffff):
            source = root / f'addend-{addend}.o'
            copied = root / f'addend-{addend}-copy.o'
            fixture(source, flags=0xA4, symbol=addend)
            result = run(objcopy, str(source), str(copied))
            assert result.returncode == 0, result.stderr
            assert inspect(source) == inspect(copied), addend
        for i, (flags, symbol) in enumerate([(0xBC, 0), (0xBF, 0),
                                              (0xB6, 0), (0xBE, 1),
                                              (0x85, 0), (0x8C, 0),
                                              (0x8F, 0), (0x8D, 1),
                                              (0x94, 0), (0x9D, 0),
                                              (0x9E, 0), (0x9C, 1)]):
            malformed = root / f'bad-{i}.o'
            fixture(malformed, flags=flags, symbol=symbol)
            result = run(objdump, '-r', str(malformed))
            assert result.returncode != 0, (flags, symbol, result.stdout)
        fixture(malformed, subtype=0, flags=0xBE)
        result = run(objdump, '-r', str(malformed))
        assert result.returncode != 0, result.stdout
    print('ARM64/ARM64e architecture, TLVP/authenticated relocation and malformed-input checks passed')


if __name__ == '__main__':
    main()
