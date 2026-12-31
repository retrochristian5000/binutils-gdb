#!/usr/bin/env python3
"""Exercise the real digest normalizer independently of the target assembler."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

root = Path(__file__).resolve().parents[4]
source = (root / "gas/dwarf2dbg.c").read_text()
fn = source[source.index("static bool\ndwarf2_md5_bytes"):
            source.index("static void\nset_file_md5")]
fixture = r'''
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#define NUM_MD5_BYTES 16
#define LITTLENUM_NUMBER_OF_BITS 16
typedef uint64_t valueT;
enum { O_big, O_constant, O_symbol };
typedef struct { int X_op; int64_t X_add_number; bool X_unsigned, X_extrabit; } expressionS;
static uint16_t generic_bignum[16];
'''
main = r'''
int main(void) {
  unsigned char md5[16];
  const unsigned char expected[16] = {0,0x11,0x22,0x33,0x44,0x55,0x66,0x77,
                                      0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0};
  for (unsigned i = 0; i < 8; i++)
    generic_bignum[i] = expected[14-2*i] * 256 + expected[15-2*i];
  expressionS exp = {O_big, 8, true, false};
  assert (dwarf2_md5_bytes (&exp, md5) && !memcmp (md5, expected, 16));
  exp = (expressionS){O_constant, 1, true, false};
  assert (dwarf2_md5_bytes (&exp, md5) && md5[15] == 1);
  for (unsigned i = 0; i < 15; i++) assert (md5[i] == 0);
  exp.X_add_number = 0;
  assert (dwarf2_md5_bytes (&exp, md5));
  for (unsigned i = 0; i < 16; i++) assert (md5[i] == 0);
  exp = (expressionS){O_constant, -1, false, false};
  assert (!dwarf2_md5_bytes (&exp, md5));
  exp = (expressionS){O_big, 9, true, false};
  assert (!dwarf2_md5_bytes (&exp, md5));
  exp = (expressionS){O_symbol, 0, false, false};
  assert (!dwarf2_md5_bytes (&exp, md5));
  return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    src, exe = Path(tmp) / "md5.c", Path(tmp) / "md5"
    src.write_text(fixture + fn + main)
    subprocess.run(shlex.split(os.environ.get("CC", "cc")) +
                   ["-std=c11", "-Wall", "-Wextra", "-Werror", str(src), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print("MD5 normalization, leading zeros, zero and overflow checks passed")
