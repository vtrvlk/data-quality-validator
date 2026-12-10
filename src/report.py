from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from src.validators import Issue


def build_markdown(table: str, total_rows: int, issues: list[Issue]) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Relatório Técnico de Qualidade de Dados",
        "",
        f"- **Tabela analisada:** `{table}`",
        f"- **Total de linhas:** {total_rows}",
        f"- **Tipos de problema encontrados:** {len(issues)}",
        f"- **Gerado em:** {now}",
    ]
    if not issues:
        lines += ["", "Nenhum problema encontrado."]
    for issue in issues:
        pct = issue.count / total_rows if total_rows else 0
        lines += [
            "",
            f"### {issue.rule} (coluna `{issue.column}`)",
            f"- **Ocorrências:** {issue.count} ({pct:.1%})",
            "- **Exemplos:**",
            *[f"  - `{example}`" for example in issue.examples],
        ]
    return "\n".join(lines) + "\n"


def save_to_db(engine, table: str, total_rows: int, issues: list[Issue]) -> None:
    """Grava uma linha por problema em `quality_report` (fonte do Power BI)."""
    run_at = datetime.now(timezone.utc)
    records = [
        {
            "run_at": run_at,
            "table_name": table,
            "rule": issue.rule,
            "column_name": issue.column,
            "occurrences": issue.count,
            "total_rows": total_rows,
            "pct": round(100 * issue.count / total_rows, 2) if total_rows else 0.0,
        }
        for issue in issues
    ]
    if records:
        pd.DataFrame(records).to_sql(
            "quality_report", engine, if_exists="append", index=False
        )
