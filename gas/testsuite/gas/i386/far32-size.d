#as: -Os -march=i386
#objdump: -drw
#name: i386 far-pointer memory encoding with -Os

.*: +file format elf32-i386.*

Disassembly of section .text:

0+ <_start>:
[ 	]*0:[ 	]+c5 14 00[ 	]+lds[ 	]+\(%eax,%eax(,1)?\),%edx
[ 	]*3:[ 	]+66 c4 51 7f[ 	]+les[ 	]+0x7f\(%ecx\),%dx
[ 	]*7:[ 	]+64 0f b4 54 00 01[ 	]+lfs[ 	]+%fs:0x1\(%eax,%eax(,1)?\),%edx
[ 	]*d:[ 	]+0f b5 51 80[ 	]+lgs[ 	]+-0x80\(%ecx\),%edx
[ 	]*11:[ 	]+0f b2 34 12[ 	]+lss[ 	]+\(%edx,%edx(,1)?\),%esi
[ 	]*15:[ 	]+ff 1c 00[ 	]+lcall[ 	]+\*\(%eax,%eax(,1)?\)
[ 	]*18:[ 	]+66 ff 69 7f[ 	]+ljmpw[ 	]+\*0x7f\(%ecx\)
[ 	]*1c:[ 	]+0f b2 34 6d 00 00 00 00[ 	]+lss[ 	]+0x0\(,%ebp,2\),%esi
[ 	]*24:[ 	]+ff 1c 45 00 00 00 00[ 	]+lcall[ 	]+\*0x0\(,%eax,2\)[ 	]+27: R_386_32[ 	]+external
[ 	]*2b:[ 	]+66 c4 14 05 01 00 00 00[ 	]+les[ 	]+0x1\(,%eax,1\),%dx
[ 	]*33:[ 	]+ff 2c 45 00 00 00 00[ 	]+ljmp[ 	]+\*0x0\(,%eax,2\)
