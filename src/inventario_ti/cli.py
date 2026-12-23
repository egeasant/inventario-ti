"""Interface de linha de comando do inventário."""

from __future__ import annotations

import argparse
import sys

from .db import InventarioDB
from .models import STATUS_VALIDOS, Ativo


def formatar(ativo: Ativo) -> str:
    return (
        f"#{ativo.id} | {ativo.nome} | tipo={ativo.tipo} | serial={ativo.serial} | "
        f"status={ativo.status} | responsavel={ativo.responsavel or '-'} | "
        f"local={ativo.local or '-'}"
    )


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="inventario-ti", description=__doc__)
    parser.add_argument("--db", default="inventario.db", help="Arquivo SQLite")
    sub = parser.add_subparsers(dest="comando", required=True)

    add = sub.add_parser("add", help="Adicionar ativo")
    add.add_argument("--nome", required=True)
    add.add_argument("--tipo", required=True)
    add.add_argument("--serial", required=True)
    add.add_argument("--responsavel", default="")
    add.add_argument("--local", default="")
    add.add_argument("--status", default="disponivel", choices=sorted(STATUS_VALIDOS))

    listar = sub.add_parser("list", help="Listar ativos")
    listar.add_argument("--status", choices=sorted(STATUS_VALIDOS))

    show = sub.add_parser("show", help="Mostrar ativo por ID")
    show.add_argument("id", type=int)

    update = sub.add_parser("update", help="Atualizar ativo")
    update.add_argument("id", type=int)
    update.add_argument("--nome")
    update.add_argument("--tipo")
    update.add_argument("--serial")
    update.add_argument("--responsavel")
    update.add_argument("--local")
    update.add_argument("--status", choices=sorted(STATUS_VALIDOS))

    delete = sub.add_parser("delete", help="Remover ativo")
    delete.add_argument("id", type=int)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = criar_parser().parse_args(argv)

    try:
        with InventarioDB(args.db) as db:
            if args.comando == "add":
                ativo = db.adicionar(
                    Ativo(
                        nome=args.nome,
                        tipo=args.tipo,
                        serial=args.serial,
                        responsavel=args.responsavel,
                        local=args.local,
                        status=args.status,
                    )
                )
                print(f"Ativo criado: {formatar(ativo)}")
            elif args.comando == "list":
                ativos = db.listar(status=args.status)
                if not ativos:
                    print("Nenhum ativo encontrado.")
                for ativo in ativos:
                    print(formatar(ativo))
            elif args.comando == "show":
                ativo = db.buscar(args.id)
                if ativo is None:
                    print(f"Ativo não encontrado: {args.id}", file=sys.stderr)
                    return 1
                print(formatar(ativo))
            elif args.comando == "update":
                campos = {
                    campo: getattr(args, campo)
                    for campo in ("nome", "tipo", "serial", "responsavel", "local", "status")
                    if getattr(args, campo) is not None
                }
                ativo = db.atualizar(args.id, **campos)
                print(f"Ativo atualizado: {formatar(ativo)}")
            elif args.comando == "delete":
                if not db.remover(args.id):
                    print(f"Ativo não encontrado: {args.id}", file=sys.stderr)
                    return 1
                print(f"Ativo removido: #{args.id}")
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
