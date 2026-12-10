from src.validators import TableConfig

# Cada tabela validável declara quais colunas recebem cada tipo de regra.
TABLES = {
    "pedidos": TableConfig(
        key="id_pedido",
        numeric=("valor",),
        dates=("data_pedido",),
        emails=("email",),
    ),
}
