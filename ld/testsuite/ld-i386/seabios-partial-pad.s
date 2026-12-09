# Force a section symbol's output offset to grow during ld -r.
.section .target16,"a"
.ifdef overflow16
 .space 0x10000
.else
 .space 0x10
.endif
.section .target8,"a"
.ifdef overflow8
 .space 0x100
.else
 .space 0x10
.endif
