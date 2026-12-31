#!/usr/bin/env python3
"""Run against the actual GNU assembler, readelf and objcopy."""
from pathlib import Path
import subprocess
import sys
import tempfile

assembler, readelf, objcopy = sys.argv[1:]
digest = "00112233445566778899aabbccddee00"
with tempfile.TemporaryDirectory() as temp:
    p = Path(temp)
    src = p / "llvm-style.s"
    obj = p / "llvm-style.o"
    src.write_text(f'''
.file 0 "first.c" md5 0x{digest}
.file 0 "first.c" md5 0x{digest}
.file 1 "small.c" md5 0x1
.file 2 "zero.c" md5 0x0
.text
.globl entry
entry:
.loc 0 1 0
nop
.loc 1 1 0
nop
.loc 2 1 0
nop
.addrsig
.addrsig_sym entry
.addrsig_sym only_metadata
.addrsig_sym "quoted-only"
''')
    def run(*args):
        return subprocess.run(args, capture_output=True, text=True)
    result = run(assembler, "--gdwarf-5", "-o", str(obj), str(src))
    assert result.returncode == 0, result.stderr
    result = run(readelf, "-wl", str(obj))
    assert result.returncode == 0 and "0x" + digest in result.stdout, result.stdout
    result = run(objcopy, "--dump-section", ".debug_line=" + str(p / "line"),
                 str(obj), str(p / "copy.o"))
    assert result.returncode == 0, result.stderr
    raw = (p / "line").read_bytes()
    assert bytes.fromhex(digest) in raw and (bytes(15) + b"\x01") in raw
    result = run(readelf, "-SWs", str(obj))
    assert result.returncode == 0, result.stderr
    assert ".llvm_addrsig" not in result.stdout
    assert "only_metadata" not in result.stdout and "quoted-only" not in result.stdout
    for bad in [".addrsig extra", ".addrsig_sym", ".addrsig_sym a,b",
                ".file 1 \"oversize.c\" md5 0x1" + "0"*32,
                '.file 1 "duplicate.c" md5 0x1\n.file 1 "duplicate.c" md5 0x2']:
        src.write_text(bad + "\n")
        result = run(assembler, "--gdwarf-5", "-o", str(obj), str(src))
        assert result.returncode != 0, bad
print("LLVM ELF address-significance compatibility and raw DWARF5 digest checks passed")
