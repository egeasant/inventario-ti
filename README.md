# Inventário de Ativos de TI

CRUD simples em Python com SQLite e interface de linha de comando para controlar ativos de TI, como notebooks, desktops, monitores e periféricos.

> Projeto de estudo e portfólio, criado para praticar Python, SQLite, organização de código e testes automatizados.

## Funcionalidades

- Cadastrar ativo com nome, tipo, número de série, responsável, local e status.
- Listar ativos, com filtro opcional por status.
- Buscar ativo por ID.
- Atualizar campos de um ativo existente.
- Remover ativo.
- Banco SQLite local, sem dependências externas.

## Requisitos

- Python 3.10 ou superior.

## Uso

```bash
cd inventario-ti

# Criar/adicionar ativo
PYTHONPATH=src python3 -m inventario_ti --db inventario.db add \
  --nome "Notebook Dell Latitude" \
  --tipo notebook \
  --serial "ABC123" \
  --responsavel "Equipe de Suporte" \
  --local "Sala de TI" \
  --status em_uso

# Listar todos
PYTHONPATH=src python3 -m inventario_ti --db inventario.db list

# Listar somente disponíveis
PYTHONPATH=src python3 -m inventario_ti --db inventario.db list --status disponivel

# Mostrar um ativo
PYTHONPATH=src python3 -m inventario_ti --db inventario.db show 1

# Atualizar status e responsável
PYTHONPATH=src python3 -m inventario_ti --db inventario.db update 1 \
  --status manutencao \
  --responsavel "Laboratório"

# Remover
PYTHONPATH=src python3 -m inventario_ti --db inventario.db delete 1
```

Status aceitos: `disponivel`, `em_uso`, `manutencao`, `baixado`.

## Testes

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Estrutura

```text
src/inventario_ti/
  __init__.py
  __main__.py
  cli.py
  db.py
  models.py
tests/
  test_inventario.py
```

## Licença

MIT. Veja `LICENSE`.
