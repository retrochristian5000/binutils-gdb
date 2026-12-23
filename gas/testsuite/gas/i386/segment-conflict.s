	.text
	.code16
	fs movw %ds:(%bx), %ax
	ds movw %ss:(%bp), %ax
	ss movw %ds:(%si), %ax
	es movw %fs:(%bx), %ax
	fs movsw %ds:(%si), %es:(%di)
	.code32
	fs movl %ds:(%eax), %eax
	ds movl %ss:(%ebp), %eax
	.intel_syntax noprefix
	gs mov eax, ds:[eax]
	ds mov eax, ss:[ebp]
	.code16
	fs mov ax, ds:[bx]
	ds mov ax, ss:[bp]
