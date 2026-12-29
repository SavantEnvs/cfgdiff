#!/usr/bin/env bash
#
# cfgdiff/mayhem/build.sh — compile the ELF launchers for the Atheris harnesses and the unittest
# oracle runner.
#
# cfgdiff is a single pure-Python module (cfgdiff.py). Its harnesses (mayhem/harnesses/fuzz_*.py) run
# under Atheris (libFuzzer) and import cfgdiff straight from this source tree (the launcher puts
# /mayhem on PYTHONPATH), so a PATCH to cfgdiff.py takes effect on the next run. The Python
# dependencies (atheris, lxml, PyYAML, ...) are pinned and installed into the system Python by the
# Dockerfile (root + network); this script never touches the network, so its re-run (non-root,
# --network none) is idempotent and air-gapped: it only recompiles the launchers with clang.
# Mayhem needs every target cmd: to be an ELF, hence one tiny C launcher per entry point.
set -euo pipefail

# clang rejects SOURCE_DATE_EPOCH='' — must be unset or a valid integer.
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH

SRC="${SRC:-/mayhem}"
cd "$SRC"

: "${CC:=clang}"
# DWARF <= 3 (SPEC 6.2 item 10): clang-19's plain -g emits DWARF-5.
: "${DEBUG_FLAGS:=-g -gdwarf-3}"

# The fuzzed code is pure Python, instrumented at runtime by Atheris; the launchers are exec()
# wrappers, so the sanitizer flags are not applied to them.
echo "SANITIZER_FLAGS=${SANITIZER_FLAGS-<unset>} (pure-Python target; not applied to the exec launchers)"

build_launcher() {
  local out="$1" script="$2"
  [ -f "$script" ] || { echo "missing $script" >&2; exit 1; }
  echo "--- $SRC/$out -> $script"
  "$CC" $DEBUG_FLAGS -O1 -DPY_SCRIPT="\"$script\"" -DSRC_ROOT="\"$SRC\"" -o "$SRC/$out.tmp" mayhem/launcher.c
  mv -f "$SRC/$out.tmp" "$SRC/$out"
}

for h in mayhem/harnesses/fuzz_*_diff.py mayhem/harnesses/fuzz_diff.py; do
  name="$(basename "$h" .py)"
  build_launcher "${name//_/-}" "$SRC/$h"
done

# Oracle runner: cfgdiff's own unittest suite (+ known-answer checks) through an ELF launcher so the
# sabotage check can neuter it.
build_launcher cfgdiff-tests "$SRC/mayhem/run_tests.py"

echo "build.sh complete:"
ls -la "$SRC"/fuzz-* "$SRC/cfgdiff-tests"
