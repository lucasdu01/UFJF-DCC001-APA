# TP — Redução 3-SAT ≤ₚ Independent Set

Trabalho Prático de **Análise e Projeto de Algoritmos** (DCC001 — UFJF).

Implementação da redução polinomial de **3-SAT** para **Independent Set** e validação experimental da corretude nos dois sentidos:

> φ é satisfatível ⇔ o grafo G = reduzir(φ) possui um conjunto independente de tamanho ≥ k

## Integrantes

| Nome | Matrícula |
|---|---|
| Lucas Gonçalves Rocha | 202265187C |
| Felipe Sachetto Henriques | 202265026AB |
| Felipe Iglesias Cordeiro Leite | 202465031B |

## A redução

- Cada literal de cada cláusula vira um **vértice** (`nv = 3m`).
- Os 3 vértices de uma cláusula formam um **triângulo**.
- Vértices com literais **opostos** (`x` e `¬x`) são ligados por uma **aresta de conflito**.
- `k = m` (número de cláusulas).

Formato da instância (Anexo A): `(nv, arestas, k)`. Solução: lista de vértices.

## Estrutura

```
.
├── instancias/        # fórmulas 3-CNF no formato DIMACS (.cnf)
├── reducao.py           # carregarInstancia, reduzir, verificar (ida/volta: em andamento)
├── requirements.txt   # dependências dos oráculos de teste
└── README.md
```

## Como executar

Requer Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python reducao.py                # executar a partir da raiz do repositório
```

## Status

- [x] `carregarInstancia` (DIMACS)
- [x] `reduzir`
- [x] `verificar`
- [ ] `ida`
- [ ] `volta`
- [ ] Avaliador de fórmula independente
- [ ] Gerador aleatório de fórmulas 3-CNF
- [ ] Oráculos (SAT solver + solver exato de Independent Set)
- [ ] Harness de testes (≥ 10 fórmulas, incluindo insatisfatíveis)

## Referências

- Cormen et al., *Introduction to Algorithms*, cap. 34 (NP-completude).
- Kleinberg & Tardos, *Algorithm Design*, §8.2 (3-SAT ≤ₚ Independent Set).
- Karp, *Reducibility among Combinatorial Problems*, 1972.
