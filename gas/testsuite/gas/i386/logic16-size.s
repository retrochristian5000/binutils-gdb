	.code16
	.arch i8086
	.text
	.globl _start
_start:
	orw	$0, %bx
	xorw	$0, %dx
	andw	$-1, %cx
	andw	$0xffff, %di
	orb	$0, %ah
	xorb	$0, %bl
	andb	$0xff, %bh
	orb	$0, %al
	andw	$0xff, %dx
	orw	$0, %es:(%bx)
	xorw	$external, %ax
	{nooptimize} xorw $0, %ax
