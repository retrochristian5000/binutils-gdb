# Mixed real-mode and protected-mode firmware assembly.
	.text
	.code16gcc
	.globl probe
probe:
	push %eax
	movl 4(%esp), %eax
	call external
	ret
	.code16
	ljmp $0xf000, $external
	.word external
	.code32
	call external
