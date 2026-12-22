#as: --32
#objdump: -rs -j .text
#name: x86 contiguous opcode and addressing-byte output

.*: +file format elf32-i386.*

RELOCATION RECORDS FOR \[.text\]:
OFFSET +TYPE +VALUE
0000000c +R_386_32 +external
00000013 +R_386_32 +external
0000001b +R_386_32 +external
#...
Contents of section .text:
 0000 8944128b 90341267 668b9488 00000000 .*
 0010 89848b00 000000c7 44241000 0000000f .*
 0020 c8660f7f 4c242066 0f3800ca 660f3a0f .*
 0030 ca04c5e8 58d9 .*
