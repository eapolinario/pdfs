# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
import unittest

from examples import diamond, swap_loop
from ir import Block, Edge, IfZero, Phi, Return, run
from lower import lower_phis


class InterpreterTests(unittest.TestCase):
    def test_tail_call_binds_arguments_together(self):
        # Hand-written block-argument code: (x, y) -> (y, x) once.
        program = {
            "entry": Block(Edge("pair", (3, 5, 1))),
            "pair": Block(IfZero("again", Edge("done"), Edge("pair", ("y", "x", 0))),
                          params=("x", "y", "again")),
            "done": Block(Return("y")),
        }
        self.assertEqual(run(program), 3)

    def test_flags_missing_argument(self):
        with self.assertRaisesRegex(ValueError, "expected 1 arguments, got 0"):
            run({"entry": Block(Return("n"), params=("n",))})


class LoweringTests(unittest.TestCase):
    def test_swap_loop(self):
        source = swap_loop()
        result = lower_phis(source)
        self.assertEqual(source, swap_loop(), "don't mutate the input CFG")
        self.assertFalse(any(b.phis for b in result.values()))
        self.assertEqual(result["loop"].params, ("a", "b", "k"))
        self.assertEqual(result["body"].end, Edge("loop", ("b", "a", "next")))
        self.assertEqual(result["done"].params, ())
        self.assertEqual([run(result, n) for n in (0, 1, 2)], [2, 7, 2])

    def test_diamond_uses_predecessor_labels(self):
        result = lower_phis(diamond())
        self.assertEqual(result["left"].end, Edge("join", (20, 5)))
        self.assertEqual(result["right"].end, Edge("join", (7, 9)))
        self.assertEqual((run(result, 0), run(result, 1)), (15, -2))

    def test_both_arms_of_a_conditional_can_pass_arguments(self):
        source = {
            "entry": Block(IfZero("n", Edge("left"), Edge("right")), params=("n",)),
            "left": Block(Return("x"), phis=(Phi("x", {"entry": 30}),)),
            "right": Block(Return("y"), phis=(Phi("y", {"entry": "n"}),)),
        }
        result = lower_phis(source)
        self.assertEqual(result["entry"].end, IfZero("n", Edge("left", (30,)), Edge("right", ("n",))))
        self.assertEqual((run(result, 0), run(result, 8)), (30, 8))


if __name__ == "__main__":
    unittest.main()
