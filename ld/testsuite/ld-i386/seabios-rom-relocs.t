OUTPUT_FORMAT("elf32-i386")
ENTRY(_start)
SECTIONS
{
 .text16 0xe000 : { *(.text16) }
 .entry16 0xe05b : { *(.entry16) }
 flat_entry = entry16 + 0xf0000;
 .reset 0xfff0 : { KEEP(*(.reset)) }
 /DISCARD/ : { *(*) }
}
