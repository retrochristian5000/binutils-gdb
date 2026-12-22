#as: -Os -march=i386
#objdump: -drw
#name: i386 OR size optimization with -Os

.*: +file format elf32-i386.*

Disassembly of section .text:

0+ <_start>:
[ 	]*0:[ 	]+85 c0[ 	]+test[ 	]+%eax,%eax
[ 	]*2:[ 	]+66 85 c9[ 	]+test[ 	]+%cx,%cx
[ 	]*5:[ 	]+84 ff[ 	]+test[ 	]+%bh,%bh
[ 	]*7:[ 	]+0c 00[ 	]+or[ 	]+\$0x0,%al
[ 	]*9:[ 	]+83 c8 01[ 	]+or[ 	]+\$0x1,%eax
[ 	]*c:[ 	]+0b 14 00[ 	]+or[ 	]+\(%eax,%eax(,1)?\),%edx
[ 	]*f:[ 	]+64 66 09 51 7f[ 	]+or[ 	]+%dx,%fs:0x7f\(%ecx\)
[ 	]*14:[ 	]+f0 83 0c 00 00[ 	]+lock orl[ 	]+\$0x0,\(%eax,%eax(,1)?\)
[ 	]*19:[ 	]+83 0c 6d 00 00 00 00 00[ 	]+orl[ 	]+\$0x0,0x0\(,%ebp,2\)
[ 	]*21:[ 	]+0d 00 00 00 00[ 	]+or[ 	]+\$0x0,%eax[ 	]+22: R_386_32[ 	]+external
[ 	]*26:[ 	]+0b 14 45 00 00 00 00[ 	]+or[ 	]+0x0\(,%eax,2\),%edx[ 	]+29: R_386_32[ 	]+external
[ 	]*2d:[ 	]+09 14 05 01 00 00 00[ 	]+or[ 	]+%edx,0x1\(,%eax,1\)
[ 	]*34:[ 	]+83 c8 00[ 	]+or[ 	]+\$0x0,%eax
