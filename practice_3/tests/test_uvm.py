"""Модульные тесты ассемблера и интерпретатора УВМ (Вариант 15)."""

import json
import unittest
from pathlib import Path
from practice_3.src.assembler import assemble_program
from practice_3.src.interpreter import VirtualMachine

BASE_DIR = Path(__file__).resolve().parent.parent / "examples"

class TestUVM(unittest.TestCase):
    """Тесты кодирования и выполнения программ УВМ."""

    def test_spec_encoding(self) -> None:
        """Проверяет побайтовое соответствие тестам из спецификации."""
        with open(BASE_DIR / "spec_tests.json", "r", encoding="utf-8") as file:
            data = json.load(file)
        bytecode = assemble_program(data)
        expected = bytes([
            0x99, 0xD1, 0xF0, 0x01, 0x00,
            0xBD, 0x0F, 0x61, 0x01, 0x00,
            0x06, 0xF1, 0xF0, 0x09, 0x00,
            0xF4, 0x2A, 0x56, 0x01, 0x00,
        ])
        self.assertEqual(bytecode, expected)

    def test_vector_gt_examples(self) -> None:
        """Проверяет поэлементное '>' для векторов длины 8 на 3 примерах."""
        cases = [
            ("vector_gt_1.json", [0, 1, 0, 1, 0, 1, 0, 1]),
            ("vector_gt_2.json", [1, 1, 1, 1, 1, 1, 1, 1]),
            ("vector_gt_3.json", [0, 0, 0, 0, 0, 0, 0, 0]),
        ]
        for filename, expected_vec in cases:
            with open(BASE_DIR / filename, "r", encoding="utf-8") as file:
                bytecode = assemble_program(json.load(file))
            vm = VirtualMachine()
            vm.run(bytecode)
            self.assertEqual(vm.data_mem[16:24], expected_vec)

if __name__ == "__main__":
    unittest.main()
