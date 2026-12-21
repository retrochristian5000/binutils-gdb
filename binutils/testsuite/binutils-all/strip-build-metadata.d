#target: x86_64-*-linux*
#ld: --build-id=sha1
#PROG: strip
#strip: --strip-build-metadata
#readelf: -SW

#...
 +\[ *[0-9]+\] +\.note\.gnu\.build-id +NOTE +.*
 +\[ *[0-9]+\] +\.text +PROGBITS +.*
 +\[ *[0-9]+\] +\.metadata\.keep +PROGBITS +.*
 +\[ *[0-9]+\] +\.debug_info +PROGBITS +.*
#...
 +\[ *[0-9]+\] +\.symtab +SYMTAB +.*
#...
