# Validador de Qualidade de Dados para PostgreSQL

Ferramenta de linha de comando que lê uma tabela do PostgreSQL, aplica um conjunto de regras determinísticas de qualidade, gera um **relatório técnico** em Markdown e grava as ocorrências de cada execução numa tabela chamada `quality_report`. Um dashboard no Power BI lê essa tabela e mostra a saúde dos dados ao longo do tempo.

A validação não usa IA. Toda a lógica vive em regras pandas, modulares e testáveis isoladamente.

## Por que esse projeto existe

É um projeto de portfólio que percorre o caminho completo de um dado: banco relacional, validação em Python, relatório legível e painel de acompanhamento. As regras são propositalmente simples. O foco está em mostrar um pipeline pequeno, organizado, testado e fácil de rodar.

## Stack

- Python 3 + pandas (validação)
- PostgreSQL 16 via Docker Compose
- SQLAlchemy + psycopg2 (conexão e leitura/escrita no banco)
- `python-dotenv` para carregar a string de conexão do `.env`
- CLI via `argparse`
- pytest + GitHub Actions (testes e CI)
- Power BI (painel sobre a tabela `quality_report`)

## Estrutura

```
data-quality-validator-pg/
├── main.py                  # CLI: orquestra o pipeline completo
├── docker-compose.yml       # PostgreSQL 16
├── requirements.txt
├── .env.example
├── data/
│   └── pedidos_exemplo.csv  # dataset sintético com problemas plantados
├── src/
│   ├── generate_dataset.py  # gera a tabela/CSV de exemplo
│   ├── validators.py        # as 5 regras de validação
│   ├── config.py            # quais colunas cada tabela valida
│   ├── report.py            # relatório em Markdown e gravação em quality_report
│   └── db.py                # conexão via DATABASE_URL
├── tests/                   # pytest: cada regra e o dataset de exemplo
├── .github/workflows/       # CI que roda os testes
└── output/                  # gerado ao rodar (não versionado)
    └── relatorio_tecnico.md
```

## Regras de validação implementadas

Cada regra é uma função isolada em `src/validators.py`, o que facilita explicar e testar uma de cada vez:

1. **`check_nulls`**: valores nulos por coluna, com contagem e percentual sobre o total de linhas.
2. **`check_duplicates`**: duplicata completa (linha idêntica repetida) e duplicata por chave (mesmo `id_pedido` com dados diferentes).
3. **`check_type_consistency`**: texto numa coluna que deveria ser numérica (por exemplo, `abc` em `valor`).
4. **`check_value_ranges`**: valor negativo e data fora da janela entre 2020-01-01 e amanhã.
5. **`check_format`**: e-mail sem `@` ou domínio e data fora do padrão `YYYY-MM-DD`.

`check_nulls` e a duplicata completa funcionam em qualquer tabela. As demais regras usam as colunas declaradas em `src/config.py`. Se a tabela não tiver alguma dessas colunas, a regra correspondente é pulada em vez de quebrar a execução. A data máxima aceita é calculada na hora (hoje + 1 dia), então a regra não envelhece.

## Como rodar

```
docker compose up -d
pip install -r requirements.txt
python main.py --seed
```

O `--seed` recria a tabela `pedidos` (34 linhas, com 9 problemas plantados de propósito), valida, escreve `output/relatorio_tecnico.md` e grava as ocorrências em `quality_report`.

Para ver só a validação, sem banco e sem Docker:

```
python main.py --csv data/pedidos_exemplo.csv
```

Nesse modo o programa lê o CSV e não grava em `quality_report`.

## Exemplo de execução

Rodando contra o dataset incluído, o comando gera `output/relatorio_tecnico.md`. Recorte da saída real:

```
# Relatório Técnico de Qualidade de Dados

- **Tabela analisada:** `pedidos`
- **Total de linhas:** 34
- **Tipos de problema encontrados:** 9

### Valores nulos (coluna `email`)
- **Ocorrências:** 2 (5.9%)
- **Exemplos:**
  - `id_pedido=1025, ..., email=NULL, data_pedido=2025-02-10, valor=120.00, status=pago`

### Inconsistência de tipo (coluna `valor`)
- **Ocorrências:** 1 (2.9%)
- **Exemplos:**
  - `id_pedido=1028, ..., valor=abc, status=pago`

### Valor fora do intervalo esperado (coluna `valor`)
- **Ocorrências:** 1 (2.9%)
- **Exemplos:**
  - `id_pedido=1029, ..., valor=-45.00, status=pago`

(... demais seções: duplicata completa, duplicata por chave, data fora do intervalo, formato inválido de e-mail e de data ...)
```

No banco, cada execução acrescenta uma linha por problema em `quality_report`:

| rule | column_name | occurrences | pct |
| --- | --- | --- | --- |
| Valores nulos | email | 2 | 5.88 |
| Duplicata por chave | id_pedido | 1 | 2.94 |
| Inconsistência de tipo | valor | 1 | 2.94 |
| Formato inválido (data) | data_pedido | 1 | 2.94 |

A tabela completa tem as colunas `run_at`, `table_name`, `rule`, `column_name`, `occurrences`, `total_rows` e `pct`.

## Dashboard no Power BI

No Power BI Desktop, escolha Obter dados > Banco de dados PostgreSQL, informe `localhost:5432`, banco `quality`, usuário e senha `postgres`, e importe `quality_report`. Como cada execução guarda `run_at`, dá para montar gráficos de ocorrências por regra e da evolução da qualidade ao longo do tempo.

## Testes

```
pytest -q
```

Os testes cobrem cada regra isoladamente e o dataset de exemplo (os 9 problemas plantados precisam ser encontrados, com as contagens exatas). Nenhum banco é necessário. O GitHub Actions roda a suíte a cada push e pull request.

## Validar outra tabela

Declare as colunas em `src/config.py`:

```python
"clientes": TableConfig(key="id_cliente", emails=("email",), dates=("data_cadastro",)),
```

## Por que qualidade de dados importa

Um dashboard só vale o que os dados por trás dele valem. Um valor negativo, um pedido duplicado ou uma data em formato errado passam despercebidos e acabam distorcendo totais, médias e decisões. Validar a tabela antes de alimentar relatórios transforma esse problema em algo visível e mensurável: o painel mostra quais regras falham, quantas vezes e se a situação melhora ou piora com o tempo.