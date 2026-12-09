/* NEC V20/V30 native-mode encodings.  Opt in explicitly; use .code16.  */
/* Register operands are ModR/M register numbers (0 through 7).  */
.macro nec_v20_add4s
 .byte 0x0f, 0x20
.endm
.macro nec_v20_sub4s
 .byte 0x0f, 0x22
.endm
.macro nec_v20_cmp4s
 .byte 0x0f, 0x26
.endm
.macro nec_v20_rol4 reg:req
 .if (\reg < 0) || (\reg > 7)
  .error "NEC V20 register number must be 0..7"
 .else
  .byte 0x0f, 0x28, (0xc0 + \reg)
 .endif
.endm
.macro nec_v20_ror4 reg:req
 .if (\reg < 0) || (\reg > 7)
  .error "NEC V20 register number must be 0..7"
 .else
  .byte 0x0f, 0x2a, (0xc0 + \reg)
 .endif
.endm
.macro nec_v20_brkem vector:req
 .if (\vector < 0) || (\vector > 255)
  .error "NEC V20 interrupt vector must be 0..255"
 .else
  .byte 0x0f, 0xff, \vector
 .endif
.endm
