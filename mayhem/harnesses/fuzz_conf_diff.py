#!/usr/bin/env python3
"""Atheris harness: cfgdiff.ConfigDiff over a fuzzer-supplied config file, via its public constructor + readlines()."""
from cfgdiff_fuzz_common import cfgdiff, run, run_diff, split_input


def TestOneInput(data):
    _, ordered, body = split_input(data)
    run_diff(cfgdiff.ConfigDiff, body, ordered, suffix='.ini')


if __name__ == "__main__":
    run(TestOneInput)
