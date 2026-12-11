"""Harness de testes

Para cada fórmula φ executa o protocolo:
  1. Classifica φ com SAT solver (PySAT).
  2. Reduz: I = reduzir(φ).
  3. Resolve I com solver exato de Independent Set (oraculos.py).
  4. Equivalência: solver de IS diz "sim"  <=>  φ satisfatível.
  5. Ida:   se φ é SAT, verificar(I, ida(atribuição do SAT solver)) deve ser True.
  6. Volta: se I tem solução, volta(solução do solver) deve satisfazer φ
            (conferido pelo avaliador independente, avaliador.py).

Uso:
    python harness.py                        # instancias/*.cnf + instancias/geradas/*.cnf
    python harness.py arquivo1.cnf ...       # só os arquivos indicados
    python harness.py --markdown             # imprime também a tabela em Markdown (para o README)

Código de saída: 0 se todos os testes passarem, 1 caso contrário.
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import reducao
from avaliador import atribuicao_completa, avaliar, clausulas_falsas
from gerador import CONJUNTO_PADRAO, gerar_lote
from oraculos import classificar_sat, resolver_independent_set

OK, FALHOU, NA, PENDENTE = "OK", "FALHOU", "—", "N/I"


@dataclass
class Resultado:
    arquivo: str
    n: int = 0
    m: int = 0
    nv: int = 0
    num_arestas: int = 0
    sat: bool | None = None
    is_sim: bool | None = None
    equivalencia: str = NA
    ida: str = NA
    volta: str = NA
    tempo_is: float = 0.0
    nos: int = 0
    erros: list[str] = field(default_factory=list)

    @property
    def falhou(self) -> bool:
        return FALHOU in (self.equivalencia, self.ida, self.volta) or bool(self.erros)

    @property
    def pendente(self) -> bool:
        return PENDENTE in (self.ida, self.volta)

    @property
    def status(self) -> str:
        if self.falhou:
            return "FALHOU"
        return "pendente (ida/volta N/I)" if self.pendente else "passou"


def _sim_nao(valor: bool | None) -> str:
    return NA if valor is None else ("SIM" if valor else "NÃO")


def testar_formula(caminho: Path) -> Resultado:
    r = Resultado(arquivo=caminho.name)
    n, clausulas = reducao.carregarInstancia(str(caminho))
    r.n, r.m = n, len(clausulas)

    # 1. Classificação por SAT solver
    r.sat, atribuicao_sat = classificar_sat(n, clausulas)

    # 2. Redução
    instancia = reducao.reduzir((n, clausulas))
    r.nv, r.num_arestas = instancia[0], len(instancia[1])

    # 3. Solver exato do problema-alvo
    inicio = time.perf_counter()
    solucao_is, r.nos = resolver_independent_set(instancia)
    r.tempo_is = time.perf_counter() - inicio
    r.is_sim = solucao_is is not None

    if solucao_is is not None and not reducao.verificar(instancia, solucao_is):
        r.erros.append("solver de IS devolveu solução que o verificar rejeita (bug no oráculo)")

    # 4. Equivalência
    r.equivalencia = OK if r.is_sim == r.sat else FALHOU
    if r.equivalencia == FALHOU:
        r.erros.append(f"φ é {'SAT' if r.sat else 'UNSAT'}, mas o solver de IS respondeu {_sim_nao(r.is_sim)}")

    # 5. Ida
    ida = getattr(reducao, "ida", None)
    if r.sat:
        if ida is None:
            r.ida = PENDENTE
        else:
            try:
                solucao_ida = ida(n, clausulas, instancia, atribuicao_sat)
                r.ida = OK if reducao.verificar(instancia, solucao_ida) else FALHOU
                if r.ida == FALHOU:
                    r.erros.append(f"ida devolveu {solucao_ida}, rejeitada pelo verificar")
            except Exception as exc:  # noqa: BLE001 — queremos registrar qualquer erro da dupla
                r.ida = FALHOU
                r.erros.append(f"ida lançou {type(exc).__name__}: {exc}")

    # 6. Volta
    volta = getattr(reducao, "volta", None)
    if solucao_is is not None:
        if volta is None:
            r.volta = PENDENTE
        else:
            try:
                atribuicao_volta = volta(n, clausulas, instancia, solucao_is)
                if not isinstance(atribuicao_volta, dict) or not atribuicao_completa(n, atribuicao_volta):
                    r.volta = FALHOU
                    r.erros.append(f"volta deve devolver dict {{1..{n}: bool}}; devolveu {atribuicao_volta!r}")
                elif avaliar(clausulas, atribuicao_volta):
                    r.volta = OK
                else:
                    r.volta = FALHOU
                    falsas = clausulas_falsas(clausulas, atribuicao_volta)
                    r.erros.append(f"volta devolveu atribuição que deixa falsas as cláusulas {falsas}")
            except Exception as exc:  # noqa: BLE001
                r.volta = FALHOU
                r.erros.append(f"volta lançou {type(exc).__name__}: {exc}")

    return r


# ---------------------------------------------------------------------------
# Saída
# ---------------------------------------------------------------------------
COLUNAS = ["Fórmula", "n", "m", "nv", "|E|", "SAT?", "IS ≥ k?", "Equiv.", "Ida", "Volta", "Tempo IS (s)"]


def _linha(r: Resultado) -> list[str]:
    return [
        r.arquivo, str(r.n), str(r.m), str(r.nv), str(r.num_arestas),
        _sim_nao(r.sat), _sim_nao(r.is_sim), r.equivalencia, r.ida, r.volta, f"{r.tempo_is:.3f}",
    ]


def imprimir_tabela(resultados: list[Resultado]) -> None:
    linhas = [COLUNAS] + [_linha(r) for r in resultados]
    larguras = [max(len(l[i]) for l in linhas) for i in range(len(COLUNAS))]
    for idx, linha in enumerate(linhas):
        print("  ".join(c.ljust(w) for c, w in zip(linha, larguras)))
        if idx == 0:
            print("  ".join("-" * w for w in larguras))


def imprimir_markdown(resultados: list[Resultado]) -> None:
    print("| " + " | ".join(COLUNAS) + " |")
    print("|" + "|".join("---" for _ in COLUNAS) + "|")
    for r in resultados:
        print("| " + " | ".join(_linha(r)) + " |")


def coletar_arquivos(argumentos: list[str]) -> list[Path]:
    if argumentos:
        return [Path(a) for a in argumentos]
    # Regera sempre o lote padrão: é determinístico (semente fixa) e leva milissegundos.
    geradas = gerar_lote(Path("instancias/geradas"), CONJUNTO_PADRAO, semente=42)
    return sorted(Path("instancias").glob("*.cnf")) + geradas


def main() -> int:
    parser = argparse.ArgumentParser(description="Harness de testes da redução 3-SAT -> Independent Set.")
    parser.add_argument("arquivos", nargs="*", help="arquivos .cnf (padrão: instancias/ e instancias/geradas/)")
    parser.add_argument("--markdown", action="store_true", help="imprime também a tabela em Markdown")
    args = parser.parse_args()

    arquivos = coletar_arquivos(args.arquivos)
    resultados = []
    for caminho in arquivos:
        print(f"Testando {caminho} ...", end=" ", flush=True)
        r = testar_formula(caminho)
        print(r.status)
        resultados.append(r)

    print()
    imprimir_tabela(resultados)

    erros = [(r.arquivo, e) for r in resultados for e in r.erros]
    if erros:
        print("\nDetalhes das falhas:")
        for arquivo, erro in erros:
            print(f"  [{arquivo}] {erro}")

    total = len(resultados)
    aprovados = sum(r.status == "passou" for r in resultados)
    num_sat = sum(bool(r.sat) for r in resultados)
    pendentes = any(r.pendente for r in resultados)
    print(f"\nResumo: {aprovados}/{total} fórmulas aprovadas ({num_sat} SAT, {total - num_sat} UNSAT).")
    if pendentes:
        print("Atenção: ida e/ou volta ainda não implementadas em reducao.py (marcadas como N/I).")

    if args.markdown:
        print()
        imprimir_markdown(resultados)

    return 0 if aprovados == total else 1


if __name__ == "__main__":
    sys.exit(main())
