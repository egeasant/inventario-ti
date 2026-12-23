"""Modelos e validações do inventário."""

from __future__ import annotations

from dataclasses import dataclass

STATUS_VALIDOS = {"disponivel", "em_uso", "manutencao", "baixado"}


@dataclass
class Ativo:
    nome: str
    tipo: str
    serial: str
    responsavel: str = ""
    local: str = ""
    status: str = "disponivel"
    id: int | None = None

    def validar(self) -> None:
        if not self.nome.strip():
            raise ValueError("nome é obrigatório")
        if not self.tipo.strip():
            raise ValueError("tipo é obrigatório")
        if not self.serial.strip():
            raise ValueError("serial é obrigatório")
        if self.status not in STATUS_VALIDOS:
            validos = ", ".join(sorted(STATUS_VALIDOS))
            raise ValueError(f"status inválido: {self.status}. Use: {validos}")
