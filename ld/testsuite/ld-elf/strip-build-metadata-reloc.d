#target: x86_64-*-linux* i?86-*-linux*
#source: strip-build-metadata.s
#ld: -r --strip-build-metadata
#readelf: -SW

#...
 +\[ *[0-9]+\] +\.comment +PROGBITS +.*
#...
 +\[ *[0-9]+\] +\.GCC\.command\.line +PROGBITS +.*
#...
