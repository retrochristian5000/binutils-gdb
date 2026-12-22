	.text
	.globl _start
_start:
	ldsl	(,%eax,2), %edx
	lesw	127(,%ecx,1), %dx
	lfsl	%fs:1(,%eax,2), %edx
	lgsl	-128(,%ecx,1), %edx
	lssl	(,%edx,2), %esi
	lcalll	*(,%eax,2)
	ljmpw	*127(,%ecx,1)
	lssl	(,%ebp,2), %esi
	lcalll	*external(,%eax,2)
	{disp32} lesw 1(,%eax,1), %dx
	{nooptimize} ljmpl *(,%eax,2)
