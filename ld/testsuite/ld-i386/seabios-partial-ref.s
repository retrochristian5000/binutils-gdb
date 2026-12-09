.section .target16,"a"
.Ltarget16:
 .byte 0
.section .target8,"a"
.Ltarget8:
 .byte 0
.section .refs,"a"
 .word .Ltarget16
 .byte .Ltarget8
 .word .Ltarget16-1
 .byte .Ltarget8-1
