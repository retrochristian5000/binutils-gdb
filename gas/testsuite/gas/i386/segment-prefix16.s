	.text
	.code16
	movw %ds:(%bx), %ax
	movw %ss:(%bp), %ax
	fs movw %fs:(%bx), %ax
	ds movw %ds:(%bp), %ax
	ss movw %ss:(%bp), %ax
	fs movsw %fs:(%si), %es:(%di)
	movsw %ds:(%si), %es:(%di)
