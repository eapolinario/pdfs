# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""The exercise's IR and an interpreter for its block-argument (φ-free) form."""

from dataclasses import dataclass

Value = int | str  # integer literal or SSA name


@dataclass(frozen=True)
class Phi:
    name: str
    incoming: dict[str, Value]  # predecessor label -> value on that edge


@dataclass(frozen=True)
class Edge:
    target: str
    args: tuple[Value, ...] = ()


@dataclass(frozen=True)
class IfZero:
    value: Value
    zero: Edge
    nonzero: Edge


@dataclass(frozen=True)
class Return:
    value: Value


@dataclass(frozen=True)
class Sub:
    name: str
    left: Value
    right: Value


@dataclass(frozen=True)
class Block:
    end: Edge | IfZero | Return
    params: tuple[str, ...] = ()
    phis: tuple[Phi, ...] = ()
    body: tuple[Sub, ...] = ()


Program = dict[str, Block]


def run(program: Program, *inputs: int, max_blocks: int = 1000) -> int:
    """Start at entry(*inputs). Assume valid SSA scope; this is not a verifier."""
    if any(block.phis for block in program.values()):
        raise ValueError("lower φ nodes before running the program")

    env: dict[str, int] = {}

    def value(operand: Value) -> int:
        return operand if isinstance(operand, int) else env[operand]

    label, arguments = "entry", inputs
    for _ in range(max_blocks):
        block = program[label]
        if len(block.params) != len(arguments):
            raise ValueError(f"{label}: expected {len(block.params)} arguments, got {len(arguments)}")
        env.update(zip(block.params, arguments))
        for op in block.body:
            env[op.name] = value(op.left) - value(op.right)

        end = block.end
        if isinstance(end, Return):
            return value(end.value)
        if isinstance(end, IfZero):
            end = end.zero if value(end.value) == 0 else end.nonzero
        # Like a tail call: read *all* arguments before binding any parameters.
        label, arguments = end.target, tuple(value(arg) for arg in end.args)

    raise RuntimeError(f"did not return within {max_blocks} block visits")
