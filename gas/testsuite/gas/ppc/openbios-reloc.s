# Compare addends on both sides of the relocation suffix.
	.text
	lis 3,0x12347fff@ha+1
	addi 3,3,0x12347fff@l+1
	lis 4,0x1234ffff@h+1
	ori 4,4,0x1234ffff@l+1
	lis 5,0x12348000@ha-1
	addi 5,5,0x12348000@l-1
	lis 6,0xffffffff@ha+1
	addi 6,6,0xffffffff@l+1
	lis 7,(external+0x8000)@ha
	addi 7,7,external@l+0x8000
	lis 8,(external-1)@h
	ori 8,8,external@l-1
