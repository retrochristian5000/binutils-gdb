#as: --32
#objdump: -s -r -j .text
#name: SeaBIOS ELF32 mixed-mode encodings and relocations

.*: +file format elf32-i386

RELOCATION RECORDS FOR \[.text\]:
OFFSET +TYPE +VALUE
0+0a +R_386_PC32 +external
0+11 +R_386_16 +external
0+15 +R_386_16 +external
0+18 +R_386_PC32 +external

Contents of section \.text:
 0000 66506766 8b442404 66e8fcff ffff66c3 .*
 0010 ea000000 f00000e8 fcffffff .*
