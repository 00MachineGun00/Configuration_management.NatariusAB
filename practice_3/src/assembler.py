"""Ассемблер для учебной виртуальной машины (Вариант 15)."""

import argparse
import json
from typing import Any

CMD_SIZE = 5
BYTE_ORDER = "little"
OP_LOAD_CONST = 153
OP_READ_MEM = 189
OP_WRITE_MEM = 6
OP_GT = 244

def parse_instruction(raw: dict[str, Any]) -> dict[str, int]:
    """Преобразует JSON-команду во внутреннее представление."""
    op = raw.get("op")
    if op == "load_const":
        return {"A": OP_LOAD_CONST, "B": int(raw["B"]), "C": int(raw["C"])}
    if op == "read_mem":
        return {"A": OP_READ_MEM, "B": int(raw["B"]), "C": int(raw["C"])}
    if op == "write_mem":
        return {
            "A": OP_WRITE_MEM,
            "B": int(raw["B"]),
            "C": int(raw["C"]),
            "D": int(raw["D"]),
        }
    if op == "gt":
        return {"A": OP_GT, "B": int(raw["B"]), "C": int(raw["C"])}
    raise ValueError(f"Неизвестная операция: {op}")

def encode_instruction(cmd: dict[str, int]) -> bytes:
    """Кодирует команду из промежуточного представления в 5 байт."""
    opcode = cmd["A"]
    if opcode == OP_LOAD_CONST:
        word = (opcode & 0xFF) | ((cmd["B"] & 0x7F) << 8)
        word |= (cmd["C"] & 0x1FFFFFF) << 15
    elif opcode in (OP_READ_MEM, OP_GT):
        word = (opcode & 0xFF) | ((cmd["B"] & 0x7F) << 8)
        word |= (cmd["C"] & 0x7FF) << 15
    elif opcode == OP_WRITE_MEM:
        word = (opcode & 0xFF) | ((cmd["B"] & 0x7F) << 8)
        word |= ((cmd["C"] & 0x3F) << 15) | ((cmd["D"] & 0x7F) << 21)
    else:
        raise ValueError(f"Неподдерживаемый код операции: {opcode}")
    return word.to_bytes(CMD_SIZE, byteorder=BYTE_ORDER)

def assemble_program(source_data: list[dict[str, Any]]) -> bytes:
    """Транслирует JSON-программу в машинный код."""
    chunks = [encode_instruction(parse_instruction(item)) for item in source_data]
    return b"".join(chunks)

def format_bytes(bytecode: bytes) -> str:
    """Форматирует байты в шестнадцатеричный вид по 5 байт на команду."""
    lines = []
    for idx in range(0, len(bytecode), CMD_SIZE):
        chunk = bytecode[idx : idx + CMD_SIZE]
        lines.append(", ".join(f"0x{b:02X}" for b in chunk))
    return "\n".join(lines)

def main() -> None:
    """Точка входа CLI-приложения ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ (Вариант 15)")
    parser.add_argument("src", help="Путь к исходному JSON-файлу")
    parser.add_argument("out", help="Путь к двоичному файлу-результату")
    parser.add_argument(
        "--test", action="store_true", help="Режим тестирования"
    )
    args = parser.parse_args()

    with open(args.src, "r", encoding="utf-8") as file:
        source_data = json.load(file)

    bytecode = assemble_program(source_data)
    with open(args.out, "wb") as out_file:
        out_file.write(bytecode)

    print(f"Размер двоичного файла: {len(bytecode)} байт")
    if args.test:
        print(format_bytes(bytecode))

if __name__ == "__main__":
    main()
