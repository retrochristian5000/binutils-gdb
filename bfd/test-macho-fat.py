#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the production universal-header reader with bounded BFD I/O."""
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import tempfile

root = Path(__file__).resolve().parent.parent
source = (root / "bfd/mach-o.c").read_text()
reader = source[source.index("typedef struct mach_o_fat_archentry"):
                source.index("/* Set the filename for a fat binary")]
external = (root / "include/mach-o/external.h").read_text()
headers = "\n".join(re.findall(
    r"struct mach_o_fat_(?:header|arch|arch_64)_external\s*\{[^}]*\};", external))
harness = r'''
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#include <inttypes.h>
typedef uint64_t ufile_ptr;
typedef struct { FILE *fp; uint64_t size; struct { void *mach_o_fat_data; } tdata;
                 void *first, *second; } bfd;
typedef int (*bfd_cleanup)(void);
enum { bfd_error_system_call, bfd_error_wrong_format,
       bfd_error_file_too_big, bfd_error_malformed_archive };
static int error = -1;
static void bfd_set_error (int e) {error=e;}
static int bfd_get_error (void) {return error;}
static int bfd_seek (bfd *b,long o,int w) {return fseek(b->fp,o,w);}
static size_t bfd_read (void *p,size_t n,bfd *b) {return fread(p,1,n,b->fp);}
static void *bfd_alloc (bfd *b,size_t n) {
  void *p=malloc(n ? n : 1); if (!b->first) b->first=p; else b->second=p; return p;
}
static void bfd_release (bfd *b,void *p) { (void)p; free(b->second); free(b->first); b->first=b->second=NULL; }
static bool _bfd_mul_overflow (size_t a,size_t b,size_t *p) {
  if (a && b > SIZE_MAX/a) return true;
  *p=a*b;
  return false;
}
static uint32_t bfd_getb32 (const unsigned char *p) {
  return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
}
static uint64_t bfd_getb64 (const unsigned char *p) {
  return (uint64_t)bfd_getb32(p)<<32 | bfd_getb32(p+4);
}
static uint64_t bfd_get_file_size (bfd *b) {return b->size;}
static int _bfd_no_cleanup (void) {return 1;}
'''
main = r'''
int main (int argc,char **argv) {
  if (argc != 3) return 2;
  bfd b={0}; b.fp=fopen(argv[1],"rb"); if(!b.fp) return 2;
  b.size=strtoull(argv[2],NULL,0);
  if (!bfd_mach_o_fat_archive_p(&b)) {fclose(b.fp); return 1;}
  mach_o_fat_data_struct *f=b.tdata.mach_o_fat_data;
  for(unsigned long i=0;i<f->nfat_arch;i++)
    printf("%lx:%lx:%" PRIu64 ":%" PRIu64 "\n",f->archentries[i].cputype,
            f->archentries[i].cpusubtype,(uint64_t)f->archentries[i].offset,
            (uint64_t)f->archentries[i].size);
  bfd_release(&b,b.first); fclose(b.fp); return 0;
}
'''


def blob(magic, entries):
    header = struct.pack(">II", magic, len(entries))
    for cpu, subtype, offset, size, align in entries:
        if magic == 0xCAFEBABF:
            header += struct.pack(">IIQQII", cpu, subtype, offset, size, align, 0)
        else:
            header += struct.pack(">IIIII", cpu, subtype, offset, size, align)
    return header


with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    c, exe, f = tmp / "test.c", tmp / "test", tmp / "fat"
    c.write_text(harness + headers + reader + main)
    subprocess.run(shlex.split(os.environ.get("CC", "cc")) +
                   ["-std=c99", "-Wall", "-Wextra", "-Werror", str(c), "-o", str(exe)], check=True)

    def check(data, size, expected=None):
        f.write_bytes(data)
        result = subprocess.run([str(exe), str(f), str(size)], capture_output=True, text=True)
        if expected is None:
            assert result.returncode == 1, (result.returncode, result.stdout)
        else:
            assert result.returncode == 0, (data.hex(), result.stderr)
            assert result.stdout.splitlines() == expected, result.stdout

    cpu = 0x100000c
    for magic in (0xCAFEBABE, 0xCAFEBABF):
        for size in (0, 32768):
            for first, second in ((4096, 8192), (8192, 4096)):
                entries = [(cpu, 0, first, 512, 12), (cpu, 0x81000002, second, 512, 12)]
                check(blob(magic, entries), size,
                      [f"100000c:0:{first}:512", f"100000c:81000002:{second}:512"])
        for entries in (
            [(cpu, 0, 4096, 4097, 12), (cpu, 2, 8192, 512, 12)],
            [(cpu, 0, 4096, 512, 12), (cpu, 2, 4096, 0, 12)],
            [(cpu, 2, 16, 512, 0)], [(cpu, 2, 4097, 512, 12)],
            [(cpu, 2, 4096, 512, 64)], [(cpu, 2, 8192, 4097, 12)],
        ):
            check(blob(magic, entries), 12288)
        check(blob(magic, [(cpu, 2, 4096, 512, 12)])[:-1], 65536)

    for offset, size in ((2**32 + 4096, 512), (4096, 2**32 + 512),
                         (2**40, 2**35)):
        check(blob(0xCAFEBABF, [(cpu, 0x81000002, offset, size, 12)]),
              offset + size, [f"100000c:81000002:{offset}:{size}"])
        check(blob(0xCAFEBABF, [(cpu, 2, offset, size, 12)]), offset+size-1)
    for offset, size in ((2**63, 0), (2**63-4096, 4096),
                         (2**64-4096, 8192)):
        check(blob(0xCAFEBABF, [(cpu, 2, offset, size, 12)]), 0)
    check(struct.pack(">II", 0xCAFEBABE, 45), 100)  # Java class file
print("Mach-O FAT32/FAT64 ranges, alignment, overlap and large offsets passed")
