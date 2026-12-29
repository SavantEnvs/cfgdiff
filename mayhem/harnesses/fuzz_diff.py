#!/usr/bin/env python3
"""Atheris harness (ported from the legacy integration): a random *Diff class over a fuzzer-supplied file.

Same shape as the legacy fuzz_diff.py (one multiplexed target); the per-format harnesses next to it do the
deeper work. Differences: it also reads the result back, and ReconfigureDiff is given a real parser.
"""
import atheris
import fuzz_helpers
from cfgdiff_fuzz_common import cfgdiff, reconfigure, run, run_diff

diff_types = [
    cfgdiff.INIDiff,
    cfgdiff.ConfigDiff,
    cfgdiff.JSONDiff,
    cfgdiff.ReconfigureDiff,
    cfgdiff.ZoneDiff,
    cfgdiff.XMLDiff,
    cfgdiff.YAMLDiff,
]


def TestOneInput(data):
    fdp = fuzz_helpers.EnhancedFuzzedDataProvider(data)
    ordered = fdp.ConsumeBool()
    diff_cls = fdp.PickValueInList(diff_types)
    kwargs = {}
    if diff_cls is cfgdiff.ReconfigureDiff:
        kwargs['parser'] = reconfigure.configs.SambaConfig
    if diff_cls is cfgdiff.INIDiff:
        ordered = False  # upstream bug: INIDiff(ordered=True) always raises AttributeError
    body = fdp.ConsumeBytes(fdp.remaining_bytes())
    run_diff(diff_cls, body, ordered, **kwargs)


if __name__ == "__main__":
    run(TestOneInput)
