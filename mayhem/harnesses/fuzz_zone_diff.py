#!/usr/bin/env python3
"""Atheris harness: cfgdiff.ZoneDiff over a fuzzer-supplied config file, via its public constructor + readlines()."""
from cfgdiff_fuzz_common import cfgdiff, run, run_diff, split_input


def TestOneInput(data):
    _, ordered, body = split_input(data)
    run_diff(cfgdiff.ZoneDiff, body, ordered, suffix='.zone')


if __name__ == "__main__":
    run(TestOneInput)
