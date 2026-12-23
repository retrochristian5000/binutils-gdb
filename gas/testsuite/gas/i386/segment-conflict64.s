	.text
	fs movq %ds:(%rax), %rax
	gs movq %ss:(%rbp), %rax
	.intel_syntax noprefix
	fs mov rax, ds:[rax]
	gs mov rax, ss:[rbp]
