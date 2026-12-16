# ==============================================================================
# Trabalho Prático Algoritmos e Grafos - Interferência na Rede Sem Fio do Campus (UFBA)
#
# Este arquivo é o ponto de entrada principal do programa.
# Ele lê um grafo a partir de um arquivo texto, executa o problema escolhido
# (ci, cv ou clique) usando primeiro a força bruta e depois o backtracking,
# valida as respostas e imprime a tabela final conforme o formato do PDF.
#
# Forma de execução pela linha de comando:
#     python main_novo.py <arquivo> <problema>
# ==============================================================================

import sys
import time

# Importação das funções dos outros módulos
from grafo import ler_grafo
from independente import forca_bruta_ci, backtracking_ci
from reducoes import cobertura_minima, clique_maxima
from verify import eh_independente, eh_cobertura, eh_clique


# Definição da constante que determina o tempo máximo permitido para cada método (60 segundos),
# conforme seção 4.4 do trabalho.
TEMPO_LIMITE_SEGUNDOS = 60.0


def validar_argumentos(argumentos):
    """
    Função para validar os argumentos de entradas passados pela linha de comando.

    O programa aguarda a entrada de 2:
      1) O caminho do arquivo que contem os dados do grafo
      2) O tipo de problema: 'ci', 'cv' ou 'clique'

    Parâmetros:
        argumentos (list): lista recebida de sys.argv.

    Retorno:
        bool: True se os argumentos forem válidos, ou False caso contrário.
    """
    # sys.argv tem o nome do script na posição 0, o arquivo na posição 1
    # e o problema na posição 2. Por isso o tamanho precisa ser 3.
    if len(argumentos) != 3:
        print("Erro: quantidade incorreta de argumentos.", file=sys.stderr)
        print("Uso correto: python main_novo.py <arquivo> <problema>", file=sys.stderr)
        print("Problemas aceitos: ci, cv ou clique", file=sys.stderr)
        return False

    problema = argumentos[2]

    # Verifica se o problema informado é um dos três permitidos pelas especificações do projeto
    if problema != "ci" and problema != "cv" and problema != "clique":
        print("Erro: problema inválido -> " + problema, file=sys.stderr)
        print("Use apenas: ci (conjunto independente), cv (cobertura de vértices) ou clique.", file=sys.stderr)
        return False

    return True


def formatar_vertices(lista_vertices):
    """
    Função responsável por ordenar a lista de vértices em ordem crescente e transformar em texto
    separado por vírgulas e sem espaços, conforme seção 4.4 das especificações.

    Se a lista estiver vazia o enunciado exige que seja retornado o caractere '-'.

    Parâmetros:
        lista_vertices (list): lista com os números inteiros dos vértices.

    Retorno:
        str: vértices formatados (ex: '1,2,5,6') ou '-' se o conjunto for vazio.
    """
    # Caso não tenha nenhum vértice na solução, retorna '-'
    if len(lista_vertices) == 0:
        return "-"

    # Faz uma cópia ordenada em ordem crescente para não alterar a lista original
    vertices_ordenados = sorted(lista_vertices)

    # Converte cada um dos números do vértice para texto e vai montando a string final
    texto_vertices = ""
    for i in range(len(vertices_ordenados)):
        vertice = vertices_ordenados[i]
        if i == 0:
            texto_vertices = str(vertice)
        else:
            # Adiciona vírgula sem espaço antes dos próximos vértices
            texto_vertices = texto_vertices + "," + str(vertice)

    return texto_vertices


def verificar_solucao(grafo, problema, solucao):
    """
    Função para chamar a função verificadora correta, especificação definida na seção 5.2.
     Destinada a confirmar se a solução encontrada é válida para o problema escolhido.

    Parâmetros:
        grafo (Grafo): objeto grafo carregado do arquivo.
        problema (str): nome do problema ('ci', 'cv' ou 'clique').
        solucao (list): lista de vértices retornada pelo algoritmo.

    Retorno:
        str: 'sim' se a solução for válida, ou 'nao' caso contrário.
    """
    eh_valido = False

    # Escolher qual o verificador deve ser executado conforme problema
    if problema == "ci":
        eh_valido = eh_independente(grafo, solucao)
    elif problema == "cv":
        eh_valido = eh_cobertura(grafo, solucao)
    elif problema == "clique":
        eh_valido = eh_clique(grafo, solucao)

    # Converter o resultado booleano (True/False) para o texto exigido na tabela
    if eh_valido:
        return "sim"
    else:
        return "nao"


def executar_metodo(grafo, problema, metodo):
    """
    Função responsável de executar um dos métodos, 'forca-bruta' ou 'backtracking', que será aplicado
    ao problema escolhido. Será medido o tempo gasto em milissegundos, validando o resultado
    e devolvendo um dicionário com todos os campos prontos para exibir na tabela.

    Para 'ci', o resolvedor é chamado diretamente.
    Para 'cv' e 'clique', são chamadas as funções de redução (cobertura_minima
    e clique_maxima), respeitando a regra fundamental da seção 5.4 do PDF.

    Parâmetros:
        grafo (Grafo): grafo de entrada.
        problema (str): 'ci', 'cv' ou 'clique'.
        metodo (str): 'forca-bruta' ou 'backtracking'.

    Retorno:
        dict: dicionário com as chaves 'tamanho', 'vertices', 'valido',
              'nos_explorados' e 'tempo_ms', todas já convertidas para texto.
    """
    solucao = None
    nos_explorados = 0

    # Registra o marco temporal inicial para medir o tempo de execução
    tempo_inicio = time.perf_counter()

    # Executa o método de força bruta de acordo com o problema
    if metodo == "forca-bruta":
        if problema == "ci":
            solucao, nos_explorados = forca_bruta_ci(grafo, TEMPO_LIMITE_SEGUNDOS)
        elif problema == "cv":
            solucao, nos_explorados = cobertura_minima(grafo, forca_bruta_ci, TEMPO_LIMITE_SEGUNDOS)
        elif problema == "clique":
            solucao, nos_explorados = clique_maxima(grafo, forca_bruta_ci, TEMPO_LIMITE_SEGUNDOS)

    # Executa o método de backtracking com poda de acordo com o problema
    elif metodo == "backtracking":
        if problema == "ci":
            solucao, nos_explorados = backtracking_ci(grafo, TEMPO_LIMITE_SEGUNDOS)
        elif problema == "cv":
            solucao, nos_explorados = cobertura_minima(grafo, backtracking_ci, TEMPO_LIMITE_SEGUNDOS)
        elif problema == "clique":
            solucao, nos_explorados = clique_maxima(grafo, backtracking_ci, TEMPO_LIMITE_SEGUNDOS)

    # Registra o marco final e calculando o tempo total em milissegundos
    tempo_fim = time.perf_counter()
    tempo_ms = (tempo_fim - tempo_inicio) * 1000.0

    # No caso em que o algoritmo ultrapassa 60 segundos retorna solucao = None.
    # Segue o que foi definido nas especificações, os campos devem ficar com '-' e tempo_ms com 'excedido'.
    if solucao is None:
        resultado = {}
        resultado["tamanho"] = "-"
        resultado["vertices"] = "-"
        resultado["valido"] = "-"
        resultado["nos_explorados"] = "-"
        resultado["tempo_ms"] = "excedido"
        return resultado

    # Ordena os vértices da solução encontrada
    solucao_ordenada = sorted(solucao)

    # Valida a solução usando o verificador correspondente
    texto_valido = verificar_solucao(grafo, problema, solucao_ordenada)

    # Formata a lista de vértices separados por vírgula (ou '-' se vazia)
    texto_vertices = formatar_vertices(solucao_ordenada)

    # Orgniza a montagem do dicionário com todos os campos convertidos para texto
    resultado = {}
    resultado["tamanho"] = str(len(solucao_ordenada))
    resultado["vertices"] = texto_vertices
    resultado["valido"] = texto_valido
    resultado["nos_explorados"] = str(nos_explorados)
    resultado["tempo_ms"] = "{:.3f}".format(tempo_ms)

    return resultado


def calcular_largura_coluna(linhas, indice_coluna):
    """
    Função responsável por percorrer todas as linhas da tabela para encontrar o tamanho do maior texto
    em uma determinada coluna, para conseguir alinhar a impressão com espaços.

    Parâmetros:
        linhas (list): lista de linhas, onde cada linha é uma lista com 3 textos.
        indice_coluna (int): índice da coluna (0, 1 ou 2).

    Retorno:
        int: maior quantidade de caracteres encontrada na coluna mais 2 espaços
             extras de folga entre colunas.
    """
    maior_tamanho = 0

    # Valida o comprimento do texto de cada linha na coluna escolhida
    for linha in linhas:
        texto = linha[indice_coluna]
        if len(texto) > maior_tamanho:
            maior_tamanho = len(texto)

    # Soma 2 para garantir separação visual limpa entre uma coluna e a outra
    return maior_tamanho + 2


def imprimir_tabela(resultado_fb, resultado_bt):
    """
    Monta e imprime na saída padrão a tabela de três colunas exatamente como
    especificado na seção 4.4 do PDF:
        Coluna 1: campo
        Coluna 2: forca-bruta
        Coluna 3: backtracking

    Parâmetros:
        resultado_fb (dict): dicionário de resultados da força bruta.
        resultado_bt (dict): dicionário de resultados do backtracking.

    Retorno:
        None (apenas imprime a tabela no terminal).
    """
    # Monta a lista com todas as linhas da tabela na ordem obrigatória do PDF
    linhas = [
        ["campo", "forca-bruta", "backtracking"],
        ["tamanho", resultado_fb["tamanho"], resultado_bt["tamanho"]],
        ["vertices", resultado_fb["vertices"], resultado_bt["vertices"]],
        ["valido", resultado_fb["valido"], resultado_bt["valido"]],
        ["nos_explorados", resultado_fb["nos_explorados"], resultado_bt["nos_explorados"]],
        ["tempo_ms", resultado_fb["tempo_ms"], resultado_bt["tempo_ms"]],
    ]

    # Calcula a largura necessária para alinhar a primeira e a segunda coluna
    largura_col0 = calcular_largura_coluna(linhas, 0)
    largura_col1 = calcular_largura_coluna(linhas, 1)

    # Imprime cada linha alinhando as duas primeiras colunas à esquerda com espaços
    for linha in linhas:
        col0 = linha[0].ljust(largura_col0)
        col1 = linha[1].ljust(largura_col1)
        col2 = linha[2]
        print(col0 + col1 + col2)


def main():
    """
    Função principal que coordena todo o fluxo do programa:
      1) Validar os argumentos da linha de comando.
      2) Ler o arquivo do grafo usando ler_grafo().
      3) Executar a resolução por força bruta.
      4) Executar a resolução por backtracking com poda.
      5) Imprimir a tabela comparativa na saída padrão.

    Parâmetros:
        Nenhum (usa sys.argv diretamente).

    Retorno:
        None (encerra com código 1 via sys.exit em caso de erro).
    """
    # Passo 1: valida os argumentos recebidos pelo terminal
    argumentos_validos = validar_argumentos(sys.argv)
    if not argumentos_validos:
        sys.exit(1)

    caminho_arquivo = sys.argv[1]
    problema = sys.argv[2]

    # Passo 2: tenta abrir e ler o grafo a partir do arquivo informado
    try:
        grafo = ler_grafo(caminho_arquivo)
    except FileNotFoundError:
        print("Erro: arquivo não encontrado -> " + caminho_arquivo, file=sys.stderr)
        sys.exit(1)
    except ValueError as erro:
        print("Erro ao ler o arquivo do grafo: " + str(erro), file=sys.stderr)
        sys.exit(1)

    # Passo 3: executa o problema usando força bruta
    resultado_fb = executar_metodo(grafo, problema, "forca-bruta")

    # Passo 4: executa o mesmo problema usando backtracking com poda
    resultado_bt = executar_metodo(grafo, problema, "backtracking")

    # Passo 5: mostra a tabela final formatada no terminal
    imprimir_tabela(resultado_fb, resultado_bt)


# Garante que a função main() só seja executada quando este arquivo
# for chamado diretamente pelo Python (e não quando for importado).
if __name__ == "__main__":
    main()
