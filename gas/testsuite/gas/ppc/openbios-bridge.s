# OpenBIOS uses 64-bit exception handlers in a big-endian ELF32 ROM.
	.text
	.globl start
start:
	.machine push
	.machine "ppc64bridge"
	mfmsr 1
	clrldi 1,1,1
	mtmsrd 1
	std 3,0(4)
	ld 3,0(4)
	rfid
	rfi
	mfsprg0 1
	mtsprg0 1
	mfsprg1 0
	mtsprg1 1
	mfsprg2 0
	mtsprg2 1
	mfsrr1 0
	mtsrr1 0
	.machine pop
	mftb 4
	mftbu 3
	dcbst 0,3
	icbi 0,3
	sync
	isync
	blr
