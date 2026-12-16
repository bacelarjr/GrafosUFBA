# ==============================================================================
# Trabalho Prático Algoritmos e Grafos - Interferência na Rede Sem Fio do Campus (UFBA)
#
# Este arquivo implementa as reduções polinomiais exigidas na seção 5.4 do
# trabalho. Em vez de criar buscas próprias para Cobertura de Vértices Mínima
# e Clique Máxima, ambos os problemas são resolvidos transformando a entrada
# e/ou a saída e chamando o resolvedor de Conjunto Independente Máximo.
# ==============================================================================

# Importação das funções dos outros módulos
from grafo import complemento
from independente import backtracking_ci


# Tempo limite padrão em segundos caso quem chamou não informe outro valor
TEMPO_LIMITE_PADRAO = 60.0


def cobertura_minima(grafo, resolvedor=backtracking_ci, limite_s=TEMPO_LIMITE_PADRAO):
    """
    Resolve o problema da Cobertura de Vértices Mínima exclusivamente por
    redução ao problema do Conjunto Independente Máximo (seção 5.4 do PDF).

    A redução usa a equivalência matemática:
        S é conjunto independente de G  <=>  V \\ S é cobertura de vértices de G.

    Como |V \\ S| = n - |S|, maximizar o tamanho do conjunto independente S
    garante automaticamente minimizar o tamanho da cobertura V \\ S.

    Parâmetros:
        grafo (Grafo): grafo de entrada sobre o qual queremos achar a cobertura.
        resolvedor (function): função que resolve o Conjunto Independente Máximo
                               (ex: forca_bruta_ci ou backtracking_ci).
        limite_s (float): tempo máximo em segundos permitido para a execução.

    Retorno:
        tuple: par (cobertura, nos_explorados), onde:
               - cobertura (list ou None): lista com os vértices da cobertura
                 mínima em ordem crescente, ou None se o tempo limite estourar;
               - nos_explorados (int): quantidade de nós explorados pelo resolvedor.
    """
    # Passo 1: executa o resolvedor de conjunto independente no próprio grafo
    # (nesta redução não é necessário transformar o grafo de entrada)
    lista_independente, nos_explorados = resolvedor(grafo, limite_s=limite_s)

    # Verifica se o resolvedor estourou o tempo limite de execução
    if lista_independente is None:
        return None, nos_explorados

    # Passo 2: transforma a lista do conjunto independente em um conjunto (set)
    # para que a verificação "vertice not in conjunto_independente" seja rápida (O(1))
    conjunto_independente = set(lista_independente)

    # Passo 3: monta a cobertura pegando todos os vértices do grafo (V) que
    # não estão no conjunto independente (S), ou seja, calcula V \ S.
    # Como grafo.vertices() percorre de 0 até n-1, a lista já fica ordenada.
    cobertura = []
    for vertice in grafo.vertices():
        if vertice not in conjunto_independente:
            cobertura.append(vertice)

    return cobertura, nos_explorados


def clique_maxima(grafo, resolvedor=backtracking_ci, limite_s=TEMPO_LIMITE_PADRAO):
    """
    Resolve o problema da Clique Máxima exclusivamente por redução ao problema
    do Conjunto Independente Máximo no grafo complemento (seção 5.4 do PDF).

    A redução usa a equivalência matemática:
        K é clique de G  <=>  K é conjunto independente de complemento(G).

    Como o conjunto de vértices não muda ao calcular o complemento, encontrar
    o maior conjunto independente em complemento(G) devolve diretamente a
    maior clique de G.

    Parâmetros:
        grafo (Grafo): grafo de entrada sobre o qual queremos achar a clique.
        resolvedor (function): função que resolve o Conjunto Independente Máximo
                               (ex: forca_bruta_ci ou backtracking_ci).
        limite_s (float): tempo máximo em segundos permitido para a execução.

    Retorno:
        tuple: par (clique, nos_explorados), onde:
               - clique (list ou None): lista com os vértices da clique máxima
                 em ordem crescente, ou None se o tempo limite estourar;
               - nos_explorados (int): quantidade de nós explorados pelo resolvedor.
    """
    # Passo 1: transforma a entrada gerando o grafo complemento (onde arestas
    # que existiam somem e pares sem aresta passam a ter aresta)
    grafo_complemento = complemento(grafo)

    # Passo 2: chama o resolvedor de conjunto independente no grafo complemento
    clique, nos_explorados = resolvedor(grafo_complemento, limite_s=limite_s)

    # Verifica se o resolvedor estourou o tempo limite de execução
    if clique is None:
        return None, nos_explorados

    # Passo 3: não precisa transformar a saída, pois o conjunto independente
    # encontrado no complemento já é exatamente a clique máxima do grafo original
    return clique, nos_explorados
