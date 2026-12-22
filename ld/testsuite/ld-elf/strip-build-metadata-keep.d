#target: x86_64-*-linux* i?86-*-linux*
#source: strip-build-metadata.s
#ld: --strip-build-metadata -T strip-build-metadata-keep.ld
#readelf: -SW

#...
 +\[ *[0-9]+\] +\.comment +PROGBITS +.*
#...
 +\[ *[0-9]+\] +\.saved-options +PROGBITS +.*
#...
