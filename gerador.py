"""Gerador de fórmulas 3-CNF aleatórias no formato DIMACS.

Cada cláusula tem exatamente três literais
sobre variáveis DISTINTAS.

OBS: em 3-SAT aleatório a transição de fase fica em m/n ≈ 4,26.
Abaixo disso a maioria das fórmulas é satisfatível.
Bem acima (ex.: m/n ≥ 6) a maioria é insatisfatível. 
A classificação real é feita pelo SAT solver no harness — o gerador não garante nada.

Uso:
    python gerador.py                      # 14 fórmulas padrão em instancias/geradas/
    python gerador.py -n 5 -m 30 -q 3 -s 7 # 3 fórmulas com n=5, m=30, semente 7
"""

import argparse
import random
from pathlib import Path

Clausula = tuple[int, int, int]


def gerar_formula(n: int, m: int, rng: random.Random) -> tuple[int, list[Clausula]]:
    """Gera φ com n variáveis e m cláusulas, cada uma com 3 variáveis distintas e sinais aleatórios."""
    if n < 3:
        raise ValueError("São necessárias pelo menos 3 variáveis para cláusulas com variáveis distintas.")
    if m < 1:
        raise ValueError("A fórmula precisa de pelo menos 1 cláusula.")

    clausulas: list[Clausula] = []
    for _ in range(m):
        variaveis = rng.sample(range(1, n + 1), 3)
        literais = tuple(v if rng.random() < 0.5 else -v for v in variaveis)
        clausulas.append(literais)  # type: ignore[arg-type]
    return n, clausulas


def salvar_dimacs(caminho: Path, n: int, clausulas: list[Clausula], comentario: str = "") -> None:
    """Salva a fórmula em DIMACS (lido por reducao.carregarInstancia)."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    linhas = [f"c {comentario}"] if comentario else []
    linhas.append(f"p cnf {n} {len(clausulas)}")
    linhas += [" ".join(map(str, c)) + " 0" for c in clausulas]
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


# Conjunto padrão: mistura de tamanhos e razões m/n para cobrir SAT e UNSAT.
CONJUNTO_PADRAO: list[tuple[int, int]] = [
    (3, 4), (4, 6), (5, 10), (5, 21), (6, 12),
    (6, 36), (7, 20), (4, 30), (8, 24), (5, 40),
    # Instâncias maiores, perto da transição de fase (m/n ≈ 4,26): as mais difíceis para o solver de IS.
    (10, 42), (10, 60), (12, 52), (12, 80),
]


def gerar_lote(destino: Path, especificacoes: list[tuple[int, int]], semente: int) -> list[Path]:
    """Gera uma fórmula por (n, m) em `especificacoes`. Mesma semente -> mesmos arquivos."""
    rng = random.Random(semente)
    caminhos = []
    for i, (n, m) in enumerate(especificacoes, start=1):
        n, clausulas = gerar_formula(n, m, rng)
        caminho = destino / f"aleatoria{i:02d}_n{n}_m{m}.cnf"
        salvar_dimacs(caminho, n, clausulas, comentario=f"gerada com semente={semente}, n={n}, m={m}")
        caminhos.append(caminho)
    return caminhos


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera fórmulas 3-CNF aleatórias em DIMACS.")
    parser.add_argument("-n", type=int, help="número de variáveis (com -m e -q)")
    parser.add_argument("-m", type=int, help="número de cláusulas")
    parser.add_argument("-q", "--quantidade", type=int, default=10, help="quantidade de fórmulas")
    parser.add_argument("-s", "--semente", type=int, default=42, help="semente (reprodutibilidade)")
    parser.add_argument("-o", "--destino", type=Path, default=Path("instancias/geradas"))
    args = parser.parse_args()

    if args.n is not None and args.m is not None:
        especificacoes = [(args.n, args.m)] * args.quantidade
    else:
        especificacoes = CONJUNTO_PADRAO

    for caminho in gerar_lote(args.destino, especificacoes, args.semente):
        print(caminho)


if __name__ == "__main__":
    main()
