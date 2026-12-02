"""Unit tests for UVM assembler and interpreter (variant 10)."""

import unittest
from src.assembler import assemble_program, format_bytes
from src.interpreter import run_binary


def load_and_run(path):
    """Assemble a source file and execute it in the interpreter."""
    with open(path, "r", encoding="utf-8") as handle:
        code = b"".join(assemble_program(handle.read()))
    return run_binary(code)


class TestUvmVariant10(unittest.TestCase):
    """Test suite covering specification, memory ops, and vector task."""

    def test_spec_encoding(self):
        """Verify binary encoding against all 4 specification tests."""
        with open("examples/spec_test.uvm", "r", encoding="utf-8") as handle:
            chunks = assemble_program(handle.read())
        actual = [format_bytes(c) for c in chunks]
        expected = [
            "0x18, 0x4B, 0x5E, 0x04, 0x00, 0x00",
            "0xC3, 0x33, 0x96, 0xA1, 0x56, 0x00",
            "0x5C, 0x65, 0xCE, 0xC7, 0x34, 0x00",
            "0xE8, 0x40, 0x8E, 0x01, 0x00, 0x00",
        ]
        self.assertEqual(actual, expected)

    def test_copy_array(self):
        """Verify array copy program."""
        mem = load_and_run("examples/copy_array.uvm")
        self.assertEqual(mem[20:24], [11, 22, 33, 44])

    def test_unary_minus(self):
        """Verify single unary minus operation."""
        mem = load_and_run("examples/unary_minus_test.uvm")
        self.assertEqual(mem[10:13], [42, -42, 42])

    def test_vector_negation_examples(self):
        """Verify in-place unary minus on 10-element vectors."""
        mem_one = load_and_run("examples/vector_neg_1.uvm")
        self.assertEqual(
            mem_one[10:20], [-1, -2, -3, -4, -5, -6, -7, -8, -9, -10]
        )
        mem_two = load_and_run("examples/vector_neg_2.uvm")
        self.assertEqual(
            mem_two[100:110],
            [0, -10, -25, -50, -100, -250, -500, -750, -1000, -1023],
        )
        mem_three = load_and_run("examples/vector_neg_3.uvm")
        self.assertEqual(
            mem_three[50:60],
            [-15, 0, -77, -1, -999, -42, -8, -16, -32, -64],
        )


if __name__ == "__main__":
    unittest.main()