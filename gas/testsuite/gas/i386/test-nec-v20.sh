#!/bin/sh
# Test the opt-in NEC V20/V30 byte encoders without executing guest code.
set -eu
: "${AS:=as}"
: "${OBJCOPY:=objcopy}"
config=$(CDPATH= cd -- "$(dirname "$0")/../../../config" && pwd)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/gas-nec-v20.XXXXXX")
trap 'rm -rf "$tmp"' 0
trap 'exit 1' HUP INT TERM
cat > "$tmp/probe.s" <<'EOF'
.code16
.arch i186
.include "nec-v20.inc"
.text
nec_v20_add4s
nec_v20_sub4s
nec_v20_cmp4s
nec_v20_rol4 0
nec_v20_rol4 7
nec_v20_ror4 0
nec_v20_ror4 7
nec_v20_brkem 0
nec_v20_brkem 255
EOF
$AS --32 --fatal-warnings -I "$config" -o "$tmp/probe.o" "$tmp/probe.s"
$OBJCOPY -O binary -j .text "$tmp/probe.o" "$tmp/probe.bin"
bytes=$(od -An -v -tx1 "$tmp/probe.bin" | tr -d '[:space:]')
test "$bytes" = 0f200f220f260f28c00f28c70f2ac00f2ac70fff000fffff
for op in 'nec_v20_rol4 -1' 'nec_v20_ror4 8' 'nec_v20_brkem -1' 'nec_v20_brkem 256'; do
    printf '.code16\n.include "nec-v20.inc"\n%s\n' "$op" > "$tmp/bad.s"
    if $AS --32 --fatal-warnings -I "$config" -o "$tmp/bad.o" "$tmp/bad.s" 2>"$tmp/bad.log"; then
        echo "Unexpectedly accepted $op" >&2
        exit 1
    fi
    grep -q 'NEC V20' "$tmp/bad.log"
done
printf '.code16\nnec_v20_add4s\n' > "$tmp/no-include.s"
if $AS --32 -o "$tmp/no-include.o" "$tmp/no-include.s" 2>"$tmp/no-include.log"; then
    echo 'NEC macro unexpectedly available without include' >&2
    exit 1
fi
echo 'NEC V20/V30 encoding checks passed'
