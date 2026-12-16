"""Интерпретатор учебной виртуальной машины (Вариант 15)."""

import argparse
import csv

CMD_SIZE = 5
BYTE_ORDER = "little"
REG_COUNT = 128
MEM_SIZE = 2048
OP_LOAD_CONST = 153
OP_READ_MEM = 189
OP_WRITE_MEM = 6
OP_GT = 244

def decode_instruction(chunk: bytes) -> dict[str, int]:
    """Декодирует 5 байт машинной команды в словарь полей."""
    word = int.from_bytes(chunk, byteorder=BYTE_ORDER)
    opcode = word & 0xFF
    reg_b = (word >> 8) & 0x7F
    if opcode == OP_LOAD_CONST:
        return {"A": opcode, "B": reg_b, "C": (word >> 15) & 0x1FFFFFF}
    if opcode in (OP_READ_MEM, OP_GT):
        return {"A": opcode, "B": reg_b, "C": (word >> 15) & 0x7FF}
    if opcode == OP_WRITE_MEM:
        offset = (word >> 15) & 0x3F
        reg_d = (word >> 21) & 0x7F
        return {"A": opcode, "B": reg_b, "C": offset, "D": reg_d}
    raise ValueError(f"Неизвестный код операции: {opcode}")

class VirtualMachine:
    """Модель УВМ с раздельной памятью команд и данных."""

    def __init__(self) -> None:
        """Инициализирует регистры и память данных."""
        self.regs: list[int] = [0] * REG_COUNT
        self.data_mem: list[int] = [0] * MEM_SIZE

    def execute_command(self, cmd: dict[str, int]) -> None:
        """Выполняет одну декодированную команду."""
        opcode = cmd["A"]
        if opcode == OP_LOAD_CONST:
            self.regs[cmd["B"]] = cmd["C"]
        elif opcode == OP_READ_MEM:
            self.regs[cmd["B"]] = self.data_mem[cmd["C"]]
        elif opcode == OP_WRITE_MEM:
            addr = self.regs[cmd["D"]] + cmd["C"]
            self.data_mem[addr] = self.regs[cmd["B"]]
        elif opcode == OP_GT:
            left = self.regs[cmd["B"]]
            right = self.data_mem[cmd["C"]]
            self.regs[cmd["B"]] = int(left > right)
        else:
            raise ValueError(f"Команда не поддерживается: {opcode}")

    def run(self, code_mem: bytes) -> None:
        """Выполняет основной цикл интерпретатора по памяти команд."""
        for pc in range(0, len(code_mem), CMD_SIZE):
            chunk = code_mem[pc : pc + CMD_SIZE]
            if len(chunk) < CMD_SIZE:
                raise ValueError("Неполная команда в памяти программ")
            cmd = decode_instruction(chunk)
            self.execute_command(cmd)

def save_csv_dump(
    memory: list[int], start: int, end: int, dump_path: str
) -> None:
    """Сохраняет срез памяти данных в CSV-файл."""
    with open(dump_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["address", "value"])
        for addr in range(start, end + 1):
            writer.writerow([addr, memory[addr]])

def parse_range(range_str: str) -> tuple[int, int]:
    """Разбирает строку диапазона адресов вида start:end."""
    parts = range_str.split(":")
    if len(parts) != 2:
        raise ValueError("Диапазон должен быть в формате start:end")
    return int(parts[0]), int(parts[1])

def main() -> None:
    """Точка входа CLI-приложения интерпретатора."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("bin", help="Путь к бинарному файлу программы")
    parser.add_argument("dump", help="Путь к выходному CSV-файлу дампа")
    parser.add_argument("range", help="Диапазон адресов памяти (start:end)")
    args = parser.parse_args()

    start_addr, end_addr = parse_range(args.range)
    with open(args.bin, "rb") as bin_file:
        code_mem = bin_file.read()

    vm = VirtualMachine()
    vm.run(code_mem)
    save_csv_dump(vm.data_mem, start_addr, end_addr, args.dump)

if __name__ == "__main__":
    main()
