#as: -a32 -mppc -be
#objdump: -s -j .text
#name: OpenBIOS PPC32 bridge instruction encodings

.*: +file format elf32-powerpc

Contents of section \.text:
 0000 7c2000a6 78210040 7c200164 f8640000 .*
 0010 e8640000 4c000024 4c000064 7c3042a6 .*
 0020 7c3043a6 7c1142a6 7c3143a6 7c1242a6 .*
 0030 7c3243a6 7c1b02a6 7c1b03a6 7c8c42e6 .*
 0040 7c6d42e6 7c00186c 7c001fac 7c0004ac .*
 0050 4c00012c 4e800020 .*
