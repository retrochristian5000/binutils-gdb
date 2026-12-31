#!/usr/bin/env python3
"""Test real warning capability probes against two independent tool calls."""
import os
import pathlib
import shlex
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
HELPER = ROOT / 'bfd/warning-flags.sh'


def main():
    cc = os.environ.get('CC', 'cc')
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        # Simulate a build compiler that advertises the same GNU version,
        # but diagnoses unsupported flags like Clang. The host's flags
        # must never leak into the build tool's list.
        wrapper = root / 'build-cc'
        wrapper.write_text('''#!/bin/sh
case " $* " in
  *" -Wstack-usage="*|*" -Wshadow "*)
    case " $* " in
      *" -Werror "*) echo unsupported-warning >&2; exit 1 ;;
      *) echo unsupported-warning >&2; exit 0 ;;
    esac ;;
esac
case " $* " in *" -DBUILD_ONLY=1 "*) ;; *) exit 45 ;; esac
exec ''' + cc + ''' "$@"
''')
        wrapper.chmod(0o755)
        script = '''
exec 5>"$PWD/warnings.log"
. "$1"
printf '%s\\n' "$GCC_WARN_CFLAGS" "$GCC_WARN_CFLAGS_FOR_BUILD" "$WARN_WRITE_STRINGS"
'''
        env = dict(os.environ, CC=cc, CFLAGS='', CPPFLAGS='',
                   CC_FOR_BUILD=str(wrapper), CFLAGS_FOR_BUILD='-DBUILD_ONLY=1',
                   CPPFLAGS_FOR_BUILD='', cross_compiling='no')
        result = subprocess.run(['sh', '-c', script, 'probe', str(HELPER)],
                                cwd=root, env=env, check=True, text=True, capture_output=True)
        host, build, write = result.stdout.splitlines()
        assert '-Wall' in host and '-Wall' in build
        assert '-Wshadow' in host and '-Wshadow' not in build
        assert '-Wstack-usage=262144' not in build
        assert '-Wwrite-strings' == write
        assert 'unsupported-warning' in (root / 'warnings.log').read_text()
        assert not list(root.glob('conftest.bfd-warning.*'))
        # The ordinary Makefile alias must resolve to the compiler, not
        # a shell command substitution named CC.
        env.update(CC_FOR_BUILD='$(CC)', CFLAGS_FOR_BUILD='$(CFLAGS)',
                   CPPFLAGS_FOR_BUILD='$(CPPFLAGS)')
        result = subprocess.run(['sh', '-c', script, 'probe', str(HELPER)],
                                cwd=root, env=env, check=True, text=True, capture_output=True)
        host, build, _ = result.stdout.splitlines()
        assert host == build
        assert '-Wshadow' in build
    print('Host/build warning capabilities and Makefile aliases passed')


if __name__ == '__main__':
    main()
