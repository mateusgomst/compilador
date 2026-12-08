from dataclasses import dataclass
from typing import Any, List


@dataclass
class Programa:
    comandos: List[Any]
    linha: int
    coluna: int


@dataclass
class Atribuicao:
    nome: str
    expr: Any
    linha: int
    coluna: int


@dataclass
class Print:
    expr: Any
    linha: int
    coluna: int


@dataclass
class If:
    cond: Any
    bloco: List[Any]
    senao: List[Any]  # lista vazia quando não há else
    linha: int
    coluna: int


@dataclass
class While:
    cond: Any
    bloco: List[Any]
    linha: int
    coluna: int


@dataclass
class Condicao:
    op: str
    esq: Any
    dir: Any
    linha: int  # posição do operador relacional
    coluna: int


@dataclass
class BinOp:
    op: str
    esq: Any
    dir: Any
    linha: int  # posição do operador
    coluna: int


@dataclass
class Num:
    valor: float
    linha: int
    coluna: int


@dataclass
class Var:
    nome: str
    linha: int
    coluna: int


@dataclass
class Neg:
    expr: Any
    linha: int
    coluna: int
