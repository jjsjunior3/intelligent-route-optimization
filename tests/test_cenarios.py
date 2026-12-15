import unittest
from unittest.mock import patch

from src.rotas import busca, calcular, grafo, zonas


class Cenarios(unittest.TestCase):
    def test_sem_rota(self):
        with patch.dict(grafo, {12: {}}):
            for modo in ('BFS', 'DFS', 'A*'):
                with self.assertRaises(ValueError):
                    busca(12, 0, modo)

    def test_modo_invalido(self):
        with self.assertRaises(ValueError):
            busca(12, 0, 'XYZ')

    def test_zonas_do_cenario(self):
        self.assertEqual(zonas(), [[0, 5, 1], [4, 9, 3], [22, 21, 23]])

    def test_comparacao_controlada(self):
        planos = calcular()
        for modo in ('BFS', 'DFS'):
            for rota, referencia in zip(planos[modo], planos['A*']):
                self.assertEqual(rota[2], referencia[2])
                self.assertGreaterEqual(rota[0], referencia[0])
