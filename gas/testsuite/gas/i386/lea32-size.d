#as: -Os -march=i386
#objdump: -drw
#name: i386 LEA size optimization with -Os

.*: +file format elf32-i386.*

Disassembly of section .text:

0+ <_start>:
[ 	]*0:[ 	]+8d 14 00[ 	]+lea[ 	]+\(%eax,%eax(,1)?\),%edx
[ 	]*3:[ 	]+8d 6c 2d 00[ 	]+lea[ 	]+0x0\(%ebp,%ebp(,1)?\),%ebp
[ 	]*7:[ 	]+66 8d 14 09[ 	]+lea[ 	]+\(%ecx,%ecx(,1)?\),%dx
[ 	]*b:[ 	]+8d 44 09 7f[ 	]+lea[ 	]+0x7f\(%ecx,%ecx(,1)?\),%eax
[ 	]*f:[ 	]+8d 44 09 80[ 	]+lea[ 	]+-0x80\(%ecx,%ecx(,1)?\),%eax
[ 	]*13:[ 	]+8d 04 4d 80 00 00 00[ 	]+lea[ 	]+0x80\(,%ecx,2\),%eax
[ 	]*1a:[ 	]+8d 14 85 00 00 00 00[ 	]+lea[ 	]+0x0\(,%eax,4\),%edx
[ 	]*21:[ 	]+8d 14 45 00 00 00 00[ 	]+lea[ 	]+0x0\(,%eax,2\),%edx[ 	]+24: R_386_32[ 	]+external
[ 	]*28:[ 	]+8d 14 45 01 00 00 00[ 	]+lea[ 	]+0x1\(,%eax,2\),%edx
[ 	]*2f:[ 	]+8d 14 45 00 00 00 00[ 	]+lea[ 	]+0x0\(,%eax,2\),%edx
