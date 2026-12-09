#as: --32 --fatal-warnings
#objdump: -s -j .text
#name: SeaBIOS system and string I/O opcode encodings

.*: +file format elf32-i386

Contents of section \.text:
 0000 0f01e066 0f010766 0f011766 0f011f66 .*
 0010 0f010f0f 20c00f22 c00f0666 9c669d67 .*
 0020 f36c67f3 6d6766f3 6d2667f3 6e2667f3 .*
 0030 6f266766 f36f0fa2 0f090f08 0f01380f .*
 0040 320f300f 310faa .*
