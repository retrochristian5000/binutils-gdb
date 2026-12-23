#as: --32
#objdump: -dw -mi8086
#name: i386 valid explicit/default segment prefixes in 16-bit code

.*: +file format .*

Disassembly of section .text:

0+ <.text>:
[ 	]*[a-f0-9]+:[ \t]+8b 07[ 	]+mov[ 	]+\(%bx\),%ax
[ 	]*[a-f0-9]+:[ \t]+8b 46 00[ 	]+mov[ 	]+0x0\(%bp\),%ax
[ 	]*[a-f0-9]+:[ \t]+64 8b 07[ 	]+mov[ 	]+%fs:\(%bx\),%ax
[ 	]*[a-f0-9]+:[ \t]+3e 8b 46 00[ 	]+mov[ 	]+%ds:0x0\(%bp\),%ax
[ 	]*[a-f0-9]+:[ \t]+36 8b 46 00[ 	]+mov[ 	]+%ss:0x0\(%bp\),%ax
[ 	]*[a-f0-9]+:[ \t]+64 a5[ 	]+movsw[ 	]+%fs:\(%si\),%es:\(%di\)
[ 	]*[a-f0-9]+:[ \t]+a5[ 	]+movsw[ 	]+%ds:\(%si\),%es:\(%di\)
#pass
