	.text
	.globl _start
_start:
	movl	(,%eax,2), %edx
	movl	%eax, (,%ecx,1)
	movw	127(,%ecx,2), %dx
	movb	$17, -128(,%ecx,1)
	movl	%fs:1(,%eax,2), %edx
	movl	(,%ebp,2), %edx
	movl	128(,%ecx,2), %eax
	movl	external(,%eax,2), %edx
	{disp32} movl 1(,%eax,2), %edx
	{nooptimize} movl (,%eax,2), %edx
