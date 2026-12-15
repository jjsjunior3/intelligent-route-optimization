from collections import deque
from itertools import permutations, pairwise
from heapq import heappush, heappop
from math import dist
from statistics import mean
from pathlib import Path
import csv

def ler(nome):
    with open('data/' + nome + '.csv', encoding='utf8') as f:
        return [tuple(map(int, r)) for r in list(csv.reader(f))[1:]]
xy = {i: (x, y) for i, x, y in ler('pontos')}
grafo = {i: {} for i in xy}
for a, b, t in ler('ruas'):
    grafo[a][b] = t
pedidos = [i for i, in ler('pedidos')]
base = 12

def h(a, b):
    return sum((abs(x - y) for x, y in zip(xy[a], xy[b])))

def busca(a, b, modo):
    """Retorna minutos, caminho e total de pontos processados, incluindo o destino."""
    if modo not in ('BFS', 'DFS', 'A*'):
        raise ValueError('Modo de busca inválido')
    fila = [(0, 0, [a])]
    if modo == 'BFS':
        fila = deque(fila)
    vistos = set()
    while fila:
        if modo == 'A*':
            _, g, p = heappop(fila)
        else:
            _, g, p = fila.popleft() if modo == 'BFS' else fila.pop()
        u = p[-1]
        if u in vistos:
            continue
        vistos.add(u)
        if u == b:
            return (g, p, len(vistos))
        for v, t in grafo[u].items():
            if v not in vistos:
                item = (g + t + h(v, b), g + t, p + [v])
                if modo == 'A*':
                    heappush(fila, item)
                else:
                    fila.append(item)
    raise ValueError('Sem caminho')

def zonas():
    centros = [xy[i] for i in (0, 4, 22)]
    for _ in range(100):
        grupos = [[], [], []]
        for i in pedidos:
            j = min(range(3), key=lambda k: dist(xy[i], centros[k]))
            grupos[j].append(i)
        if not all(grupos):
            raise ValueError('Zona vazia. Revise os centros iniciais.')
        novos = [tuple((mean(c) for c in zip(*(xy[i] for i in z)))) for z in grupos]
        if novos == centros:
            return grupos
        centros = novos
    raise ValueError('Sem convergência')

def viagem(ordem, modo):
    paradas = [base, *ordem, base]
    tempo = exp = 0
    caminho = [base]
    for a, b in pairwise(paradas):
        g, p, n = busca(a, b, modo)
        tempo += g
        exp += n
        caminho.extend(p[1:])
    return (tempo, exp, paradas, caminho)

def calcular():
    """Compara a divisão por chegada, as zonas e as buscas com paradas fixas."""
    if len(pedidos) != 9 or len(set(pedidos)) != 9:
        raise ValueError('Este cenário exige nove destinos distintos')
    grupos = zonas()
    ordem = [min(permutations(z), key=lambda p: viagem(p, 'A*')[0]) for z in grupos]
    manual = [pedidos[j:j + 3] for j in range(0, 9, 3)]
    casos = [('Manual', manual, 'A*'), ('Zonas', grupos, 'A*')]
    casos += [(m, ordem, m) for m in ('BFS', 'DFS', 'A*')]
    return {k: [viagem(z, m) for z in lotes] for k, lotes, m in casos}
if __name__ == '__main__':
    import json
    dados = calcular()
    linhas = ['Plano | minutos por rota | soma | máximo | expansões']
    for k, rotas in dados.items():
        t, e = zip(*(r[:2] for r in rotas))
        linhas.append(f'{k} | {t} | {sum(t)} | {max(t)} | {sum(e)}')
    for nome, s in [('rotas.json', json.dumps(dados, indent=2)), ('resumo.txt', '\n'.join(linhas))]:
        Path('outputs/' + nome).write_bytes(s.encode())
    print(*linhas, sep='\n')
