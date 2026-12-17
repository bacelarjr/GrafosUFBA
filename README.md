# GrafosUFBA
=======
# Trabalho da disciplina Algoritmo e Grafos: Interferência na Rede Sem Fio do Campus
# Professor: George Lima
# Alunos: Antonio Jose Bacelar Junior, Marluce Pita Carvalho Reis e Matheus Costa Pinto Marçal

Implementação desenvolvida em Python para resolver problemas de **Conjunto Independente Máximo (`ci`)**, **Cobertura de Vértices Mínima (`cv`)** e **Clique Máxima (`clique`)**, com resolvedores exatos (força bruta e backtracking com poda) para Conjunto Independente Máximo e reduções polinomiais para os demais problemas.

## Requisitos

- Python 3.9 ou superior (apenas biblioteca padrão).

## Estrutura dos Arquivos

- `grafo.py`: estrutura `Grafo` (matriz e lista de adjacência), leitura de instâncias (`ler_grafo`, `ler_grafo_texto`) e cálculo do grafo complemento (`complemento`).
- `independente.py`: verificador `eh_independente` e resolvedores exatos `forca_bruta_ci` e `backtracking_ci` (com limite de 60 segundos por execução).
- `verify.py`: verificadores polinomiais `eh_independente`, `eh_cobertura` e `eh_clique`.
- `reducoes.py`: reduções polinomiais `cobertura_minima` e `clique_maxima` utilizando exclusivamente o resolvedor de Conjunto Independente Máximo.
- `main.py`: interface de linha de comando e formatação da tabela de saída.

## Como Executar

Considerando que o computador possui o Pyhon 3.9, a partir do diretório onde está localizado o arquivo main.py, executar a seguinte instrução no terminal:
```bash
python main.py <arquivo> <problema>
```
Onde `<arquivo>` dever ser substituído pelo caminho onde encontra-se o arquivo com as instâncias:

E `<problema>` deve ser substituído por um dos seguinte problemas:
- `ci` — Conjunto Independente Máximo
- `cv` — Cobertura de Vértices Mínima
- `clique` — Clique Máxima

### Exemplo

```bash
python main.py publicas/predio_exemplo.txt cv
```

A saída exibe uma tabela com os resultados da força bruta e do backtracking (tamanho da solução, vértices em ordem crescente, validação, nós explorados e tempo em milissegundos, ou `excedido` caso ultrapasse o limite de 60 segundos).
