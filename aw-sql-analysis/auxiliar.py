import psycopg2
import pandas as pd

def conn():
    return psycopg2.connect(
        dbname="Adventureworks",
        user="postgres",
        password="Amaly1327",
        host="localhost",
        port="5432"
    )

# Obtener todas las tablas en una lista legible
query_tablas = """
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_type = 'BASE TABLE'
  AND table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name;
"""

with conn() as conexion:
    df_tablas = pd.read_sql(query_tablas, conexion)

lista_tablas = [
    f"{fila.table_schema}.{fila.table_name}"
    for fila in df_tablas.itertuples(index=False)
]

print(f"Se encontraron {len(lista_tablas)} tablas:\n")
for tabla in lista_tablas:
    print(tabla)