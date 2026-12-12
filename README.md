# TP — Redução 3-SAT ≤ₚ Independent Set

Trabalho Prático de **Análise e Projeto de Algoritmos** (DCC001 — UFJF).

Implementação da redução polinomial de **3-SAT** para **Independent Set** e validação experimental de que ela é correta nos dois sentidos:

> φ é satisfatível ⇔ o grafo G = reduzir(φ) possui um conjunto independente de tamanho ≥ k

## Integrantes

| Nome | Matrícula |
|---|---|
| Lucas Gonçalves Rocha | 202265187C |
| Felipe Sachetto Henriques | 202265026AB |
| Felipe Iglesias Cordeiro Leite | 202465031B |

---

## A redução

Dada φ em 3-CNF com `n` variáveis e `m` cláusulas, `reduzir` constrói o grafo G:

1. **Vértices:** cada literal de cada cláusula vira um vértice. O literal `i` (0, 1 ou 2) da cláusula `j` é o vértice `3j + i`, logo `nv = 3m`.
2. **Arestas de triângulo:** os 3 vértices de uma mesma cláusula são ligados entre si. Assim, um conjunto independente tem **no máximo 1 vértice por cláusula**.
3. **Arestas de conflito:** vértices com literais opostos (`x` e `¬x`) são ligados. Assim, um conjunto independente **nunca escolhe uma variável como verdadeira e falsa ao mesmo tempo**.
4. **k = m.**

Formato da instância (Anexo A): `(nv, arestas, k)`. Solução: lista de vértices.

### Exemplo — `instancias/teste01.cnf`

φ = (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3)

```
Cláusula 1:  0:x1 ── 1:x2 ── 2:¬x3      (triângulo 0-1-2)
Cláusula 2:  3:¬x1 ─ 4:x2 ── 5:x3       (triângulo 3-4-5)
Conflitos:   0 ── 3  (x1 / ¬x1)    2 ── 5  (¬x3 / x3)
k = 2
```

Com a atribuição {x1: V, x2: F, x3: V}, a `ida` escolhe `[0, 5]`, que é um conjunto independente de tamanho 2.

### Traduções de solução (prova de corretude como algoritmo)

| Função | Sentido | Ideia |
|---|---|---|
| `ida` | atribuição → conjunto independente | Em cada cláusula, escolhe o vértice de um literal verdadeiro. Dá 1 vértice por triângulo (|S| = m = k) e nunca `x` com `¬x`, pois os dois não são verdadeiros juntos. |
| `volta` | conjunto independente → atribuição | Com \|S\| ≥ m e no máximo 1 por triângulo, há exatamente 1 vértice por cláusula. Cada vértice escolhido torna seu literal verdadeiro; variáveis não mencionadas recebem `False`. Não há contradição por causa das arestas de conflito. |

### Complexidade

| Função | Custo | Observação |
|---|---|---|
| `reduzir` | O(m²) | A etapa de conflitos compara pares de vértices. Polinomial, como exige a redução. |
| `verificar` | O(nv + \|E\|) | Verificador polinomial do Independent Set. |
| `ida` | O(m) | No máximo 3 literais por cláusula. |
| `volta` | O(n + m) | Inicializa n variáveis e percorre os m vértices escolhidos. |

---

## Estrutura

```
.
├── reducao.py         # carregarInstancia, reduzir, verificar, ida, volta
├── avaliador.py       # avaliador independente de fórmulas CNF (passo 6)
├── gerador.py         # gerador de fórmulas 3-CNF aleatórias em DIMACS
├── oraculos.py        # SAT solver (PySAT) + solver exato de Independent Set
├── harness.py         # protocolo de testes da Seção 4.2
├── instancias/        # fórmulas de exemplo (.cnf); geradas/ é criada pelo harness
├── requirements.txt   # dependência dos oráculos de teste
└── README.md
```

**Bibliotecas externas:** a redução, a `ida`, a `volta`, o avaliador e o gerador usam só Python puro. A única dependência externa é o **PySAT**, usado **apenas** no oráculo de teste, como permite a Seção 4.1. O solver de Independent Set foi implementado pelo grupo (branch-and-bound) e não usa bibliotecas de grafos.

---

## Como executar

Requer **Python 3.9 ou superior**. Todos os comandos são executados **na raiz do repositório**.

### macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 harness.py
```

### Linux

```bash
python3 -m venv .venv            # no Ubuntu/Debian, se falhar: sudo apt install python3-venv
source .venv/bin/activate
pip install -r requirements.txt

python3 harness.py
```

### Windows

No **PowerShell**:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1       # se bloquear: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt

py harness.py
```

No **Prompt de Comando (cmd)**, troque a ativação por `.venv\Scripts\activate.bat`.

> Com o ambiente virtual ativado, `python` também funciona no lugar de `python3` / `py`.

### Comandos disponíveis

| Comando | O que faz |
|---|---|
| `python3 harness.py` | Roda o protocolo completo em `instancias/*.cnf` e em 14 fórmulas aleatórias |
| `python3 harness.py --markdown` | Idem, imprimindo também a tabela de resultados em Markdown |
| `python3 harness.py arquivo.cnf ...` | Testa só os arquivos indicados |
| `python3 reducao.py [arquivo.cnf]` | Mostra a redução passo a passo (padrão: `teste01.cnf`) |
| `python3 gerador.py -n 6 -m 30 -q 5 -s 7` | Gera 5 fórmulas com n = 6, m = 30 e semente 7 |
| `python3 avaliador.py` | Autoteste do avaliador |

No Windows, troque `python3` por `py`.

---

## Validação experimental

Para cada fórmula, `harness.py` executa o protocolo da Seção 4.2:

1. **Classifica** φ com SAT solver (PySAT, Glucose 4).
2. **Reduz:** `I = reduzir(φ)`.
3. **Resolve** I com o solver exato de Independent Set (`oraculos.py`).
4. **Equivalência:** o solver de IS responde "sim" ⇔ φ é satisfatível (inclui os casos UNSAT, em que deve responder "não").
5. **Ida:** se φ é SAT, `verificar(I, ida(atribuição))` deve ser `True`.
6. **Volta:** se I tem solução, `volta(solução)` deve satisfazer φ, conferido pelo avaliador independente (`avaliador.py`).

As fórmulas aleatórias são geradas com **semente fixa (42)**, então os resultados são reproduzíveis. Os tamanhos variam a razão m/n para produzir casos satisfatíveis e insatisfatíveis (a transição de fase do 3-SAT aleatório fica em m/n ≈ 4,26).

### Solver exato de Independent Set

O solver de `oraculos.py` é **genérico**: recebe apenas `(nv, arestas, k)` e não usa nenhuma informação sobre φ, o que evita um teste circular. Ele é um branch-and-bound sobre bitsets:

- **Regra de redução:** vértices de grau ≤ 1 entram direto na solução.
- **Ramificação:** no vértice de maior grau, testa incluí-lo ou excluí-lo.
- **Poda:** um conjunto independente tem no máximo 1 vértice por clique. Se |S| + (nº de cliques de uma cobertura gulosa dos vértices restantes) < k, o ramo é descartado.

O solver foi validado contra força bruta em 400 grafos aleatórios.

### Resultados

16/16 fórmulas aprovadas (11 satisfatíveis, 5 insatisfatíveis). Tempos medidos num MacBook Air.

| Fórmula | n | m | nv | \|E\| | SAT? | IS ≥ k? | Equiv. | Ida | Volta | Tempo IS (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| teste01.cnf | 3 | 2 | 6 | 8 | SIM | SIM | OK | OK | OK | 0.000 |
| teste02.cnf | 3 | 4 | 12 | 24 | SIM | SIM | OK | OK | OK | 0.000 |
| aleatoria01_n3_m4.cnf | 3 | 4 | 12 | 22 | SIM | SIM | OK | OK | OK | 0.000 |
| aleatoria02_n4_m6.cnf | 4 | 6 | 18 | 34 | SIM | SIM | OK | OK | OK | 0.000 |
| aleatoria03_n5_m10.cnf | 5 | 10 | 30 | 75 | SIM | SIM | OK | OK | OK | 0.000 |
| aleatoria04_n5_m21.cnf | 5 | 21 | 63 | 254 | SIM | SIM | OK | OK | OK | 0.006 |
| aleatoria05_n6_m12.cnf | 6 | 12 | 36 | 82 | SIM | SIM | OK | OK | OK | 0.001 |
| aleatoria06_n6_m36.cnf | 6 | 36 | 108 | 574 | NÃO | NÃO | OK | — | — | 0.025 |
| aleatoria07_n7_m20.cnf | 7 | 20 | 60 | 190 | SIM | SIM | OK | OK | OK | 0.002 |
| aleatoria08_n4_m30.cnf | 4 | 30 | 90 | 587 | NÃO | NÃO | OK | — | — | 0.013 |
| aleatoria09_n8_m24.cnf | 8 | 24 | 72 | 235 | SIM | SIM | OK | OK | OK | 0.018 |
| aleatoria10_n5_m40.cnf | 5 | 40 | 120 | 825 | NÃO | NÃO | OK | — | — | 0.030 |
| aleatoria11_n10_m42.cnf | 10 | 42 | 126 | 515 | SIM | SIM | OK | OK | OK | 0.277 |
| aleatoria12_n10_m60.cnf | 10 | 60 | 180 | 983 | NÃO | NÃO | OK | — | — | 0.701 |
| aleatoria13_n12_m52.cnf | 12 | 52 | 156 | 630 | SIM | SIM | OK | OK | OK | 0.057 |
| aleatoria14_n12_m80.cnf | 12 | 80 | 240 | 1440 | NÃO | NÃO | OK | — | — | 12.146 |

"—" indica que o passo não se aplica: em fórmulas insatisfatíveis não há atribuição para a `ida` nem solução de IS para a `volta`.

### Observação: o gargalo é o solver do alvo

A redução é polinomial, mas resolver Independent Set de forma exata não é. Os casos mais caros são os **insatisfatíveis**, em que o solver precisa provar que não existe conjunto independente de tamanho m. Em testes exploratórios, uma fórmula com n = 20 e m = 85, perto da transição de fase, levou cerca de **43 s**. Por isso o conjunto padrão vai até n = 12, o que mantém a execução completa em poucos segundos.

---

## Uso de Inteligência Artificial

Conforme a orientação do professor, a IA **não** foi usada para escrever o código da redução nem das traduções de solução.

**Apoio ao raciocínio e validação:**
- Explicação dos conceitos da redução 3-SAT ≤ₚ Independent Set (literais, cláusulas, triângulos, arestas de conflito) e da lógica da `ida` e da `volta`, com exemplos no papel.
- Explicação de recursos da linguagem Python (laços com `enumerate`, dicionários, divisão inteira e resto).
- Revisão do código escrito pelo grupo, apontando erros para o próprio grupo corrigir.
- Apoio na implementação deste README.

As funções `carregarInstancia`, `reduzir`, `verificar`, `ida` e `volta`, em `reducao.py`, foram escritas pelo grupo.

---

## Referências

- T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein. *Introduction to Algorithms*, cap. 34 (NP-completude).
- J. Kleinberg, É. Tardos. *Algorithm Design*, §8.2 (3-SAT ≤ₚ Independent Set).
- M. R. Garey, D. S. Johnson. *Computers and Intractability*. W. H. Freeman, 1979.
- R. M. Karp. *Reducibility among Combinatorial Problems*, 1972.
