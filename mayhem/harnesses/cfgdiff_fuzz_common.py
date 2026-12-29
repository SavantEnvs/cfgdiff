"""Shared helpers for the cfgdiff Atheris harnesses.

DiffBase.__init__ swallows every Exception into `.error` (a repr string), so a harness that only
constructs the object can never crash. `run_diff` therefore inspects `.error` and re-raises the
exception classes that signal a bug in the parser glue or an unbounded-resource condition rather
than a malformed config, then reads the pretty-printed result back (readlines).
"""
import os
import sys
import tempfile

import atheris

with atheris.instrument_imports(include=['cfgdiff', 'configobj', 'dns', 'reconfigure', 'yaml',
                                         'json', 'configparser']):
    import cfgdiff
    import reconfigure.configs

# A malformed config is expected to raise parse errors (ValueError subclasses, yaml/lxml/dns/configobj
# syntax errors, ...). These classes are not: they mean a library or cfgdiff bug, or runaway recursion.
UNEXPECTED = ('RecursionError', 'MemoryError', 'AttributeError', 'TypeError', 'IndexError', 'KeyError',
              'AssertionError', 'NameError', 'UnboundLocalError', 'SystemError', 'ZeroDivisionError',
              'OverflowError', 'NotImplementedError', 'RuntimeError')


def run_diff(cls, data, ordered, suffix='.conf', **kwargs):
    """Write `data` to a scratch file, build `cls(path, ordered)` as the CLI does, read it back."""
    tmp = os.environ.get('TMPDIR') or '/tmp'
    with tempfile.NamedTemporaryFile(dir=tmp, suffix=suffix) as f:
        f.write(data)
        f.flush()
        diff = cls(f.name, ordered=ordered, **kwargs)
    if diff.error is not None and diff.error.split('(', 1)[0] in UNEXPECTED:
        raise RuntimeError(diff.error)
    diff.readlines()
    return diff


def split_input(data):
    """First libFuzzer-provider bool = `ordered`; the rest of the bytes are the config file."""
    fdp = atheris.FuzzedDataProvider(data)
    ordered = fdp.ConsumeBool()
    return fdp, ordered, fdp.ConsumeBytes(fdp.remaining_bytes())


def run(test_one_input):
    atheris.Setup(sys.argv, test_one_input)
    atheris.Fuzz()
