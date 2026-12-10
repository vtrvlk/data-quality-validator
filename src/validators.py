from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

import pandas as pd

MAX_EXAMPLES = 3
EMAIL_RE = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
DATE_RE = r"^\d{4}-\d{2}-\d{2}$"
DATE_FORMAT = "%Y-%m-%d"


@dataclass(frozen=True)
class TableConfig:
    key: str | None = None
    numeric: tuple[str, ...] = ()
    dates: tuple[str, ...] = ()
    emails: tuple[str, ...] = ()
    min_value: float = 0.0
    min_date: date = date(2020, 1, 1)


@dataclass
class Issue:
    rule: str
    column: str
    count: int
    examples: list[str] = field(default_factory=list)


def _examples(df: pd.DataFrame, mask: pd.Series) -> list[str]:
    rows = df[mask].head(MAX_EXAMPLES).to_dict("records")
    return [
        ", ".join(f"{col}={'NULL' if pd.isna(val) else val}" for col, val in row.items())
        for row in rows
    ]


def _issue(rule: str, column: str, df: pd.DataFrame, mask: pd.Series) -> Issue:
    return Issue(rule, column, int(mask.sum()), _examples(df, mask))


def check_nulls(df: pd.DataFrame) -> list[Issue]:
    issues = []
    for col in df.columns:
        mask = df[col].isna()
        if mask.any():
            issues.append(_issue("Valores nulos", col, df, mask))
    return issues


def check_duplicates(df: pd.DataFrame, key: str | None = None) -> list[Issue]:
    issues = []
    full = df.duplicated(keep="first")
    if full.any():
        issues.append(_issue("Duplicata completa", "(linha inteira)", df, full))
    if key and key in df.columns:
        by_key = df.duplicated(subset=[key], keep="first") & ~full
        if by_key.any():
            issues.append(_issue("Duplicata por chave", key, df, by_key))
    return issues


def check_type_consistency(df: pd.DataFrame, columns: tuple[str, ...]) -> list[Issue]:
    issues = []
    for col in columns:
        if col not in df.columns:
            continue
        numeric = pd.to_numeric(df[col], errors="coerce")
        mask = df[col].notna() & numeric.isna()
        if mask.any():
            issues.append(_issue("Inconsistência de tipo", col, df, mask))
    return issues


def check_value_ranges(
    df: pd.DataFrame,
    numeric: tuple[str, ...],
    dates: tuple[str, ...],
    min_value: float,
    min_date: date,
    max_date: date,
) -> list[Issue]:
    issues = []
    for col in numeric:
        if col not in df.columns:
            continue
        mask = pd.to_numeric(df[col], errors="coerce") < min_value
        if mask.any():
            issues.append(_issue("Valor fora do intervalo esperado", col, df, mask))
    for col in dates:
        if col not in df.columns:
            continue
        parsed = pd.to_datetime(df[col], format=DATE_FORMAT, errors="coerce")
        mask = (parsed < pd.Timestamp(min_date)) | (parsed > pd.Timestamp(max_date))
        if mask.any():
            issues.append(_issue("Data fora do intervalo esperado", col, df, mask))
    return issues


def check_format(
    df: pd.DataFrame, emails: tuple[str, ...], dates: tuple[str, ...]
) -> list[Issue]:
    issues = []
    for col in emails:
        if col not in df.columns:
            continue
        text = df[col].astype("string")
        valid = text.str.match(EMAIL_RE).fillna(False).astype(bool)
        mask = text.notna().astype(bool) & ~valid
        if mask.any():
            issues.append(_issue("Formato inválido (e-mail)", col, df, mask))
    for col in dates:
        if col not in df.columns:
            continue
        text = df[col].astype("string")
        parsed = pd.to_datetime(df[col], format=DATE_FORMAT, errors="coerce")
        valid = text.str.match(DATE_RE).fillna(False).astype(bool) & parsed.notna()
        mask = text.notna().astype(bool) & ~valid
        if mask.any():
            issues.append(_issue("Formato inválido (data)", col, df, mask))
    return issues


def run_all(
    df: pd.DataFrame, config: TableConfig, today: date | None = None
) -> list[Issue]:
    max_date = (today or date.today()) + timedelta(days=1)
    return [
        *check_nulls(df),
        *check_duplicates(df, config.key),
        *check_type_consistency(df, config.numeric),
        *check_value_ranges(
            df,
            config.numeric,
            config.dates,
            config.min_value,
            config.min_date,
            max_date,
        ),
        *check_format(df, config.emails, config.dates),
    ]
