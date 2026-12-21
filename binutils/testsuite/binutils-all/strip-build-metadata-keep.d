#target: x86_64-*-linux*
#source: strip-build-metadata.s
#ld: --build-id=sha1
#PROG: objcopy
#objcopy: --strip-build-metadata --keep-section=.comment
#readelf: -SW

#...
 +\[ *[0-9]+\] +\.note\.gnu\.build-id +NOTE +.*
 +\[ *[0-9]+\] +\.text +PROGBITS +.*
 +\[ *[0-9]+\] +\.comment +PROGBITS +.*
 +\[ *[0-9]+\] +\.metadata\.keep +PROGBITS +.*
#...
