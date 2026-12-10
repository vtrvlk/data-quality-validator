# validador de qualidade de dados pra postgresql

ferramenta de linha de comando que olha uma tabela do postgresql, caça dado errado e te entrega um relatório dizendo o que achou. o resultado também vai pra uma tabela chamada `quality_report`, que o power bi lê pra montar um painel de qualidade.

não tem ia na validação. cada regra é uma função pandas separada, fácil de testar e de explicar.

## como rodar

```
docker compose up -d
pip install -r requirements.txt
python main.py --seed
```

o `--seed` cria a tabela `pedidos` (34 linhas, com 9 problemas plantados de propósito), valida tudo, escreve o relatório em `output/relatorio_tecnico.md` e grava as ocorrências em `quality_report`.

sem docker, só pra ver funcionando:

```
python main.py --csv data/pedidos_exemplo.csv
```

## o que ele checa

1. `check_nulls`: valor vazio em cada coluna, com contagem e percentual.
2. `check_duplicates`: linha repetida igualzinha e pedido com o mesmo `id_pedido` mas dados diferentes.
3. `check_type_consistency`: texto escondido numa coluna que devia ser número.
4. `check_value_ranges`: valor negativo e data fora da janela de 2020-01-01 até amanhã.
5. `check_format`: e-mail sem `@` ou sem domínio e data fora do padrão `YYYY-MM-DD`.

se a tabela não tem alguma coluna que a regra usa, a regra é pulada e nada quebra.

## como o projeto tá organizado

```
main.py                  cli que junta tudo
src/validators.py        as regras e o dataclass TableConfig
src/config.py            quais colunas cada tabela valida
src/report.py            relatório em markdown e gravação em quality_report
src/db.py                conexão com o banco via DATABASE_URL
src/generate_dataset.py  dados de exemplo com erro plantado
tests/                   pytest: cada regra e o dataset de exemplo
docker-compose.yml       postgresql 16
```

## power bi

conecta no postgresql (`localhost:5432`, banco `quality`, usuário e senha `postgres`) e importa a tabela `quality_report`. as colunas são `run_at`, `table_name`, `rule`, `column_name`, `occurrences`, `total_rows` e `pct`.

## testes

```
pytest -q
```

não precisa de banco pra rodar. o github actions roda a suíte sozinho a cada push.

## quer validar outra tabela?

é só declarar as colunas em `src/config.py`:

```python
"clientes": TableConfig(key="id_cliente", emails=("email",), dates=("data_cadastro",)),
```