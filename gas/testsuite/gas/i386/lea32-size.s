	.text
	.globl _start
_start:
	leal	(,%eax,2), %edx
	leal	(,%ebp,2), %ebp
	leaw	0(,%ecx,2), %dx
	leal	127(,%ecx,2), %eax
	leal	-128(,%ecx,2), %eax
	leal	128(,%ecx,2), %eax
	leal	(,%eax,4), %edx
	leal	external(,%eax,2), %edx
	{disp32} leal 1(,%eax,2), %edx
	{nooptimize} leal (,%eax,2), %edx
