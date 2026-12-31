#!/usr/bin/env python3
# Exercise actual architecture-selection and compatibility routines without
# requiring an ARM64e build host.
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
cpu = (root / "bfd/cpu-aarch64.c").read_text()
mach = (root / "bfd/mach-o.c").read_text()
header = (root / "bfd/bfd-in2.h").read_text()
defs = "\n".join(re.findall(r"^#define bfd_mach_aarch64[^\n]*", header, re.M))
compat = cpu[cpu.index("static const bfd_arch_info_type *\ncompatible"):
             cpu.index("/* Figure out if llp64 is default */")]
case = mach[mach.index("    case BFD_MACH_O_CPU_TYPE_ARM64:", mach.index(
    "bfd_mach_o_convert_architecture (bfd_mach_o_cpu_type")):]
case = case[:case.index("      break;") + len("      break;")]
fixture = r'''
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <strings.h>
#include <string.h>
enum bfd_architecture { bfd_arch_unknown, bfd_arch_aarch64 };
typedef struct bfd_arch_info {
  enum bfd_architecture arch;
  unsigned long mach;
  const char *printable_name;
  bool the_default;
} bfd_arch_info_type;
#define BFD_MACH_O_CPU_TYPE_ARM64 0x0100000c
#define BFD_MACH_O_CPU_SUBTYPE_MASK 0xff000000U
#define BFD_MACH_O_CPU_SUBTYPE_ARM64E 2
'''
main = r'''
int main(void) {
  bfd_arch_info_type a = { bfd_arch_aarch64, bfd_mach_aarch64, "aarch64", true };
  bfd_arch_info_type e = { bfd_arch_aarch64, bfd_mach_aarch64_arm64e, "aarch64:arm64e", false };
  bfd_arch_info_type r = { bfd_arch_aarch64, bfd_mach_aarch64_8R, "aarch64:armv8-r", false };
  bfd_arch_info_type i = { bfd_arch_aarch64, bfd_mach_aarch64_ilp32, "aarch64:ilp32", false };
  bfd_arch_info_type l = { bfd_arch_aarch64, bfd_mach_aarch64_llp64, "aarch64:llp64", false };
  assert (scan (&e, "arm64e") && scan (&e, "aarch64:arm64e"));
  assert (!scan (&a, "arm64e") && !scan (&e, "aarch64"));
  assert (compatible (&a, &e) == &e && compatible (&e, &a) == &e);
  assert (compatible (&e, &e) == &e);
  assert (!compatible (&e, &r) && !compatible (&r, &e));
  assert (!compatible (&e, &i) && !compatible (&e, &l));
  for (uint32_t capability = 0; capability < 256; ++capability) {
    for (uint32_t subtype = 0; subtype < 3; ++subtype) {
      enum bfd_architecture type = bfd_arch_unknown;
      unsigned long machine = 999;
      convert ((capability << 24) | subtype, &type, &machine);
      assert (type == bfd_arch_aarch64);
      assert (machine == (subtype == 2 ? bfd_mach_aarch64_arm64e : bfd_mach_aarch64));
    }
  }
  return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    src, exe = Path(tmp) / "arch.c", Path(tmp) / "arch"
    src.write_text(fixture + defs + "\n" + compat +
                   "\nstatic void convert(uint32_t msubtype, enum bfd_architecture *type,"
                   "unsigned long *subtype) { switch (BFD_MACH_O_CPU_TYPE_ARM64) {\n" +
                   case + "\n} }\n" + main)
    subprocess.run(shlex.split(os.environ.get("CC", "cc")) +
                   ["-std=c11", "-Wall", "-Wextra", "-Werror", str(src), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print("768 ARM64 subtype/capability combinations and ABI compatibility checks passed")
