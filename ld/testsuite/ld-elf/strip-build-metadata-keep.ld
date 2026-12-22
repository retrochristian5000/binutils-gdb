SECTIONS
{
  . = 0x400000;
  .text : { *(.text) }
  .comment 0 : { KEEP (*(.comment)) }
  .saved-options 0 : { *(.GCC.command.line) }
}
