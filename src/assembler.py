"""CLI assembler for UVM variant 10."""

import argparse
import re
from src.uvm_spec import OP_LOAD, OP_NEG, OP_READ, OP_WRITE

PATTERNS = (
    (
        re.compile(r"^mem\[(\d+)\]\s*=\s*(\d+)$"),
        lambda m: {"A": OP_LOAD, "B": int(m[1]), "C": int(m[2])},
    ),
    (
        re.compile(
            r"^mem\[(\d+)\]\s*=\s*"
            r"mem\[mem\[(\d+)\]\s*\+\s*(\d+)\]$"
        ),
        lambda m: {
            "A": OP_READ,
            "B": int(m[3]),
            "C": int(m[2]),
            "D": int(m[1]),
        },
    ),
    (
        re.compile(
            r"^mem\[mem\[(\d+)\]\s*\+\s*(\d+)\]\s*=\s*"
            r"mem\[(\d+)\]$"
        ),
        lambda m: {
            "A": OP_WRITE,
            "B": int(m[3]),
            "C": int(m[1]),
            "D": int(m[2]),
        },
    ),
    (
        re.compile(r"^mem\[(\d+)\]\s*=\s*-mem\[mem\[(\d+)\]\]$"),
        lambda m: {"A": OP_NEG, "B": int(m[2]), "C": int(m[1])},
    ),
)


def parse_line(line):
    """Parse a single algebraic assembly line into IR dictionary."""
    text = line.strip()
    if not text or text.startswith(";"):
        return None
    for pattern, builder in PATTERNS:
        match = pattern.match(text)
        if match:
            return builder(match)
    raise ValueError(f"Syntax error: {text}")


def parse_program(source_text):
    """Translate full assembly source text into a list of IR dicts."""
    instructions = []
    for line in source_text.splitlines():
        item = parse_line(line)
        if item is not None:
            instructions.append(item)
    return instructions


def format_ir(instruction):
    """Format an IR dictionary as key=value pairs."""
    return ", ".join(f"{k}={v}" for k, v in instruction.items())


def build_arg_parser():
    """Create CLI argument parser for the assembler."""
    parser = argparse.ArgumentParser(description="UVM Assembler (Var 10)")
    parser.add_argument("source", help="Path to source .uvm file")
    parser.add_argument("output", help="Path to output binary file")
    parser.add_argument(
        "--test", action="store_true", help="Enable test output mode"
    )
    return parser


def main():
    """Run assembler CLI for stage 1."""
    args = build_arg_parser().parse_args()
    with open(args.source, "r", encoding="utf-8") as handle:
        ir_list = parse_program(handle.read())
    if args.test:
        for item in ir_list:
            print(format_ir(item))


if __name__ == "__main__":
    main()