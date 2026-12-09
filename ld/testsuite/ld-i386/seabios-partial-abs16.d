#name: i386 partial link rejects truncated absolute 16-bit addend
#source: seabios-partial-pad.s
#source: seabios-partial-ref.s
#as: --32 --defsym overflow16=1
#ld: -melf_i386 -r
#error: .*relocation truncated to fit: R_386_16.*
