"""Persistência SQLite do inventário de ativos."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .models import Ativo

CAMPOS_ATUALIZAVEIS = {"nome", "tipo", "serial", "responsavel", "local", "status"}


class InventarioDB:
    def __init__(self, caminho: str | Path = "inventario.db") -> None:
        self.caminho = str(caminho)
        self.conn = sqlite3.connect(self.caminho)
        self.conn.row_factory = sqlite3.Row
        self._criar_tabela()

    def _criar_tabela(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ativos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                serial TEXT NOT NULL UNIQUE,
                responsavel TEXT NOT NULL DEFAULT '',
                local TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'disponivel'
            )
            """
        )
        self.conn.commit()

    def fechar(self) -> None:
        self.conn.close()

    def __enter__(self) -> "InventarioDB":
        return self

    def __exit__(self, *exc: object) -> None:
        self.fechar()

    @staticmethod
    def _para_ativo(row: sqlite3.Row) -> Ativo:
        return Ativo(
            id=row["id"],
            nome=row["nome"],
            tipo=row["tipo"],
            serial=row["serial"],
            responsavel=row["responsavel"],
            local=row["local"],
            status=row["status"],
        )

    def adicionar(self, ativo: Ativo) -> Ativo:
        ativo.validar()
        try:
            cursor = self.conn.execute(
                """
                INSERT INTO ativos (nome, tipo, serial, responsavel, local, status)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    ativo.nome.strip(),
                    ativo.tipo.strip(),
                    ativo.serial.strip(),
                    ativo.responsavel.strip(),
                    ativo.local.strip(),
                    ativo.status,
                ),
            )
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"serial já cadastrado: {ativo.serial}") from exc
        self.conn.commit()
        ativo.id = cursor.lastrowid
        return ativo

    def listar(self, status: str | None = None) -> list[Ativo]:
        if status:
            rows = self.conn.execute(
                "SELECT * FROM ativos WHERE status = ? ORDER BY id", (status,)
            ).fetchall()
        else:
            rows = self.conn.execute("SELECT * FROM ativos ORDER BY id").fetchall()
        return [self._para_ativo(row) for row in rows]

    def buscar(self, ativo_id: int) -> Ativo | None:
        row = self.conn.execute(
            "SELECT * FROM ativos WHERE id = ?", (ativo_id,)
        ).fetchone()
        return self._para_ativo(row) if row else None

    def atualizar(self, ativo_id: int, **campos: str) -> Ativo:
        atual = self.buscar(ativo_id)
        if atual is None:
            raise ValueError(f"ativo não encontrado: {ativo_id}")

        campos = {k: v for k, v in campos.items() if v is not None}
        invalidos = set(campos) - CAMPOS_ATUALIZAVEIS
        if invalidos:
            raise ValueError(f"campos inválidos: {', '.join(sorted(invalidos))}")
        if not campos:
            return atual

        for campo, valor in campos.items():
            setattr(atual, campo, valor)
        atual.validar()

        atribuicoes = ", ".join(f"{campo} = ?" for campo in campos)
        valores = [campos[campo].strip() if isinstance(campos[campo], str) else campos[campo] for campo in campos]
        try:
            self.conn.execute(
                f"UPDATE ativos SET {atribuicoes} WHERE id = ?",
                (*valores, ativo_id),
            )
        except sqlite3.IntegrityError as exc:
            raise ValueError("serial já cadastrado em outro ativo") from exc
        self.conn.commit()
        atualizado = self.buscar(ativo_id)
        assert atualizado is not None
        return atualizado

    def remover(self, ativo_id: int) -> bool:
        cursor = self.conn.execute("DELETE FROM ativos WHERE id = ?", (ativo_id,))
        self.conn.commit()
        return cursor.rowcount > 0
