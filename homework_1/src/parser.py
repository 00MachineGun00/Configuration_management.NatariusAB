"""Синтаксический анализатор учебного конфигурационного языка."""

from lark import Lark

GRAMMAR = r"""
    start: statement*

    ?statement: const_def
              | dict_block

    const_def: "(" "define" NAME value ")"

    dict_block: "begin" pair* "end"
    pair: NAME ":=" value ";"

    ?value: NUMBER        -> number
          | dict_block
          | const_ref

    const_ref: "$(" NAME ")"

    NAME: /[_a-zA-Z][_a-zA-Z0-9]*/
    NUMBER: /[+-]?\d+\.?\d*[eE][+-]?\d+/

    SINGLE_COMMENT: /NB\.[^\n]*/
    MULTI_COMMENT: /%\{[\s\S]*?%\}/

    %ignore /[ \t\r\n]+/
    %ignore SINGLE_COMMENT
    %ignore MULTI_COMMENT
"""


def get_parser() -> Lark:
    """Создает и возвращает экземпляр LALR-парсера для языка."""
    return Lark(GRAMMAR, parser="lalr")
