"""Oráculos de teste

1. `classificar_sat`: decide se φ é satisfatível usando um SAT solver (PySAT).
   Se o PySAT não estiver instalado, cai para força bruta (só para n pequeno).

2. `resolver_independent_set`: solver EXATO e GENÉRICO de Independent Set.
   Não usa nenhum conhecimento sobre φ ou sobre a redução. Recebe apenas
   (nv, arestas, k), como qualquer instância de IS. 

   Algoritmo: branch-and-bound com bitsets (inteiros Python).
     - Regra de redução: vértice de grau 0 ou 1 sempre pode entrar na solução.
     - Ramificação: no vértice de maior grau v -> (inclui v) ou (exclui v).
     - Poda: limite superior por cobertura gulosa por cliques — um conjunto
       independente tem no máximo 1 vértice por clique, então
       |S| + (nº de cliques que cobrem os restantes) < k  =>  poda.
"""

from __future__ import annotations

import itertools

Clausula = tuple[int, ...]
Atribuicao = dict[int, bool]
InstanciaIS = tuple[int, list[tuple[int, int]], int]


# ---------------------------------------------------------------------------
# 1. SAT solver
# ---------------------------------------------------------------------------
def classificar_sat(n: int, clausulas: list[Clausula]) -> tuple[bool, Atribuicao | None]:
    """Devolve (satisfatível?, atribuição que satisfaz φ ou None)."""
    try:
        from pysat.solvers import Glucose4
    except ImportError:
        return _sat_forca_bruta(n, clausulas)

    with Glucose4(bootstrap_with=[list(c) for c in clausulas]) as solver:
        if not solver.solve():
            return False, None
        modelo = set(solver.get_model() or [])
    # Variáveis que não aparecem em nenhuma cláusula podem faltar no modelo: valem False.
    return True, {v: v in modelo for v in range(1, n + 1)}


def _sat_forca_bruta(n: int, clausulas: list[Clausula]) -> tuple[bool, Atribuicao | None]:
    if n > 22:
        raise RuntimeError("PySAT não instalado e n grande demais para força bruta (pip install python-sat).")
    for bits in itertools.product((False, True), repeat=n):
        atribuicao = dict(zip(range(1, n + 1), bits))
        if all(any(atribuicao[abs(l)] == (l > 0) for l in c) for c in clausulas):
            return True, atribuicao
    return False, None


# ---------------------------------------------------------------------------
# 2. Solver exato de Independent Set
# ---------------------------------------------------------------------------
class _BuscaIS:
    def __init__(self, nv: int, arestas: list[tuple[int, int]], k: int) -> None:
        self.k = k
        self.vizinhos = [0] * nv  # vizinhos[v] = bitset dos vizinhos de v
        for u, v in arestas:
            if u != v:
                self.vizinhos[u] |= 1 << v
                self.vizinhos[v] |= 1 << u
        self.nos_explorados = 0

    @staticmethod
    def _popcount(conjunto: int) -> int:
        """Nº de bits 1. (int.bit_count() só existe a partir do Python 3.10.)"""
        return bin(conjunto).count("1")

    @staticmethod
    def _bits(conjunto: int):
        while conjunto:
            menor = conjunto & -conjunto
            yield menor.bit_length() - 1
            conjunto ^= menor

    def _limite_cliques(self, candidatos: int) -> int:
        """Nº de cliques numa cobertura gulosa de `candidatos` (limite superior para |IS|)."""
        cliques = 0
        restantes = candidatos
        while restantes:
            v = (restantes & -restantes).bit_length() - 1
            clique_possivel = restantes & self.vizinhos[v]  # quem ainda pode entrar na clique de v
            restantes &= ~(1 << v)
            while clique_possivel:
                u = (clique_possivel & -clique_possivel).bit_length() - 1
                clique_possivel &= self.vizinhos[u]
                restantes &= ~(1 << u)
            cliques += 1
        return cliques

    def buscar(self, candidatos: int, escolhidos: list[int]) -> list[int] | None:
        self.nos_explorados += 1

        # Regra de redução: vértices de grau <= 1 entram direto (existe solução ótima com eles).
        escolhidos = list(escolhidos)
        mudou = True
        while mudou:
            mudou = False
            for v in self._bits(candidatos):
                if self._popcount(self.vizinhos[v] & candidatos) <= 1:
                    escolhidos.append(v)
                    candidatos &= ~((1 << v) | self.vizinhos[v])
                    mudou = True
                    break

        if len(escolhidos) >= self.k:
            return escolhidos
        if not candidatos:
            return None
        if len(escolhidos) + self._limite_cliques(candidatos) < self.k:
            return None  # poda: nem no melhor caso chega a k

        # Ramifica no vértice de maior grau entre os candidatos.
        v = max(self._bits(candidatos), key=lambda x: self._popcount(self.vizinhos[x] & candidatos))
        incluindo = self.buscar(candidatos & ~((1 << v) | self.vizinhos[v]), escolhidos + [v])
        if incluindo is not None:
            return incluindo
        return self.buscar(candidatos & ~(1 << v), escolhidos)


def resolver_independent_set(instancia: InstanciaIS) -> tuple[list[int] | None, int]:
    """Devolve (conjunto independente com >= k vértices ou None, nº de nós explorados)."""
    nv, arestas, k = instancia
    if k <= 0:
        return [], 0
    busca = _BuscaIS(nv, arestas, k)
    solucao = busca.buscar((1 << nv) - 1, [])
    return (sorted(solucao) if solucao is not None else None), busca.nos_explorados
