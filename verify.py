from independente import eh_independente


def eh_clique(grafo, K):
    """Verifica se K (lista de vértices) é uma clique de grafo."""
    vertices = list(dict.fromkeys(K))
    if any(not (0 <= v < grafo.n) for v in vertices):
        return False

    for i in range(len(vertices)):
        u = vertices[i]
        for j in range(i + 1, len(vertices)):
            if not grafo.existe_aresta(u, vertices[j]):
                return False
    return True


def is_clique(G, V):
    """Alias de compatibilidade para eh_clique."""
    return eh_clique(G, V)


def eh_cobertura(grafo, C):
    """
    Verifica se C (lista de vértices) é uma cobertura de vértices de grafo.

    Um subconjunto C de V é uma cobertura de vértices se toda aresta {u, v} de E
    possui pelo menos uma extremidade em C (isto é, u em C ou v em C).

    Complexidade de tempo esperada: O(|C| + n + m).
    """
    # Converte C em conjunto (set) para eliminar duplicatas e permitir
    # consultas de pertinência (v in conjunto) em tempo O(1) esperado.
    conjunto = set(C)

    # Garante que todos os vértices informados pertencem ao grafo (0 <= v < n).
    if any(not (0 <= v < grafo.n) for v in conjunto):
        return False

    # Percorre todos os vértices do grafo para verificar se alguma aresta ficou descoberta.
    for u in grafo.vertices():
        # Se u já está em C, todas as arestas incidentes a u estão cobertas;
        # só precisamos inspecionar os vizinhos quando u NÃO está em C.
        if u not in conjunto:
            for v in grafo.vizinhos(u):
                # Se nem u nem v pertencem a C, a aresta {u, v} não está coberta.
                if v not in conjunto:
                    return False

    # Nenhuma aresta descoberta foi encontrada: C é uma cobertura de vértices válida.
    return True

