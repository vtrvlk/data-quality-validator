from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.config import TABLES
from src.db import get_engine
from src.generate_dataset import seed
from src.report import build_markdown, save_to_db
from src.validators import run_all


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Valida a qualidade de uma tabela do PostgreSQL (ou de um CSV)."
    )
    parser.add_argument("--table", choices=list(TABLES), default="pedidos")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Recria a tabela de exemplo no PostgreSQL antes de validar.",
    )
    parser.add_argument(
        "--csv",
        help="Lê de um CSV em vez do PostgreSQL. Não grava em quality_report.",
    )
    parser.add_argument("--output", default="output")
    args = parser.parse_args()

    engine = None
    if args.csv:
        df = pd.read_csv(args.csv, dtype=str)
    else:
        engine = get_engine()
        if args.seed:
            print(f"Tabela '{args.table}' recriada com {seed(engine, args.table)} linhas.")
        df = pd.read_sql(f'SELECT * FROM "{args.table}"', engine)

    issues = run_all(df, TABLES[args.table])
    report = build_markdown(args.table, len(df), issues)

    out_dir = Path(args.output)
    out_dir.mkdir(exist_ok=True)
    (out_dir / "relatorio_tecnico.md").write_text(report, encoding="utf-8")

    if engine is not None:
        save_to_db(engine, args.table, len(df), issues)

    print(f"{len(df)} linhas analisadas, {len(issues)} tipos de problema encontrados.")
    print(f"Relatório em {out_dir / 'relatorio_tecnico.md'}")


if __name__ == "__main__":
    main()
