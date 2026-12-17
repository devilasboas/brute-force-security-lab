import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from analisar import DADOS, detectar, ler


def evento(segundo, resultado="FALHA", conta="a", ip="192.0.2.1"):
    return datetime(2026, 1, 1) + timedelta(seconds=segundo), ip, conta, resultado


class TesteAuditoria(unittest.TestCase):
    def test_amostra(self):
        dados = ler(DADOS)
        self.assertEqual(len(dados), 14)
        self.assertEqual([a[2:] for a in detectar(dados)], [
            ("conta_c", "MÉDIA", 3), ("conta_c", "ALTA", 3),
            ("conta_e", "MÉDIA", 3)])

    def test_contas_distintas(self):
        self.assertFalse(detectar([evento(0), evento(1), evento(2, conta="b")]))

    def test_ips_distintos(self):
        self.assertFalse(detectar([evento(0), evento(1), evento(2, ip="192.0.2.2")]))

    def test_limite_inclusivo(self):
        self.assertEqual(len(detectar([evento(0), evento(30), evento(60)])), 1)

    def test_fora_da_janela(self):
        self.assertFalse(detectar([evento(0), evento(30), evento(61)]))

    def test_sucesso_reinicia(self):
        self.assertFalse(detectar([evento(0), evento(1), evento(2, "SUCESSO"), evento(3)]))

    def test_sucesso_tardio(self):
        self.assertEqual(len(detectar([evento(0), evento(1), evento(2), evento(61, "SUCESSO")])), 1)

    def test_sem_repetir_alerta(self):
        self.assertEqual(len(detectar([evento(i) for i in range(6)])), 1)

    def test_nova_janela(self):
        self.assertEqual(len(detectar([evento(i) for i in (0, 5, 10, 61)])), 2)

    def test_csv_invalido(self):
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "teste.csv"
            arquivo.write_text("utc,ip,conta,resultado\n2026-01-01T00:00:00Z,192.0.2.1,a,ERRO\n")
            with self.assertRaisesRegex(ValueError, "Linha 2"):
                ler(arquivo)


if __name__ == "__main__":
    unittest.main()
