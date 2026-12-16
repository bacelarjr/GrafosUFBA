import sys
import time

from grafo import Grafo


if hasattr(int, "bit_count"):
    def _bit_count(x):
        return x.bit_count()
else:
    def _bit_count(x):
        return bin(x).count("1")


def eh_independente(grafo, S):
    """Verifica se S (lista de vértices) é um conjunto independente de grafo."""
    conjunto = set(S)
    if any(not (0 <= v < grafo.n) for v in conjunto):
        return False
    for v in conjunto:
        for w in grafo.vizinhos(v):
            if w in conjunto:
                return False
    return True


def forca_bruta_ci(grafo, limite_s=60.0):
    """
    Conjunto Independente Máximo por força bruta: examina todos os 2^n
    subconjuntos de V.

    Devolve (conjunto, nos_explorados):
      - conjunto: lista de vértices em ordem crescente (maior independente),
        ou None se o tempo limite foi excedido;
      - nos_explorados: número de subconjuntos examinados.
    """
    n = grafo.n

    # adj[v] = máscara de bits com os vizinhos de v
    adj = [0] * n
    for v in grafo.vertices():
        for w in grafo.vizinhos(v):
            adj[v] |= 1 << w

    inicio = time.perf_counter()
    melhor_mask = 0
    melhor_tam = 0
    nos = 0

    for mask in range(1 << n):
        # checa o relógio de vez em quando (não a cada subconjunto)
        if (mask & 0xFFF) == 0 and time.perf_counter() - inicio > limite_s:
            return None, nos

        nos += 1

        tam = _bit_count(mask)
        if tam <= melhor_tam:
            continue  # não pode superar a melhor solução; nem precisa testar

        # mask é independente se nenhum vértice dela tem vizinho dentro dela
        independente = True
        resto = mask
        while resto:
            baixo = resto & -resto          # menor bit ligado
            v = baixo.bit_length() - 1
            if adj[v] & mask:
                independente = False
                break
            resto ^= baixo

        if independente:
            melhor_mask = mask
            melhor_tam = tam

    conjunto = [v for v in range(n) if (melhor_mask >> v) & 1]
    return conjunto, nos


class _TempoExcedido(Exception):
    pass


def backtracking_ci(grafo, limite_s=60.0):
    """
    Conjunto Independente Máximo por backtracking com poda.

    Estratégias:
      1. Redução: vértice disponível com grau 0 ou 1 (no subgrafo restante)
         entra direto na solução; existe sempre um ótimo que o contém.
      2. Ramificação no vértice de MAIOR grau do subgrafo restante:
         (a) v entra: remove v e seus vizinhos; (b) v não entra: remove v.
      3. Poda: se |solução parcial| + |vértices disponíveis| <= melhor já
         encontrada, abandona o ramo.

    Devolve (conjunto, nos_explorados), igual a forca_bruta_ci:
      - conjunto: lista crescente, ou None se o tempo limite foi excedido;
      - nos_explorados: número de chamadas recursivas.
    """
    n = grafo.n
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 2 * n + 1000))

    adj = [0] * n
    for v in grafo.vertices():
        for w in grafo.vizinhos(v):
            adj[v] |= 1 << w

    inicio = time.perf_counter()
    estado = {"melhor_mask": 0, "melhor_tam": 0, "nos": 0}

    def rec(disp, sol, tam):
        estado["nos"] += 1
        if (estado["nos"] & 0x3FF) == 0 and time.perf_counter() - inicio > limite_s:
            raise _TempoExcedido()

        # 1) reduções: grau 0 ou 1 entram direto; repete até não haver mais
        mudou = True
        while mudou:
            mudou = False
            resto = disp
            while resto:
                baixo = resto & -resto
                resto ^= baixo
                if not (disp & baixo):
                    continue  # já removido nesta passada
                v = baixo.bit_length() - 1
                viz = adj[v] & disp
                if viz & (viz - 1) == 0:  # no máximo 1 vizinho
                    sol |= baixo
                    tam += 1
                    disp &= ~baixo & ~viz
                    mudou = True

        if tam > estado["melhor_tam"]:
            estado["melhor_tam"] = tam
            estado["melhor_mask"] = sol

        if disp == 0:
            return

        # 3) poda
        if tam + _bit_count(disp) <= estado["melhor_tam"]:
            return

        # 2) escolhe o vértice de maior grau no subgrafo restante
        melhor_v = -1
        melhor_grau = -1
        resto = disp
        while resto:
            baixo = resto & -resto
            resto ^= baixo
            v = baixo.bit_length() - 1
            g = _bit_count(adj[v] & disp)
            if g > melhor_grau:
                melhor_grau = g
                melhor_v = v

        bit = 1 << melhor_v
        rec(disp & ~bit & ~adj[melhor_v], sol | bit, tam + 1)  # v entra
        rec(disp & ~bit, sol, tam)                              # v não entra

    try:
        rec((1 << n) - 1, 0, 0)
    except _TempoExcedido:
        return None, estado["nos"]

    m = estado["melhor_mask"]
    return [v for v in range(n) if (m >> v) & 1], estado["nos"]
