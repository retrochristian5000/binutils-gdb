	.text
	.code32
	.arch i386
	cpuid
	wbinvd
	rdmsr
	.arch i486
	rdmsr
	wrmsr
	rdtsc
