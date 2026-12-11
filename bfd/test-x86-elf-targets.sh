#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -e
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
check_target ()
(
    targ=$(sh "$root/config.sub" "$1")
    host64=false
    want64=false
    . "$root/bfd/config.bfd"
    test "$targ_defvec" = "$2"
)
for cpu in i386 i486 i586 i686; do
    for vendor in none unknown pc; do
        check_target "$cpu-$vendor-elf" i386_elf32_vec
    done
done
check_target i586-none-elfiamcu iamcu_elf32_vec
for target in i386-none-aout i686-none-coff; do
    if (targ=$target; host64=false; want64=false; . "$root/bfd/config.bfd") >/dev/null 2>&1; then
        echo "Unexpected obsolete target accepted: $target" >&2
        exit 1
    fi
done
printf '%s\n' 'x86 bare-metal ELF target configuration passed'
