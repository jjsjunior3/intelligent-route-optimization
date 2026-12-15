# Rota Inteligente: Otimização de Entregas com Algoritmos de IA

![Python](https://img.shields.io/badge/Python-3.10%2B-225785) [![CI](https://github.com/jjsjunior3/intelligent-route-optimization/actions/workflows/ci.yml/badge.svg)](https://github.com/jjsjunior3/intelligent-route-optimization/actions/workflows/ci.yml) [![MIT](https://img.shields.io/badge/license-MIT-006F72)](LICENSE)

**De 94 para 55 minutos de deslocamento da frota.** Neste cenário simulado, agrupar os pedidos economizou 32 minutos. Ajustar a ordem das visitas economizou mais 7. Os três entregadores juntos atenderam os nove pedidos.

> **English summary** — This reproducible Python experiment combines K-Means, exhaustive stop ordering and A* on a directed street network. Compared with a simulated dispatch rule, aggregate travel time fell by 41.5% and the longest round trip dropped from 36 to 20 minutes. These are synthetic results from one scenario.

[Problema](#problema) · [Grafo](#grafo) · [Método](#método) · [Execução](#execução) · [Resultados](#resultados) · [Auditoria](#auditoria)

## Problema

A Sabor Express precisa distribuir pedidos no horário de pico. O objetivo é reduzir os minutos de deslocamento da frota sem deixar entregas de fora. O maior tempo individual também importa, pois indica quando o último entregador volta à base se todos saírem juntos.

## Grafo

~~~mermaid
flowchart TD
    A[Pedidos em CSV] --> B[K-Means com três zonas]
    B --> C[Permutações por zona]
    D[Grafo de ruas e tempos] --> E[A* entre paradas]
    C --> E
    E --> F[Melhor ordem de cada zona]
    F --> G[Comparação com BFS e DFS]
    G --> H[Rotas, métricas e testes]
~~~

O mapa sintético contém 25 pontos em uma grade. A base é o ponto 12. Cada arco representa uma rua com custo positivo em minutos. O trecho 11–12 está fechado e a rua 7 → 8 tem sentido único. O custo de quatro minutos nos acessos à base representa congestionamento fixo.

![Ruas e minutos](outputs/mapa.png)

Cinza indica cruzamentos, azul escuro indica a base e as outras cores identificam zonas. Sem seta, a rua é bidirecional.

## Método

Três entregadores partem do ponto 12 e retornam após as entregas. A referência manual simulada divide a fila de nove pedidos em três lotes consecutivos. Usa A* entre paradas para que a comparação isole o efeito da distribuição e da ordem de visita.

K-Means começa nos pontos 0, 4 e 22. Cada pedido entra no grupo do centro mais próximo por distância euclidiana. As médias das coordenadas substituem os centros até estabilizarem. A escolha de três zonas acompanha a frota. O equilíbrio observado não é uma garantia do algoritmo.

Em cada zona, o programa testa as seis permutações dos três pedidos. Soma os custos de A* em todos os trechos, inclusive o retorno, e escolhe a ordem de menor custo. Passar por um ponto sem parada programada não conta como entrega.

A* prioriza o custo acumulado mais a distância Manhattan em minutos. Cada rua avança uma unidade e custa ao menos um minuto. Assim, a estimativa é consistente mesmo com bloqueios. A primeira retirada válida do destino fornece o menor custo do trecho.

Para comparar buscas, BFS e DFS recebem a mesma ordem de paradas escolhida com A*. BFS usa fila e minimiza o número de ruas. DFS usa pilha e segue um ramo até retroceder. Os pesos variam, portanto nenhuma delas garante o menor tempo.

### Custo computacional

Para V pontos e E arcos, BFS e DFS visitam o grafo em O(V + E). A* usa uma fila de prioridade com custo de até O(E log E) para as operações de fila neste grafo conectado. Esta implementação copia caminhos para tornar os trajetos auditáveis, o que acrescenta até O(EV) de trabalho por busca. A heurística é h = |Δx| + |Δy| e a prioridade é f = g + h.

K-Means minimiza localmente a soma das distâncias quadráticas aos centroides. Com coordenadas bidimensionais, cada iteração custa O(nk) para n pedidos e k zonas. Com m pedidos em uma zona, o planejamento testa m! ordens com m + 1 trechos cada. Esse é o principal limite de escala.

## Execução

Use Python 3.10 ou superior. Pillow gera as imagens. As buscas, o agrupamento e os testes usam a biblioteca padrão.

~~~bash
git clone https://github.com/jjsjunior3/intelligent-route-optimization.git
cd intelligent-route-optimization
python -m venv .venv
~~~

Ative o ambiente com `.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux e macOS. Execute na raiz do projeto.

~~~bash
python -m pip install -r requirements.txt
python executar.py
~~~

Para rodar separadamente o cálculo e os testes, execute os comandos abaixo.

~~~bash
python src/rotas.py
python -m unittest discover -s tests -v
~~~

| Arquivos | Função |
|---|---|
| [data](data) | Coordenadas, arcos dirigidos em minutos e fila de pedidos |
| [src/rotas.py](src/rotas.py) | K-Means, buscas e avaliação das ordens de visita |
| [executar.py](executar.py) | Execução, testes, figuras e hashes |
| [tests](tests) | Testes de referência e cenários de falha |
| [outputs](outputs) | Mapas, gráfico, percursos completos e registros |
| [docs](docs) | Manifestos SHA-256 |

Use os CSVs fornecidos em data. O caso é fixo e pressupõe três zonas não vazias. As figuras usam Arial no Windows ou DejaVu Sans nos demais sistemas.

## Resultados

| Plano | Rota 1 | Rota 2 | Rota 3 | Total (min) | Maior (min) | Expansões |
|---|---:|---:|---:|---:|---:|---:|
| Manual simulado + A* | 33 | 36 | 25 | 94 | 36 | 124 |
| Zonas + A* sem reordenar | 22 | 24 | 16 | 62 | 24 | 72 |
| BFS | 20 | 20 | 19 | 59 | 20 | 93 |
| DFS | 178 | 124 | 55 | 357 | 178 | 178 |
| **A* com ordem otimizada** | **19** | **20** | **16** | **55** | **20** | **68** |

![Comparação dos minutos acumulados pelos três entregadores](outputs/tempos.png)

As expansões incluem apenas os trechos das viagens finais. O esforço para testar as permutações fica fora dessa contagem. [Saída original](outputs/resumo.txt) · [Caminhos completos](outputs/rotas.json)

| Zona | Paradas programadas | Minutos |
|---|---|---:|
| Verde | 12 → 5 → 0 → 1 → 12 | 19 |
| Laranja | 12 → 9 → 4 → 3 → 12 | 20 |
| Roxa | 12 → 22 → 21 → 23 → 12 | 16 |

![Rotas](outputs/plano.png)

A divisão por zonas, ainda na ordem de chegada dentro de cada grupo, reduziu o total de 94 para 62 minutos. Reordenar as visitas economizou mais 7 minutos. A redução conjunta foi de 39 minutos, ou 41,5% sobre a referência. A rota mais demorada caiu de 36 para 20 minutos.

Com paradas idênticas, BFS somou 59 minutos e A* somou 55. DFS chegou a 357 minutos porque a ordem de exploração levou a desvios longos. Esse resultado depende da ordem dos vizinhos. Uma expansão conta a primeira retirada de cada ponto por trecho, incluindo o destino. A contagem mede trabalho de busca, não tempo de CPU.

### Limitações e próximos passos

A solução minimiza o custo dentro das zonas fixadas. Outra divisão da frota pode ser melhor. A distância em linha reta usada no agrupamento ignora restrições viárias. A enumeração cresce de forma fatorial. Para lotes maiores, propõe-se testar inserção de menor custo e trocas 2-opt.

Os tempos são simulados. O estudo não mede consumo, satisfação, espera no restaurante nem duração da entrega ao cliente. Antes de uso real, recomenda-se comparar turnos equivalentes com tempos observados, capacidade de carga e janelas de atendimento.

## Auditoria

O teste de menor caminho compara A* com Bellman-Ford nos 625 pares ordenados de pontos. A suíte também verifica cobertura, retorno, custos, bloqueios, zonas, paradas idênticas, entradas inválidas e destinos inacessíveis.

Antes de executar novamente, confira a integridade com `sha256sum -c docs/data.sha256` e `sha256sum -c docs/outputs.sha256` no Linux ou Git Bash. A integração contínua repete a verificação, gera os resultados e compara o JSON e o resumo com os arquivos versionados.

`outputs/rotas.json` registra, por rota, minutos, expansões, paradas e caminho completo. Os manifestos em docs são regenerados a cada execução. Guarde os originais para comparar. A duração dos testes e a renderização das fontes podem mudar os hashes dos logs e imagens.

~~~text
test_comparacao_controlada (test_cenarios.Cenarios.test_comparacao_controlada) ... ok
test_modo_invalido (test_cenarios.Cenarios.test_modo_invalido) ... ok
test_sem_rota (test_cenarios.Cenarios.test_sem_rota) ... ok
test_zonas_do_cenario (test_cenarios.Cenarios.test_zonas_do_cenario) ... ok
test_cobertura (test_rotas.Teste.test_cobertura) ... ok
test_otimo (test_rotas.Teste.test_otimo) ... ok
test_restricoes (test_rotas.Teste.test_restricoes) ... ok
test_ruas (test_rotas.Teste.test_ruas) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.019s

OK
~~~

## Referências

- UniFECAF. *Artificial Intelligence Fundamentals*. Unidades 2, 3 e 4. Material didático.
- Hart, Nilsson e Raphael (1968). [A Formal Basis for the Heuristic Determination of Minimum Cost Paths](https://doi.org/10.1109/TSSC.1968.300136).
- Lloyd (1982). [Least Squares Quantization in PCM](https://doi.org/10.1109/TIT.1982.1056489).

## Autor

[José João Santos Júnior](https://github.com/jjsjunior3) · Engenharia da Computação, UniFECAF · [Licença MIT](LICENSE)
