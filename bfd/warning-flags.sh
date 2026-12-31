# Shared implementation of AM_BINUTILS_WARNINGS.  Sourced by configure.
# Probe each compiler's flags with the actual compiler command, not the
# __GNUC__ version advertised by a compatibility frontend.

bfd_warning_probe ()
{
  rm -f conftest.bfd-warning.o
  if (eval "$bfd_warn_cc $bfd_warn_cppflags $bfd_warn_cflags $bfd_warn_strict $1 -Werror -c conftest.bfd-warning.c -o conftest.bfd-warning.o") >&5 2>&1; then
    test -s conftest.bfd-warning.o
  else
    bfd_warn_status=$?
    # A signal is not evidence that the option is unsupported.
    if test "$bfd_warn_status" -gt 128; then
      rm -f conftest.bfd-warning.c conftest.bfd-warning.o
      exit "$bfd_warn_status"
    fi
    return 1
  fi
}

bfd_warning_list ()
{
  bfd_warn_list=
  bfd_warn_strict=
  bfd_warn_werror=no
  bfd_warn_write_strings=
  if bfd_warning_probe ""; then
    bfd_warn_werror=yes
    # Clang may otherwise emit a warning and exit successfully for an
    # unknown option.  Enable its category explicitly when supported.
    if bfd_warning_probe "-Werror=unknown-warning-option"; then
      bfd_warn_strict="-Werror=unknown-warning-option"
    fi
    for bfd_warn_flag in -W -Wall -Wstrict-prototypes -Wmissing-prototypes -Wshadow -Wstack-usage=262144; do
      if bfd_warning_probe "$bfd_warn_flag"; then
        bfd_warn_list="${bfd_warn_list}${bfd_warn_list:+ }$bfd_warn_flag"
      fi
    done
    if bfd_warning_probe "-Wwrite-strings"; then
      bfd_warn_write_strings=-Wwrite-strings
    fi
  fi
}

printf '%s\n' 'int main (void) { return 0; }' > conftest.bfd-warning.c || exit 1

bfd_warn_cc=$CC
bfd_warn_cppflags=$CPPFLAGS
bfd_warn_cflags=$CFLAGS
bfd_warning_list
GCC_WARN_CFLAGS=$bfd_warn_list
WARN_WRITE_STRINGS=$bfd_warn_write_strings
bfd_host_werror=$bfd_warn_werror

# BFD_CC_FOR_BUILD chooses this default later.  Resolve a make-level
# alias for the probe only; never try executing the literal $(CC).
case "${CC_FOR_BUILD-}" in
  '') if test "x$cross_compiling" = xno; then bfd_warn_cc=$CC
      else bfd_warn_cc=gcc; fi ;;
  '$(CC)'|'${CC}') bfd_warn_cc=$CC ;;
  *) bfd_warn_cc=$CC_FOR_BUILD ;;
esac
case "${CPPFLAGS_FOR_BUILD-}" in
  '$(CPPFLAGS)'|'${CPPFLAGS}') bfd_warn_cppflags=$CPPFLAGS ;;
  *) bfd_warn_cppflags=${CPPFLAGS_FOR_BUILD-} ;;
esac
case "${CFLAGS_FOR_BUILD-}" in
  '$(CFLAGS)'|'${CFLAGS}') bfd_warn_cflags=$CFLAGS ;;
  *) bfd_warn_cflags=${CFLAGS_FOR_BUILD-} ;;
esac
if test "$bfd_warn_cc" = "$CC"    && test "$bfd_warn_cppflags" = "$CPPFLAGS"    && test "$bfd_warn_cflags" = "$CFLAGS"; then
  GCC_WARN_CFLAGS_FOR_BUILD=$GCC_WARN_CFLAGS
  bfd_build_werror=$bfd_host_werror
else
  bfd_warning_list
  GCC_WARN_CFLAGS_FOR_BUILD=$bfd_warn_list
  bfd_build_werror=$bfd_warn_werror
fi
rm -f conftest.bfd-warning.c conftest.bfd-warning.o
