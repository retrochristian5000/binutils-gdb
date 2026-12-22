#as: -Os -march=i386
#objdump: -drw
#name: i386 MOV size optimization with -Os

.*: +file format elf32-i386.*

Disassembly of section .text:

0+ <_start>:
[ 	]*0:[ 	]+8b 14 00[ 	]+mov[ 	]+\(%eax,%eax(,1)?\),%edx
[ 	]*3:[ 	]+89 01[ 	]+mov[ 	]+%eax,\(%ecx\)
[ 	]*5:[ 	]+66 8b 54 09 7f[ 	]+mov[ 	]+0x7f\(%ecx,%ecx(,1)?\),%dx
[ 	]*a:[ 	]+c6 41 80 11[ 	]+movb[ 	]+\$0x11,-0x80\(%ecx\)
[ 	]*e:[ 	]+64 8b 54 00 01[ 	]+mov[ 	]+%fs:0x1\(%eax,%eax(,1)?\),%edx
[ 	]*13:[ 	]+8b 14 6d 00 00 00 00[ 	]+mov[ 	]+0x0\(,%ebp,2\),%edx
[ 	]*1a:[ 	]+8b 04 4d 80 00 00 00[ 	]+mov[ 	]+0x80\(,%ecx,2\),%eax
[ 	]*21:[ 	]+8b 14 45 00 00 00 00[ 	]+mov[ 	]+0x0\(,%eax,2\),%edx[ 	]+24: R_386_32[ 	]+external
[ 	]*28:[ 	]+8b 14 45 01 00 00 00[ 	]+mov[ 	]+0x1\(,%eax,2\),%edx
[ 	]*2f:[ 	]+8b 14 45 00 00 00 00[ 	]+mov[ 	]+0x0\(,%eax,2\),%edx
