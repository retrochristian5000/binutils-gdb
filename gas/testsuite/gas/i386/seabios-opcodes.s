# SeaBIOS system and string-I/O instructions in their execution modes.
	.text
	.code16gcc
	.arch i386
	smsww %ax
	sgdtl (%bx)
	lgdtl (%bx)
	lidtl (%bx)
	sidtl (%bx)
	movl %cr0,%eax
	movl %eax,%cr0
	clts
	pushfl
	popfl
	rep insb (%dx), %es:(%edi)
	rep insw (%dx), %es:(%edi)
	rep insl (%dx), %es:(%edi)
	rep outsb %es:(%esi), (%dx)
	rep outsw %es:(%esi), (%dx)
	rep outsl %es:(%esi), (%dx)
	.code32
	.arch i486
	cpuid
	wbinvd
	invd
	invlpg (%eax)
	.arch i586
	rdmsr
	wrmsr
	rdtsc
	rsm
