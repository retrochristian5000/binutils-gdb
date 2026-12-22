#as: -Os
#objdump: -drw -mi8086
#name: 8086 identity logical immediates with -Os

.*: +file format elf32-i386.*

Disassembly of section .text:

0+ <_start>:
[ 	]*0:[ 	]+85 db[ 	]+test[ 	]+%bx,%bx
[ 	]*2:[ 	]+85 d2[ 	]+test[ 	]+%dx,%dx
[ 	]*4:[ 	]+85 c9[ 	]+test[ 	]+%cx,%cx
[ 	]*6:[ 	]+85 ff[ 	]+test[ 	]+%di,%di
[ 	]*8:[ 	]+84 e4[ 	]+test[ 	]+%ah,%ah
[ 	]*a:[ 	]+84 db[ 	]+test[ 	]+%bl,%bl
[ 	]*c:[ 	]+84 ff[ 	]+test[ 	]+%bh,%bh
[ 	]*e:[ 	]+0c 00[ 	]+or[ 	]+\$0x0,%al
[ 	]*10:[ 	]+81 e2 ff 00[ 	]+and[ 	]+\$0xff,%dx
[ 	]*14:[ 	]+26 83 0f 00[ 	]+orw[ 	]+\$0x0,%es:\(%bx\)
[ 	]*18:[ 	]+35 00 00[ 	]+xor[ 	]+\$0x0,%ax[ 	]+19: R_386_16[ 	]+external
[ 	]*1b:[ 	]+83 f0 00[ 	]+xor[ 	]+\$0x0,%ax
