#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Exercise shared configure probes without compiling Binutils.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' 0
trap 'exit 1' HUP INT TERM
cd "$tmp"
cp "$root/config/acx.m4" "$root/config/largefile.m4" \
    "$root/config/weakref.m4" "$root/config.guess" "$root/config.sub" .
cat > configure.ac <<'EOF'
AC_INIT([m4-probe-test],[1])
AC_CONFIG_AUX_DIR([.])
AC_PROG_CC
AC_CONFIG_HEADERS([config.h])
m4_include([acx.m4])
m4_include([largefile.m4])
m4_include([weakref.m4])
dnl Keep the fixture independent of plugin implementation.
AC_DEFUN([AC_PLUGINS], [plugins=no])
ACX_HEADER_STDBOOL
GCC_CHECK_ATTRIBUTE_WEAK
ACX_LARGEFILE
AC_MSG_NOTICE([procfs probe: $acx_cv_procfs_lfs])
AC_OUTPUT
EOF
mkdir -p valid/sys invalid/sys
printf '%s\n' '#if _FILE_OFFSET_BITS != 64 || _STRUCTURED_PROC != 1' \
    '#error invalid probe flags' '#endif' > valid/sys/procfs.h
printf '%s\n' '#error incompatible procfs' > invalid/sys/procfs.h
printf '%s\n' '#error broken stdbool header' > invalid/stdbool.h
"${AUTOHEADER:-autoheader}"
"${AUTOCONF:-autoconf}"
build=$(sh ./config.guess)
for kind in valid invalid; do
    CFLAGS="-std=c99 -O2 -Wall -Wextra -Werror" CPPFLAGS="-I$tmp/$kind" \
        ./configure --build="$build" --host=i686-pc-solaris2.11 \
        --target=i686-pc-solaris2.11 > "$kind.log"
    grep -q '^#define HAVE__BOOL 1' config.h
    grep -q '^#define HAVE_ATTRIBUTE_WEAK 1' config.h
    if test "$kind" = valid; then
        grep -q '^#define HAVE_STDBOOL_H 1' config.h
        grep -q 'procfs probe: yes' "$kind.log"
    else
        grep -q '^/\* #undef HAVE_STDBOOL_H \*/' config.h
        grep -q 'procfs probe: no' "$kind.log"
    fi
done
printf '%s\n' 'Shared M4 compiler probe regression passed'
