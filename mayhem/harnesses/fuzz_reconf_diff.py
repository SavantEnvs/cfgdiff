#!/usr/bin/env python3
"""Atheris harness: cfgdiff.ReconfigureDiff with each real reconfigure.configs parser class.

The legacy harness built ReconfigureDiff with parser=None, which always errors; here the fuzzer picks one
of the reconfigure parser classes (Exports, Samba, BIND9, Squid, Supervisor, ...) as the CLI's -R would.
"""
from cfgdiff_fuzz_common import cfgdiff, reconfigure, run, run_diff
import atheris

PARSERS = sorted(n for n in dir(reconfigure.configs) if n.endswith('Config'))


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    ordered = fdp.ConsumeBool()
    parser = getattr(reconfigure.configs, PARSERS[fdp.ConsumeIntInRange(0, len(PARSERS) - 1)])
    body = fdp.ConsumeBytes(fdp.remaining_bytes())
    run_diff(cfgdiff.ReconfigureDiff, body, ordered, suffix='.conf', parser=parser)


if __name__ == "__main__":
    run(TestOneInput)
