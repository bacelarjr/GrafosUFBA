class Grafo:
    def __init__(self, n):
        if n < 0:
            raise ValueError("O número de vértices não pode ser negativo.")
        self.n = n
        self.matriz = [[False for _ in range(n)] for _ in range(n)]
        self.lista = [[] for _ in range(n)]
        self.m = 0

    def adicionar_aresta(self, u, v):
        if not self._vertice_valido(u) or not self._vertice_valido(v):
            raise ValueError(f"Aresta inválida: ({u}, {v}).")
        if u == v:
            raise ValueError(f"Laços não são permitidos: ({u}, {v}).")
        if self.matriz[u][v]:
            raise ValueError(f"Aresta repetida: ({u}, {v}).")

        self.matriz[u][v] = True
        self.matriz[v][u] = True
        self.lista[u].append(v)
        self.lista[v].append(u)
        self.m += 1

    def existe_aresta(self, u, v):
        return self.matriz[u][v]

    def vizinhos(self, v):
        return self.lista[v]

    def grau(self, v):
        return len(self.lista[v])

    def vertices(self):
        return range(self.n)

    def _vertice_valido(self, v):
        return 0 <= v < self.n


def ler_grafo_texto(texto):
    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha == "" or linha.startswith("#"):
            continue
        linhas.append(linha)

    if len(linhas) == 0:
        raise ValueError("Entrada vazia.")

    cabecalho = linhas[0].split()
    if len(cabecalho) != 2:
        raise ValueError("A primeira linha deve conter n e m.")

    n = int(cabecalho[0])
    m = int(cabecalho[1])

    if len(linhas) - 1 < m:
        raise ValueError("O arquivo possui menos arestas do que o declarado.")

    grafo = Grafo(n)

    for linha in linhas[1:m + 1]:
        partes = linha.split()
        if len(partes) != 2:
            raise ValueError(f"Linha de aresta inválida: '{linha}'.")
        u = int(partes[0])
        v = int(partes[1])
        grafo.adicionar_aresta(u, v)

    return grafo


def ler_grafo(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return ler_grafo_texto(arquivo.read())


def complemento(grafo):
    resultado = Grafo(grafo.n)

    for u in range(grafo.n):
        for v in range(u + 1, grafo.n):
            if not grafo.matriz[u][v]:
                resultado.adicionar_aresta(u, v)

    return resultado
