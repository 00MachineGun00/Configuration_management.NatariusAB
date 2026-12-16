"""Точка входа CLI-инструмента трансляции конфигураций."""

import sys
import yaml
from lark.exceptions import LarkError
from src.parser import get_parser
from src.transformer import ConfigTransformer, ConfigError


def translate(text: str) -> str:
    """Транслирует входной текст в формат YAML."""
    parser = get_parser()
    tree = parser.parse(text)
    transformer = ConfigTransformer()
    data = transformer.transform(tree)
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)


def main() -> None:
    """Читает стандартный ввод и выводит результат в стандартный вывод."""
    source = sys.stdin.read()
    try:
        output = translate(source)
        sys.stdout.write(output)
    except (LarkError, ConfigError) as exc:
        sys.stderr.write(f"Ошибка трансляции: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
