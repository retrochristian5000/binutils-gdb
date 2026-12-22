.text
.globl _start
_start:
.code16
movw %ax, 0x12(%si)
movw 0x1234(%bx,%si), %dx
movl external(%eax,%ecx,4), %edx
.code32
movl %eax, external(%ebx,%ecx,4)
movl $external, 0x10(%esp)
bswap %eax
movdqa %xmm1, 0x20(%esp)
pshufb %xmm2, %xmm1
palignr $4, %xmm2, %xmm1
vaddps %xmm1, %xmm2, %xmm3
