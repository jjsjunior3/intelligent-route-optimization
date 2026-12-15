import unittest
from src.rotas import xy, grafo, busca, calcular, pedidos, base
from itertools import pairwise

class Teste(unittest.TestCase):

    def test_otimo(self):
        for a in xy:
            d = dict.fromkeys(xy, 9999)
            d[a] = 0
            for _ in range(len(xy) - 1):
                for u in xy:
                    for v, t in grafo[u].items():
                        d[v] = min(d[v], d[u] + t)
            for b in xy:
                self.assertEqual(busca(a, b, 'A*')[0], d[b])

    def test_cobertura(self):
        for rotas in calcular().values():
            self.assertEqual(sorted(pedidos), sorted((i for r in rotas for i in r[2][1:-1])))

    def test_ruas(self):
        for rotas in calcular().values():
            for t, _, s, p in rotas:
                self.assertEqual(p[0], base)
                self.assertEqual(p[-1], base)
                self.assertEqual(t, sum((grafo[a][b] for a, b in pairwise(p))))

    def test_restricoes(self):
        self.assertNotIn(11, grafo[12])
        self.assertNotIn(7, grafo[8])
        self.assertIn(8, grafo[7])
