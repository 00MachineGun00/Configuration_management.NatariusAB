"""Ассемблер для учебной виртуальной машины (Вариант 15)."""

import argparse
import json
from typing import Any

CMD_SIZE = 5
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

def translate_program(source_data: list[dict[str, Any]]) -> list[dict[str, int]]:
    """Транслирует список JSON-команд в промежуточное представление."""
    return [parse_instruction(item) for item in source_data]

def format_ir(ir_list: list[dict[str, int]]) -> str:
    """Форматирует промежуточное представление для режима тестирования."""
    lines = []
    for cmd in ir_list:
        parts = [f"{k}={v}" for k, v in cmd.items()]
        lines.append(", ".join(parts))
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

    ir_list = translate_program(source_data)
    if args.test:
        print(format_ir(ir_list))

if __name__ == "__main__":
    main()
