# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Two input programs for lower_phis. The entry block takes one integer."""

from ir import Block, Edge, IfZero, Phi, Program, Return, Sub


def swap_loop() -> Program:
    return {
        "entry": Block(Edge("loop"), params=("n",)),
        "loop": Block(
            IfZero("k", Edge("done"), Edge("body")),
            phis=(
                Phi("a", {"entry": 2, "body": "b"}),
                Phi("b", {"entry": 7, "body": "a"}),
                Phi("k", {"entry": "n", "body": "next"}),
            ),
        ),
        "body": Block(Edge("loop"), body=(Sub("next", "k", 1),)),
        "done": Block(Return("a")),
    }


def diamond() -> Program:
    return {
        "entry": Block(IfZero("n", Edge("left"), Edge("right")), params=("n",)),
        "left": Block(Edge("join")),
        "right": Block(Edge("join")),
        "join": Block(
            Return("difference"),
            phis=(Phi("x", {"left": 20, "right": 7}), Phi("y", {"right": 9, "left": 5})),
            body=(Sub("difference", "x", "y"),),
        ),
    }
