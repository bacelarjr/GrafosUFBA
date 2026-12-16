# ==============================================================================
# Trabalho Prático Algoritmos e Grafos - Interferência na Rede Sem Fio do Campus (UFBA)
#
# Gera um relatório comparativo em texto (.txt) executando os resolvedores
# de Força Bruta e Backtracking sobre todas as instâncias de um diretório
# para os problemas de Conjunto Independente (ci), Cobertura de Vértices (cv)
# e Clique Máxima (clique), além de permitir exportar o resumo em JSON
# no mesmo formato do gabarito público.
#
# Forma de execução pela linha de comando:
#     python relatorio.py
#     python relatorio.py --json
# ==============================================================================


import argparse
import json
import pathlib
import re
import sys
import time

from grafo import ler_grafo
from independente import backtracking_ci, forca_bruta_ci
from reducoes import clique_maxima, cobertura_minima
from verify import eh_clique, eh_cobertura, eh_independente


# Tempo limite padrão (em segundos) para cada execução de resolvedor
LIMITE_PADRAO_S = 60.0


def _executar(grafo, problema, resolvedor, verificador, limite_s):
    """
    Executa um resolvedor para o problema especificado, mede o tempo de
    execução e valida a solução retornada.

    Devolve um dicionário com as métricas formatadas como texto:
    'tamanho', 'valido', 'nos' e 'tempo_ms'.
    """
    inicio = time.perf_counter()

    # Seleciona o problema: 'ci' chama o resolvedor diretamente; 'cv' e 'clique'
    # são resolvidos por redução ao Conjunto Independente Máximo.
    if problema == "ci":
        solucao, nos = resolvedor(grafo, limite_s=limite_s)
    elif problema == "cv":
        solucao, nos = cobertura_minima(grafo, resolvedor=resolvedor, limite_s=limite_s)
    elif problema == "clique":
        solucao, nos = clique_maxima(grafo, resolvedor=resolvedor, limite_s=limite_s)
    else:
        raise ValueError(f"Problema inválido: '{problema}'.")

    tempo_ms = (time.perf_counter() - inicio) * 1000.0

    # Quando o tempo limite é atingido, o resolvedor devolve solucao=None
    if solucao is None:
        return {
            "tamanho": "-",
            "valido": "-",
            "nos": "-",
            "tempo_ms": "excedido",
        }

    sol_ord = sorted(solucao)
    valido = "sim" if verificador(grafo, sol_ord) else "nao"
    return {
        "tamanho": str(len(sol_ord)),
        "valido": valido,
        "nos": str(nos),
        "tempo_ms": f"{tempo_ms:.3f}",
    }


def _formatar_tabela(cabecalho, linhas):
    """
    Formata o cabeçalho e as linhas de resultados em uma tabela ASCII alinhada,
    ajustando automaticamente a largura de cada coluna ao seu maior conteúdo.
    """
    larguras = [len(col) for col in cabecalho]
    for linha in linhas:
        for i, celula in enumerate(linha):
            larguras[i] = max(larguras[i], len(celula))

    def formatar_linha(valores):
        partes = []
        for i, val in enumerate(valores):
            if i in (0, 1):  # instancia e problema alinhados à esquerda
                partes.append(f"{val:<{larguras[i]}}")
            else:  # colunas numéricas e métricas alinhadas à direita
                partes.append(f"{val:>{larguras[i]}}")
        return " | ".join(partes)

    separador = "-+-".join("-" * w for w in larguras)
    saida = [formatar_linha(cabecalho), separador]
    saida.extend(formatar_linha(linha) for linha in linhas)
    return "\n".join(saida) + "\n"


def gerar_relatorio_txt(diretorio_instancias, arquivo_saida, limite_s=LIMITE_PADRAO_S):
    """
    Lê todas as instâncias .txt de um diretório, executa Força Bruta e
    Backtracking para cada problema (ci, cv, clique) e grava a tabela
    comparativa no arquivo de saída.
    """
    pasta = pathlib.Path(diretorio_instancias)
    if not pasta.is_dir():
        raise FileNotFoundError(f"Diretório de instâncias não encontrado: {pasta}")

    arquivos = sorted(pasta.glob("*.txt"))
    if not arquivos:
        raise FileNotFoundError(f"Nenhum arquivo .txt encontrado em: {pasta}")

    # Carrega os grafos e ordena por (n, m, nome) para manter a tabela organizada
    instancias = []
    for arq in arquivos:
        grafo = ler_grafo(arq)
        instancias.append((grafo.n, grafo.m, arq.name, grafo))
    instancias.sort(key=lambda item: (item[0], item[1], item[2]))

    # Mapeia cada problema à sua respectiva função de verificação
    problemas = (
        ("ci", eh_independente),
        ("cv", eh_cobertura),
        ("clique", eh_clique),
    )

    # Colunas da tabela: identificação da instância + métricas de Força Bruta (fb_*) e Backtracking (bt_*)
    cabecalho = [
        "instancia",
        "problema",
        "n",
        "m",
        "fb_tam",
        "fb_valido",
        "fb_nos",
        "fb_tempo_ms",
        "bt_tam",
        "bt_valido",
        "bt_nos",
        "bt_tempo_ms",
    ]

    linhas = []
    total = len(instancias)
    for idx, (n, m, nome, grafo) in enumerate(instancias, start=1):
        print(f"[{idx}/{total}] Processando {nome} (n={n}, m={m})...", flush=True)
        for prob, verificador in problemas:
            # Executa ambos os métodos sobre a mesma instância e problema para comparação direta
            res_fb = _executar(grafo, prob, forca_bruta_ci, verificador, limite_s)
            res_bt = _executar(grafo, prob, backtracking_ci, verificador, limite_s)
            linhas.append([
                nome,
                prob,
                str(n),
                str(m),
                res_fb["tamanho"],
                res_fb["valido"],
                res_fb["nos"],
                res_fb["tempo_ms"],
                res_bt["tamanho"],
                res_bt["valido"],
                res_bt["nos"],
                res_bt["tempo_ms"],
            ])

    conteudo = _formatar_tabela(cabecalho, linhas)
    destino = pathlib.Path(arquivo_saida)
    destino.write_text(conteudo, encoding="utf-8")
    print(f"\nRelatório salvo com sucesso em: {destino}")


def _extrair_p(caminho_arquivo):
    """
    Extrai o parâmetro de densidade p da instância a partir dos comentários
    do cabeçalho (ex: '# modelo G(n,p): n=10 p=0.1') ou do nome do arquivo
    (ex: 'g_n10_p01_1.txt' -> 0.1). Devolve None se não houver densidade p.
    """
    caminho = pathlib.Path(caminho_arquivo)
    with open(caminho, "r", encoding="utf-8") as arq:
        for linha in arq:
            texto = linha.strip()
            if not texto:
                continue
            if not texto.startswith("#"):
                break
            match = re.search(r"\bp\s*=\s*([0-9]+(?:\.[0-9]+)?)", texto)
            if match:
                return float(match.group(1))

    match_nome = re.search(r"_p(\d+)_", caminho.name)
    if match_nome:
        digitos = match_nome.group(1)
        if len(digitos) >= 2:
            return float(f"{digitos[0]}.{digitos[1:]}")
        return float(digitos)

    return None


def gerar_relatorio_json(
    diretorio_instancias="instancias/publicas",
    arquivo_saida="relatorio.json",
    limite_s=LIMITE_PADRAO_S,
    resolvedor=backtracking_ci,
):
    """
    Lê todas as instâncias .txt de um diretório, resolve os problemas ci, cv
    e clique usando o resolvedor informado (padrão: backtracking_ci) e grava
    o resultado em arquivo JSON no mesmo formato de gabarito_publico.json.

    Devolve o dicionário gerado.
    """
    pasta = pathlib.Path(diretorio_instancias)
    if not pasta.is_dir():
        raise FileNotFoundError(f"Diretório de instâncias não encontrado: {pasta}")

    arquivos = sorted(pasta.glob("*.txt"))
    if not arquivos:
        raise FileNotFoundError(f"Nenhum arquivo .txt encontrado em: {pasta}")

    instancias = []
    for arq in arquivos:
        grafo = ler_grafo(arq)
        p = _extrair_p(arq)
        instancias.append((p is None, grafo.n, p if p is not None else 0.0, arq.name, p, grafo))

    # Ordena no mesmo padrão do gabarito_publico.json:
    # primeiro instâncias G(n,p) por (n, p), e depois instâncias sem p (ex: predio_exemplo.txt)
    instancias.sort(key=lambda item: (item[0], item[1], item[2], item[3]))

    problemas = (
        ("ci", eh_independente),
        ("cv", eh_cobertura),
        ("clique", eh_clique),
    )

    resultados = {}
    total = len(instancias)
    for idx, (_, n, _, nome, p, grafo) in enumerate(instancias, start=1):
        print(f"[{idx}/{total}] Gerando JSON para {nome} (n={n}, m={grafo.m})...", flush=True)
        entrada = {
            "n": n,
            "m": grafo.m,
            "p": p,
        }
        for prob, verificador in problemas:
            if prob == "ci":
                solucao, _ = resolvedor(grafo, limite_s=limite_s)
            elif prob == "cv":
                solucao, _ = cobertura_minima(grafo, resolvedor=resolvedor, limite_s=limite_s)
            elif prob == "clique":
                solucao, _ = clique_maxima(grafo, resolvedor=resolvedor, limite_s=limite_s)

            if solucao is None:
                entrada[prob] = None
            else:
                if not verificador(grafo, solucao):
                    raise ValueError(f"Solução inválida gerada para {nome} ({prob}).")
                entrada[prob] = len(solucao)

        resultados[nome] = entrada

    destino = pathlib.Path(arquivo_saida)
    destino.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nRelatório JSON salvo com sucesso em: {destino}")
    return resultados


def main(argv=None):
    """
    Ponto de entrada de linha de comando: interpreta os argumentos e dispara
    a geração do relatório (.txt e/ou .json).
    """
    parser = argparse.ArgumentParser(
        description="Executa todas as instâncias de um diretório e gera relatório em .txt e/ou .json."
    )
    parser.add_argument(
        "diretorio",
        nargs="?",
        default="instancias/publicas",
        help="Diretório contendo os arquivos .txt das instâncias (padrão: instancias/publicas).",
    )
    parser.add_argument(
        "-o",
        "--saida",
        default="relatorio_resultados.txt",
        help="Caminho do arquivo .txt de saída (padrão: relatorio_resultados.txt).",
    )
    parser.add_argument(
        "-j",
        "--json",
        nargs="?",
        const="relatorio.json",
        default=None,
        help="Gera relatório em JSON no formato do gabarito (padrão quando ativado: relatorio.json).",
    )
    parser.add_argument(
        "-l",
        "--limite",
        type=float,
        default=LIMITE_PADRAO_S,
        help="Tempo limite em segundos por método (padrão: 60.0).",
    )

    args = parser.parse_args(argv)
    if args.json is not None:
        gerar_relatorio_json(args.diretorio, args.json, limite_s=args.limite)
    else:
        gerar_relatorio_txt(args.diretorio, args.saida, limite_s=args.limite)
    return 0


if __name__ == "__main__":
    sys.exit(main())
