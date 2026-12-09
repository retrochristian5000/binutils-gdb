# Segment-relative and flat relocations in a firmware-style link.
.section .text16,"ax"
.code16
.globl _start
_start:
 callw entry16
 .word entry16
 .long flat_entry
.section .entry16,"ax"
.globl entry16
entry16:
 retw
.section .reset,"ax"
 ljmp $0xf000, $entry16
