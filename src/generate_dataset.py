"""Gera a tabela `pedidos` com 9 tipos de problema plantados de propósito."""
from __future__ import annotations

import argparse

import pandas as pd

COLUMNS = ["id_pedido", "cliente", "email", "data_pedido", "valor", "status"]
STATUSES = ["pago", "entregue", "pendente", "cancelado"]


def build_dataframe() -> pd.DataFrame:
    rows = []
    for i in range(1001, 1025):
        rows.append(
            {
                "id_pedido": str(i),
                "cliente": f"Cliente {i}",
                "email": f"cliente{i}@exemplo.com",
                "data_pedido": f"2025-01-{(i % 28) + 1:02d}",
                "valor": f"{50 + (i * 7) % 400:.2f}",
                "status": STATUSES[i % len(STATUSES)],
            }
        )

    def row(i, **overrides):
        base = {
            "id_pedido": str(i),
            "cliente": f"Cliente {i}",
            "email": f"cliente{i}@exemplo.com",
            "data_pedido": "2025-02-10",
            "valor": "120.00",
            "status": "pago",
        }
        base.update(overrides)
        return base

    rows += [
        row(1025, email=None),                      # nulo (e-mail)
        row(1026, email=None),                      # nulo (e-mail)
        row(1027, valor=None),                      # nulo (valor)
        dict(rows[16]),                             # duplicata completa de 1017
        row(1018, valor="999.00", status="cancelado"),  # duplicata por chave
        row(1028, valor="abc"),                     # tipo inconsistente
        row(1029, valor="-45.00"),                  # valor negativo
        row(1030, data_pedido="1900-01-01"),        # data fora do intervalo
        row(1031, email="joao.exemplo.com"),        # e-mail inválido
        row(1032, data_pedido="15/02/2025"),        # data em formato errado
    ]
    return pd.DataFrame(rows, columns=COLUMNS)


def seed(engine, table: str = "pedidos") -> int:
    df = build_dataframe()
    df.to_sql(table, engine, if_exists="replace", index=False)
    return len(df)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gera o CSV de exemplo.")
    parser.add_argument("--csv", default="data/pedidos_exemplo.csv")
    args = parser.parse_args()
    build_dataframe().to_csv(args.csv, index=False)
    print(f"CSV gerado em {args.csv}")
