#!/usr/bin/env python3
"""Atheris harness: cfgdiff.INIDiff over a fuzzer-supplied ini file, via its public constructor + readlines().

`ordered` is fixed to False: INIDiff.parse only assigns self.config when ordered is False (cfgdiff.py,
INIDiff.parse: the RawConfigParser lines are indented under the `else:`), so INIDiff(path, ordered=True)
raises AttributeError on every non-empty file. That upstream bug is reported in the PR findings.
"""
from cfgdiff_fuzz_common import cfgdiff, run, run_diff, split_input


def TestOneInput(data):
    _, _, body = split_input(data)
    run_diff(cfgdiff.INIDiff, body, False, suffix='.ini')


if __name__ == "__main__":
    run(TestOneInput)
