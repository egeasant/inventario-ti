import tempfile
import unittest
from pathlib import Path

from inventario_ti.db import InventarioDB
from inventario_ti.models import Ativo


class TestInventario(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = InventarioDB(Path(self.tmp.name) / "teste.db")

    def tearDown(self):
        self.db.fechar()
        self.tmp.cleanup()

    def test_crud_completo(self):
        ativo = self.db.adicionar(
            Ativo(
                nome="Notebook de teste",
                tipo="notebook",
                serial="ABC123",
                responsavel="Suporte",
                local="Sala de TI",
                status="em_uso",
            )
        )
        self.assertIsNotNone(ativo.id)
        self.assertEqual(len(self.db.listar()), 1)
        self.assertEqual(self.db.buscar(ativo.id).serial, "ABC123")

        atualizado = self.db.atualizar(ativo.id, status="manutencao")
        self.assertEqual(atualizado.status, "manutencao")
        self.assertEqual(len(self.db.listar(status="manutencao")), 1)

        self.assertTrue(self.db.remover(ativo.id))
        self.assertIsNone(self.db.buscar(ativo.id))

    def test_serial_duplicado(self):
        self.db.adicionar(Ativo(nome="Monitor", tipo="monitor", serial="MON1"))
        with self.assertRaises(ValueError):
            self.db.adicionar(Ativo(nome="Outro monitor", tipo="monitor", serial="MON1"))

    def test_status_invalido(self):
        with self.assertRaises(ValueError):
            self.db.adicionar(
                Ativo(nome="Desktop", tipo="desktop", serial="DESK1", status="quebrado")
            )


if __name__ == "__main__":
    unittest.main()
