"""Avaliador independente de fórmulas CNF (passo 6 do protocolo de testes).

Não depende da redução nem de bibliotecas externas: serve para conferir, de forma
independente, se a atribuição devolvida por `volta` realmente satisfaz φ.

Convenções:
    - clausulas: lista de tuplas de literais inteiros (DIMACS): 3 -> x3, -3 -> ¬x3
    - atribuicao: dict {variavel: bool}, com variáveis de 1 a n
"""

Clausula = tuple[int, ...]
Atribuicao = dict[int, bool]


def valor_literal(literal: int, atribuicao: Atribuicao) -> bool:
    """Valor do literal sob a atribuição. Lança KeyError se a variável não foi atribuída."""
    valor = atribuicao[abs(literal)]
    return valor if literal > 0 else not valor


def avaliar(clausulas: list[Clausula], atribuicao: Atribuicao) -> bool:
    """True se toda cláusula tem pelo menos um literal verdadeiro."""
    return all(
        any(valor_literal(literal, atribuicao) for literal in clausula)
        for clausula in clausulas
    )


def atribuicao_completa(n: int, atribuicao: Atribuicao) -> bool:
    """True se a atribuição define um valor booleano para cada variável de 1 a n (e nada além)."""
    return set(atribuicao) == set(range(1, n + 1)) and all(
        isinstance(v, bool) for v in atribuicao.values()
    )


def clausulas_falsas(clausulas: list[Clausula], atribuicao: Atribuicao) -> list[int]:
    """Índices das cláusulas não satisfeitas. Útil para depurar uma `volta` com erro."""
    return [
        j
        for j, clausula in enumerate(clausulas)
        if not any(valor_literal(literal, atribuicao) for literal in clausula)
    ]


if __name__ == "__main__":
    # φ = (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3)  — instancias/teste01.cnf
    phi = [(1, 2, -3), (-1, 2, 3)]
    casos = [
        ({1: True, 2: False, 3: True}, True),
        ({1: True, 2: False, 3: False}, False),  # cláusula 2 falsa
        ({1: False, 2: True, 3: False}, True),
    ]
    for atribuicao, esperado in casos:
        obtido = avaliar(phi, atribuicao)
        status = "OK" if obtido == esperado else "FALHOU"
        print(f"{atribuicao} -> {obtido} (esperado {esperado}) [{status}]")
