"""Транслятор AST-дерева в структуры данных Python."""

from typing import Any
from lark import Transformer, Token


class ConfigError(Exception):
    """Исключение для ошибок трансляции и вычисления констант."""


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора в словари и числа."""

    def __init__(self) -> None:
        """Инициализирует хранилище констант."""
        super().__init__()
        self.constants: dict[str, Any] = {}

    def number(self, items: list[Token]) -> float:
        """Преобразует токен числа в float."""
        return float(items[0].value)

    def const_def(self, items: list[Any]) -> None:
        """Сохраняет объявленную константу."""
        name_token, val = items
        self.constants[name_token.value] = val
        return None

    def const_ref(self, items: list[Token]) -> Any:
        """Вычисляет значение константы по имени."""
        name = items[0].value
        if name not in self.constants:
            raise ConfigError(f"Неизвестная константа: {name}")
        return self.constants[name]

    def pair(self, items: list[Any]) -> tuple[str, Any]:
        """Возвращает пару ключ-значение для словаря."""
        name_token, val = items
        return (name_token.value, val)

    def dict_block(self, items: list[tuple[str, Any]]) -> dict[str, Any]:
        """Собирает словарь из пар ключ-значение."""
        return dict(items)

    def start(self, items: list[Any]) -> dict[str, Any]:
        """Объединяет корневые словари конфигурации."""
        result: dict[str, Any] = {}
        for item in items:
            if isinstance(item, dict):
                result.update(item)
        return result
