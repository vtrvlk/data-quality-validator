from datetime import date

import pandas as pd

from src.config import TABLES
from src.generate_dataset import build_dataframe
from src.validators import (
    check_duplicates,
    check_format,
    check_nulls,
    check_type_consistency,
    check_value_ranges,
    run_all,
)


def test_check_nulls_counts_per_column():
    df = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", None]})
    result = {i.column: i.count for i in check_nulls(df)}
    assert result == {"a": 1, "b": 1}


def test_check_nulls_clean_frame_returns_nothing():
    assert check_nulls(pd.DataFrame({"a": [1, 2]})) == []


def test_full_and_key_duplicates_are_separated():
    df = pd.DataFrame(
        {
            "id": ["1", "1", "2", "2"],
            "v": ["a", "a", "b", "c"],
        }
    )
    result = {i.rule: i.count for i in check_duplicates(df, key="id")}
    assert result == {"Duplicata completa": 1, "Duplicata por chave": 1}


def test_type_consistency_flags_text_in_numeric_column():
    df = pd.DataFrame({"valor": ["10.5", "abc", None]})
    (issue,) = check_type_consistency(df, ("valor",))
    assert issue.count == 1


def test_negative_value_is_out_of_range():
    df = pd.DataFrame({"valor": ["10", "-1"]})
    (issue,) = check_value_ranges(
        df, ("valor",), (), 0.0, date(2020, 1, 1), date(2030, 1, 1)
    )
    assert issue.count == 1


def test_date_outside_window_is_out_of_range():
    df = pd.DataFrame({"d": ["2025-01-01", "1900-01-01", "2099-01-01"]})
    (issue,) = check_value_ranges(
        df, (), ("d",), 0.0, date(2020, 1, 1), date(2030, 1, 1)
    )
    assert issue.count == 2


def test_invalid_email_and_date_format():
    df = pd.DataFrame(
        {
            "email": ["a@b.com", "sem-arroba", None],
            "d": ["2025-01-01", "15/02/2025", None],
        }
    )
    result = {i.rule: i.count for i in check_format(df, ("email",), ("d",))}
    assert result == {"Formato inválido (e-mail)": 1, "Formato inválido (data)": 1}


def test_missing_columns_are_skipped_without_error():
    df = pd.DataFrame({"outra": [1, 2]})
    assert run_all(df, TABLES["pedidos"]) == []


def test_sample_dataset_has_all_nine_planted_problems():
    issues = run_all(build_dataframe(), TABLES["pedidos"])
    found = {(i.rule, i.column): i.count for i in issues}
    assert found == {
        ("Valores nulos", "email"): 2,
        ("Valores nulos", "valor"): 1,
        ("Duplicata completa", "(linha inteira)"): 1,
        ("Duplicata por chave", "id_pedido"): 1,
        ("Inconsistência de tipo", "valor"): 1,
        ("Valor fora do intervalo esperado", "valor"): 1,
        ("Data fora do intervalo esperado", "data_pedido"): 1,
        ("Formato inválido (e-mail)", "email"): 1,
        ("Formato inválido (data)", "data_pedido"): 1,
    }
