#name: SeaBIOS segment-relative and flat ELF32 relocations
#as: --32
#ld: -melf_i386 -T seabios-rom-relocs.t
#objdump: -s -j .text16 -j .entry16 -j .reset

.*: +file format elf32-i386

Contents of section \.text16:
 e000 e858005b e05be00f 00 .*
Contents of section \.entry16:
 e05b c3 .*
Contents of section \.reset:
 fff0 ea5be000 f0 .*
