"""CLI interpreter for UVM variant 10."""

RANGE_PARTS_COUNT = 2

import argparse
import xml.etree.ElementTree as element_tree
from src.uvm_spec import (
    CMD_SIZE,
    MASK_11,
    MASK_12,
    MASK_5,
    MEM_SIZE,
    OP_LOAD,
    OP_NEG,
    OP_READ,
    OP_WRITE,
    SHIFT_B,
    SHIFT_C,
    SHIFT_D,
)


def decode_instruction(chunk):
    """Decode 6 little-endian bytes into an IR dictionary."""
    raw = int.from_bytes(chunk, byteorder="little")
    opcode = raw & MASK_5
    field_b = (raw >> SHIFT_B) & MASK_12
    if opcode == OP_LOAD:
        field_c = (raw >> SHIFT_C) & MASK_11
        return {"A": opcode, "B": field_b, "C": field_c}
    field_c = (raw >> SHIFT_C) & MASK_12
    field_d = (raw >> SHIFT_D) & MASK_12
    return {"A": opcode, "B": field_b, "C": field_c, "D": field_d}


def exec_load(memory, cmd):
    """Execute load constant instruction."""
    memory[cmd["B"]] = cmd["C"]


def exec_read(memory, cmd):
    """Execute indirect memory read with offset."""
    src_addr = memory[cmd["C"]] + cmd["B"]
    memory[cmd["D"]] = memory[src_addr]


def exec_write(memory, cmd):
    """Execute indirect memory write with offset."""
    dst_addr = memory[cmd["C"]] + cmd["D"]
    memory[dst_addr] = memory[cmd["B"]]


def exec_neg(memory, cmd):
    """Execute unary minus instruction."""
    src_addr = memory[cmd["B"]]
    memory[cmd["C"]] = -memory[src_addr]


HANDLERS = {
    OP_LOAD: exec_load,
    OP_READ: exec_read,
    OP_WRITE: exec_write,
    OP_NEG: exec_neg,
}


def run_binary(code_bytes):
    """Execute binary code using separated code and data memory."""
    code_memory = [
        code_bytes[i : i + CMD_SIZE]
        for i in range(0, len(code_bytes), CMD_SIZE)
    ]
    data_memory = [0] * MEM_SIZE
    for chunk in code_memory:
        cmd = decode_instruction(chunk)
        handler = HANDLERS.get(cmd["A"])
        if handler is None:
            raise ValueError(f"Unknown opcode: {cmd['A']}")
        handler(data_memory, cmd)
    return data_memory


def save_xml_dump(memory, start_addr, end_addr, output_path):
    """Save a slice of data memory to an XML file."""
    if start_addr < 0 or end_addr >= len(memory) or start_addr > end_addr:
        raise ValueError(f"Invalid memory range: {start_addr}:{end_addr}")
    root = element_tree.Element("memory")
    for addr in range(start_addr, end_addr + 1):
        cell = element_tree.SubElement(root, "cell", address=str(addr))
        cell.text = str(memory[addr])
    tree = element_tree.ElementTree(root)
    if hasattr(element_tree, "indent"):
        element_tree.indent(tree, space="  ")
    tree.write(output_path, encoding="utf-8", xml_declaration=True)


def parse_range(range_text):
    """Parse address range string formatted as start:end."""
    parts = range_text.split(":")
    if len(parts) != RANGE_PARTS_COUNT:
        raise ValueError(f"Expected start:end format, got: {range_text}")
    return int(parts[0]), int(parts[1])


def build_arg_parser():
    """Create CLI argument parser for the interpreter."""
    parser = argparse.ArgumentParser(description="UVM Interpreter (Var 10)")
    parser.add_argument("binary", help="Path to assembled binary file")
    parser.add_argument("dump", help="Path to output XML memory dump")
    parser.add_argument("mem_range", help="Address range as start:end")
    return parser


def main():
    """Run interpreter CLI and save XML dump."""
    args = build_arg_parser().parse_args()
    with open(args.binary, "rb") as handle:
        data_memory = run_binary(handle.read())
    start_addr, end_addr = parse_range(args.mem_range)
    save_xml_dump(data_memory, start_addr, end_addr, args.dump)


if __name__ == "__main__":
    main()