	.text
	.globl _start
_start:
	orl	$0, %eax
	orw	$0, %cx
	orb	$0, %bh
	orb	$0, %al
	orl	$1, %eax
	orl	(,%eax,2), %edx
	orw	%dx, %fs:127(,%ecx,1)
	lock orl $0, (,%eax,2)
	orl	$0, (,%ebp,2)
	orl	$external, %eax
	orl	external(,%eax,2), %edx
	{disp32} orl %edx, 1(,%eax,1)
	{nooptimize} orl $0, %eax
