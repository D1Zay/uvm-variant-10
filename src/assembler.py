"""CLI assembler for UVM variant 10."""

import argparse
import re
from src.uvm_spec import (
    CMD_SIZE,
    OP_LOAD,
    OP_NEG,
    OP_READ,
    OP_WRITE,
    SHIFT_B,
    SHIFT_C,
    SHIFT_D,
)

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


def encode_instruction(item):
    """Encode a single IR dictionary into 6 little-endian bytes."""
    value = item["A"] | (item["B"] << SHIFT_B) | (item["C"] << SHIFT_C)
    if "D" in item:
        value |= item["D"] << SHIFT_D
    return value.to_bytes(CMD_SIZE, byteorder="little")


def assemble_program(source_text):
    """Assemble source text into a list of 6-byte chunks."""
    ir_list = parse_program(source_text)
    return [encode_instruction(item) for item in ir_list]


def format_bytes(chunk):
    """Format a byte sequence as comma-separated hex values."""
    return ", ".join(f"0x{byte:02X}" for byte in chunk)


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
    """Run assembler CLI and write binary machine code."""
    args = build_arg_parser().parse_args()
    with open(args.source, "r", encoding="utf-8") as handle:
        chunks = assemble_program(handle.read())
    with open(args.output, "wb") as out_handle:
        for chunk in chunks:
            out_handle.write(chunk)
    print(f"Assembled commands: {len(chunks)}")
    if args.test:
        for chunk in chunks:
            print(format_bytes(chunk))


if __name__ == "__main__":
    main()