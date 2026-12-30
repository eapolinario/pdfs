# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
from ir import Program


def lower_phis(program: Program) -> Program:
    """Return a new CFG with block parameters and edge arguments instead of φ nodes."""
    raise NotImplementedError("Implement lower_phis in lower.py")
