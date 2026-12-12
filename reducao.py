import sys


def _logger(debug):                                          # DEVOLVE print SE debug=True, SENÃO UMA FUNÇÃO QUE NÃO FAZ NADA
    return print if debug else (lambda *args, **kwargs: None)
########################################################################################################################################
########################################################################################################################################
# CARREGAR INSTÂNCIA: LÊ UMA FÓRMULA 3-SAT DE UM ARQUIVO .CNF (FORMATO DIMACS)
def carregarInstancia(arquivo):                              # RECEBE O CAMINHO DO ARQUIVO .CNF
    n = 0                                                    # QUANTIDADE DE VARIÁVEIS
    clausulas = []                                           # LISTA DE CLÁUSULAS (TUPLAS DE 3 LITERAIS)
    with open(arquivo, encoding="utf-8") as f:               
        for linha in f:                                      # PERCORRE O ARQUIVO LINHA POR LINHA
            partes = linha.split()                           # QUEBRA A LINHA: "1 2 -3 0" -> ["1", "2", "-3", "0"]
            if not partes or partes[0] == "c":               # LINHA VAZIA OU COMENTÁRIO?
                continue                                     # PULA PRA PRÓXIMA LINHA
            if partes[0] == "p":                             # CABEÇALHO "p cnf n m"?
                n = int(partes[2])                           # PEGA O N (QUANTIDADE DE VARIÁVEIS)
                continue                                     # PULA PRA PRÓXIMA LINHA
            literais = [int(x) for x in partes if x != "0"]  # CONVERTE PRA NÚMERO E DESCARTA O 0 DO FINAL
            clausulas.append(tuple(literais))                # GUARDA A CLÁUSULA COMO TUPLA
    return n, clausulas                                      # DEVOLVE O N E A LISTA DE CLÁUSULAS
########################################################################################################################################
########################################################################################################################################
# FORMATAR FÓRMULA: TRANSFORMA A LISTA DE CLÁUSULAS NO TEXTO DA φ
def formatarFormula(clausulas):                                         # RECEBE A LISTA DE CLÁUSULAS
    textos = []                                                         # GUARDA O TEXTO DE CADA CLÁUSULA
    for clausula in clausulas:                                          # PERCORRE CLÁUSULA POR CLÁUSULA
        literais = [f"x{l}" if l > 0 else f"¬x{-l}" for l in clausula]  # CONVERTE: 1 -> x1, -3 -> ¬x3
        textos.append("(" + " ∨ ".join(literais) + ")")                 # JUNTA OS LITERAIS COM OU, ENTRE PARÊNTESES
    return " ∧ ".join(textos)                                           # JUNTA AS CLÁUSULAS COM E
########################################################################################################################################
########################################################################################################################################
# REDUZIR: TRANSFORMA A FÓRMULA 3-SAT EM UMA INSTÂNCIA DE INDEPENDENT SET (nv, arestas, k)
def reduzir(instancia, debug=False):                        # RECEBE A INSTÂNCIA (n, clausulas); debug=True MOSTRA AS CONFERÊNCIAS
    print = _logger(debug)                                  # SEM debug, OS print ABAIXO NÃO MOSTRAM NADA
    n, clausulas = instancia                                # SEPARA O N E A LISTA DE CLÁUSULAS

    # ETAPA 1: CADA LITERAL DE CADA CLÁUSULA VIRA UM VÉRTICE
    vertices = []                                           # vertices[v] = LITERAL QUE O VÉRTICE v REPRESENTA
    for clausula in clausulas:                              # PERCORRE CLÁUSULA POR CLÁUSULA
        for literal in clausula:                            # PERCORRE OS 3 LITERAIS DA CLÁUSULA
            vertices.append(literal)                        # CRIA UM VÉRTICE NOVO PRA ESSE LITERAL
    nv = len(vertices)                                      # TOTAL DE VÉRTICES (3 x m)

    # CONFERÊNCIA DA ETAPA 1 
    print("\nTotal de vértices (nv):", nv)                          # MOSTRA QUANTOS VÉRTICES FORAM CRIADOS
    for v, literal in enumerate(vertices):                          # PERCORRE OS VÉRTICES JUNTO COM SEU NÚMERO
        texto = f"x{literal}" if literal > 0 else f"¬x{-literal}"   # CONVERTE: 1 -> x1, -3 -> ¬x3
        print(f"  Vértice {v}: {texto} (cláusula {v // 3 + 1})")    # MOSTRA O VÉRTICE, O LITERAL E A CLÁUSULA


    # ETAPA 2: LIGA OS 3 VÉRTICES DE CADA CLÁUSULA ENTRE SI (TRIÂNGULO)
    arestas = []                                            # LISTA DE ARESTAS DO GRAFO
    for j in range(len(clausulas)):                         # PERCORRE AS CLÁUSULAS PELO ÍNDICE (0, 1, 2, ...)
        inicio = 3 * j                                      # PRIMEIRO VÉRTICE DA CLÁUSULA j
        arestas.append((inicio, inicio + 1))                # LIGA O 1º COM O 2º
        arestas.append((inicio, inicio + 2))                # LIGA O 1º COM O 3º
        arestas.append((inicio + 1, inicio + 2))            # LIGA O 2º COM O 3º

    # CONFERÊNCIA DA ETAPA 2 (TEMPORÁRIA, SAI DEPOIS)
    print("\nArestas dos triângulos:")                        # TÍTULO DA CONFERÊNCIA
    for j in range(len(clausulas)):                         # PERCORRE OS TRIÂNGULOS
        triangulo = arestas[3 * j : 3 * j + 3]              # AS 3 ARESTAS DO TRIÂNGULO j (FICAM SEGUIDAS NA LISTA)
        print(f"  Triângulo {j + 1}:", *triangulo)          # MOSTRA O NÚMERO DO TRIÂNGULO E SUAS ARESTAS


    # ETAPA 3: LIGA OS LITERAIS OPOSTOS (x E ¬x) — ARESTAS DE CONFLITO
    for u in range(nv):                                     # PERCORRE CADA VÉRTICE u
        for v in range(u + 1, nv):                          # COMPARA COM CADA VÉRTICE v QUE VEM DEPOIS DELE
            if vertices[u] == -vertices[v]:                 # SÃO OPOSTOS? (EX: 1 E -1)
                arestas.append((u, v))                      # LIGA OS DOIS (ARESTA DE CONFLITO)

    # CONFERÊNCIA DA ETAPA 3 
    print("\nArestas de conflito:")                                             
    for u, v in arestas[3 * len(clausulas):]:                               # AS DE CONFLITO VÊM DEPOIS DAS DOS TRIÂNGULOS
        tu = f"x{vertices[u]}" if vertices[u] > 0 else f"¬x{-vertices[u]}"  # TEXTO DO LITERAL DE u
        tv = f"x{vertices[v]}" if vertices[v] > 0 else f"¬x{-vertices[v]}"  # TEXTO DO LITERAL DE v
        print(f"  ({u}, {v}): {tu} ↔ {tv}")                                 # MOSTRA A ARESTA E OS LITERAIS QUE ELA LIGA

    # ETAPA 4: DEFINE O k = m (NÚMERO DE CLÁUSULAS)
    k = len(clausulas)                                      # UM VÉRTICE POR TRIÂNGULO

    # CONFERÊNCIA DA ETAPA 4
    print("\nk =", k)                                        

    return nv, arestas, k                                   # DEVOLVE A INSTÂNCIA DE INDEPENDENT SET
########################################################################################################################################
########################################################################################################################################
# VERIFICAR: CONFERE SE A SOLUÇÃO É UM CONJUNTO INDEPENDENTE VÁLIDO DA INSTÂNCIA
def verificar(instancia, solucao, debug=False):             # RECEBE (nv, arestas, k) E UMA LISTA DE VÉRTICES; debug=True MOSTRA OS PASSOS
    print = _logger(debug)                                  # SEM debug, OS print ABAIXO NÃO MOSTRAM NADA
    nv, arestas, k = instancia                              # SEPARA O GRAFO E O k
    escolhidos = set(solucao)                               # VÉRTICES ESCOLHIDOS, SEM REPETIDOS
    print(f"\nVerificando a solução {solucao}:")            # TÍTULO DA VERIFICAÇÃO

    # PASSO 1: TAMANHO - PRECISA TER PELO MENOS k VÉRTICES DIFERENTES
    if len(escolhidos) < k:                                 # TEM MENOS QUE k?
        print(f"  Passo 1 (tamanho): {len(escolhidos)} vértice(s), precisa de {k} -> REPROVADA")  # MOSTRA A FALHA
        return False                                        # REPROVADA
    print(f"  Passo 1 (tamanho): {len(escolhidos)} vértice(s), k = {k} -> OK")  # MOSTRA QUE PASSOU

    # PASSO 2: TODO VÉRTICE ESCOLHIDO PRECISA EXISTIR NO GRAFO (DE 0 ATÉ nv - 1)
    for v in escolhidos:                                    # PERCORRE OS VÉRTICES ESCOLHIDOS
        if v < 0 or v >= nv:                                # ESTÁ FORA DO GRAFO?
            print(f"  Passo 2 (existência): vértice {v} não existe -> REPROVADA")  # MOSTRA A FALHA
            return False                                    # REPROVADA
    print(f"  Passo 2 (existência): todos entre 0 e {nv - 1} -> OK")  # MOSTRA QUE PASSOU

    # PASSO 3: NÃO PODE EXISTIR ARESTA ENTRE DOIS VÉRTICES ESCOLHIDOS
    for u, v in arestas:                                    # PERCORRE TODAS AS ARESTAS DO GRAFO
        if u in escolhidos and v in escolhidos:             # AS DUAS PONTAS DA ARESTA FORAM ESCOLHIDAS?
            print(f"  Passo 3 (independência): aresta ({u}, {v}) entre escolhidos -> REPROVADA")  # MOSTRA A FALHA
            return False                                    # REPROVADA
    print("  Passo 3 (independência): nenhuma aresta entre escolhidos -> OK")  # MOSTRA QUE PASSOU

    print("  Resultado: CONJUNTO INDEPENDENTE VÁLIDO!")     # MOSTRA O RESULTADO FINAL
    return True                                             # PASSOU NOS 3 PASSOS: É UM CONJUNTO INDEPENDENTE!                                                               
########################################################################################################################################
########################################################################################################################################
# IDA: DADO UMA INSTÂNCIA DE 3-SAT E UMA ATRIBUIÇÃO, DEVOLVE OS VÉRTICES ESCOLHIDOS PELA REDUÇÃO
def ida(n, clausulas, instancia, atribuicao, debug=False):  # RECEBE (n, clausulas), (nv, arestas, k), UMA LISTA DE VALORES PARA CADA VARIÁVEL; debug=True MOSTRA OS PASSOS
    print = _logger(debug)                                  # SEM debug, OS print ABAIXO NÃO MOSTRAM NADA
    escolhidos = []                                         # LISTA DE VÉRTICES ESCOLHIDOS PELA REDUÇÃO
    for i, clausula in enumerate(clausulas):                # PERCORRE CADA CLÁUSULA JUNTO COM SEU ÍNDICE (0, 1, 2, ...)
        for j, literal in enumerate(clausula):              # PERCORRE CADA LITERAL JUNTO COM SEU ÍNDICE (0, 1, 2)
            var = abs(literal)                              # PEGA O NÚMERO DA VARIÁVEL (1, 2, 3, ...) DO LITERAL
            valor = atribuicao[var]                         # PEGA O VALOR ATRIBUÍDO A ESSA VARIÁVEL (True OU False)
            if (literal > 0 and valor == 1) or (literal < 0 and valor == 0): # O LITERAL É SATISFEITO PELA ATRIBUIÇÃO?
                v = i * 3 + j                               # CALCULA O VÉRTICE CORRESPONDENTE AO LITERAL (0, 1, 2, 3, ...)
                escolhidos.append(v)                        # ADICIONA O VÉRTICE À LISTA DE ESCOLHIDOS
                break                                       # PULA PARA A PRÓXIMA CLÁUSULA (NÃO PRECISA VER OS OUTROS LITERAIS)
    return escolhidos                                       # DEVOLVE A LISTA DE VÉRTICES ESCOLHIDOS PELA REDUÇÃO
########################################################################################################################################
########################################################################################################################################
def volta(n, clausulas, instancia, solucao, debug=False):   # RECEBE (n, clausulas), (nv, arestas, k), UMA LISTA DE VÉRTICES; debug=True MOSTRA OS PASSOS
    print = _logger(debug)                                  # SEM debug, OS print ABAIXO NÃO MOSTRAM NADA
    atribuicao = {}                                         # DICIONÁRIO QUE GUARDA O VALOR DE CADA VARIÁVEL (1, 2, 3, ...) COMO TRUE OU FALSE
    for v in range(1, n+1):                                 # PERCORRE CADA VARIÁVEL (1, 2, 3, ..., n)
        atribuicao[v] = False                               # INICIALIZA TODOS VARIAVEIS COMO FALSO
    for v in solucao:                                       # PERCORRE CADA VÉRTICE ESCOLHIDO
        clausula = v // 3                                   # CALCULA A CLÁUSULA CORRESPONDENTE AO VÉRTICE (0, 1, 2, ...)
        posicao = v % 3                                     # CALCULA O ÍNDICE DO LITERAL NA CLÁUSULA (0, 1, 2)
        literal = clausulas[clausula][posicao]              # PEGA O LITERAL CORRESPONDENTE AO VÉRTICE
        var = abs(literal)                                  # PEGA O NÚMERO DA VARIÁVEL (1, 2, 3, ...) DO LITERAL
        valor = literal > 0                                 # ATRIBUIÇÃO: SE LITERAL POSITIVO -> True, SE NEGATIVO -> False
        atribuicao[var] = valor                             # GUARDA O VALOR ATRIBUÍDO À VARIÁVEL
    return atribuicao                                       # DEVOLVE A ATRIBUIÇÃO DE VALORES PARA CADA VARIÁVEL (True OU False)
########################################################################################################################################
########################################################################################################################################
# DEMONSTRAÇÃO: SÓ RODA COM "python reducao.py [arquivo.cnf]", NÃO RODA QUANDO OUTRO ARQUIVO FAZ "import reducao"
if __name__ == "__main__":
    arquivo = sys.argv[1] if len(sys.argv) > 1 else "instancias/teste01.cnf"  # ARQUIVO PELA LINHA DE COMANDO (PADRÃO: teste01)
    n, clausulas = carregarInstancia(arquivo)                       # LÊ O ARQUIVO
    print("Variáveis (n):", n)                                      # MOSTRA A QUANTIDADE DE VARIÁVEIS
    print("Cláusulas (m):", len(clausulas))                         # MOSTRA A QUANTIDADE DE CLÁUSULAS
    print("\nφ =", formatarFormula(clausulas))                      # MOSTRA A FÓRMULA

    nv, arestas, k = reduzir((n, clausulas), debug=True)            # RODA O REDUZIR MOSTRANDO AS CONFERÊNCIAS
    print("\nInstância gerada (nv, arestas, k):", (nv, arestas, k)) # MOSTRA A INSTÂNCIA NO FORMATO DO ANEXO A

    if arquivo.endswith("teste01.cnf"):                             # OS CASOS ABAIXO SÓ FAZEM SENTIDO PARA O teste01
        print("verificar [0, 1]:", verificar((nv, arestas, k), [0, 1], debug=True))  # ARESTA DO TRIÂNGULO -> ESPERADO False
        print("verificar [0, 3]:", verificar((nv, arestas, k), [0, 3], debug=True))  # x1 E ¬x1 (CONFLITO) -> ESPERADO False
        print("verificar [0, 5]:", verificar((nv, arestas, k), [0, 5], debug=True))  # x1 E x3 (DA IDA) -> ESPERADO True