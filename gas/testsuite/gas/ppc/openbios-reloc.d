#as: -a32 -mppc -be
#objdump: -s -r -j .text
#name: PowerPC ELF32 relocation suffix addends

.*: +file format elf32-powerpc

RELOCATION RECORDS FOR \[.text\]:
OFFSET +TYPE +VALUE
0+22 +R_PPC_ADDR16_HA +external\+0x0*8000
0+26 +R_PPC_ADDR16_LO +external\+0x0*8000
0+2a +R_PPC_ADDR16_HI +external-0x0*1
0+2e +R_PPC_ADDR16_LO +external-0x0*1

Contents of section \.text:
 0000 3c601235 38638000 3c801235 60840000 .*
 0010 3ca01234 38a57fff 3cc00000 38c60000 .*
 0020 3ce00000 38e70000 3d000000 61080000 .*
