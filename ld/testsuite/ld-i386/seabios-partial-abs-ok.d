#name: i386 partial link preserves narrow absolute addends
#source: seabios-partial-pad.s
#source: seabios-partial-ref.s
#as: --32
#ld: -melf_i386 -r
#objdump: -s -j .refs

.*: +file format elf32-i386

Contents of section \.refs:
 0000 1000100f 000f .*
