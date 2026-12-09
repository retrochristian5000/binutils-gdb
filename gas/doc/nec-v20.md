# NEC V20/V30 native-mode assembly (experimental)

The source-tree include `gas/config/nec-v20.inc` supplies explicitly
named GAS macros for a small subset of the NEC native instruction set.
It is not a new GAS architecture, disassembler mode or CPU emulator.
Use only in a dedicated NEC test fixture, never in an Intel SeaBIOS ROM.

```asm
.code16
.arch i186
.include "nec-v20.inc"
nec_v20_add4s
nec_v20_rol4 3
nec_v20_brkem 0x40
```

Pass `--32 -I /path/to/binutils-gdb/gas/config` to GAS. The i186
setting constrains ordinary Intel mnemonics; the explicitly included
macros emit NEC bytes independently and do not validate the current
code mode. Do not include them in Intel or 32/64-bit sources.

The three packed-decimal string forms take no operands. ROL4 and ROR4
currently accept register numbers 0..7 (AL, CL, DL, BL, AH, CH, DH, BH),
not memory operands. BRKEM accepts an absolute vector 0..255; it does
not implement the 8080-mode decoder. Other NEC extensions are deferred.

Run `sh gas/testsuite/gas/i386/test-nec-v20.sh` with AS and OBJCOPY
pointing to the desired ELF32-capable tools. The test checks bytes,
range rejection, and absence of the macros without the include.

Reference: NEC 16-bit V Series instruction manual, document
U11301EJ5V0UMJ1, fifth edition, September 2000, printed pages
15–16 (ADD4S), 44 (BRKEM), 59–60 (CMP4S), 136 (ROL4),
141 (ROR4), and 157–158 (SUB4S).
https://www.ardent-tool.com/CPU/docs/NEC/V20-V30/v_series.pdf
