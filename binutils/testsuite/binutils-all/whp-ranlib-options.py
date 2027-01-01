#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the built archive indexer, including flag-only getopt_long options."""
import pathlib
import subprocess
import sys
import tempfile

ar, ranlib, assembler, nm = (str(pathlib.Path(p).resolve()) for p in sys.argv[1:])

def run(args, expected=0):
    result = subprocess.run(args, text=True, capture_output=True)
    assert (result.returncode == 0) == (expected == 0), (args, result)
    return result.stdout + result.stderr

for option in ("--version", "-v", "-V"):
    assert "GNU ranlib" in run([ranlib, option])
for option in ("--help", "-h"):
    assert "Usage:" in run([ranlib, option])
run([ranlib], 1)
run([ranlib, "--whp-invalid-option"], 1)

with tempfile.TemporaryDirectory() as work:
    archive = str(pathlib.Path(work, "archive.a"))
    source = pathlib.Path(work, "member.s")
    obj = str(pathlib.Path(work, "member.o"))
    source.write_text(".text\n.globl entry\nentry:\n.byte 0\n")
    run([assembler, "-o", obj, str(source)])
    run([ar, "rcS", archive, obj])
    run([ranlib, "-D", archive])
    assert "entry in member.o" in run([nm, "-s", archive])
    run([ranlib, "-U", archive])
    assert "entry in member.o" in run([nm, "-s", archive])
    assert "member.o" in run([ar, "t", archive])
print("Ranlib long and short options, errors and archive indexing passed")
