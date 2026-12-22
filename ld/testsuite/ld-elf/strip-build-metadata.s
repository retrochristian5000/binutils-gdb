	.text
	.globl _start
_start:
	.byte 0
	.ident "compiler comment"
	.section .GCC.command.line,"MS",@progbits,1
	.asciz "compiler options"
	.section .metadata.keep,"",@progbits
	.byte 1
	.section .debug_info,"",@progbits
	.byte 2
	.section .note.GNU-stack,"",@progbits
