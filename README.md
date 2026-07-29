# ETL de Contratos Públicos (SECOP II)

Pipeline ETL que extrae contratos públicos colombianos desde la API abierta
de [datos.gov.co](https://www.datos.gov.co) (dataset **SECOP II - Contratos
Electrónicos**), los transforma y normaliza, y los carga en una base de
datos relacional.

## Flujo del pipeline

```mermaid
flowchart LR
    A[Extract\nAPI Socrata datos.gov.co] --> B[Transform\nlimpieza + normalización\ncon Pandas]
    B --> C[Load\nSQLite / PostgreSQL]
    C --> D[(Base de datos\nlista para consultar)]
```

1. **Extract** (`src/extract.py`): descarga contratos desde la API pública
   mediante peticiones HTTP con reintentos y *backoff*, y guarda el JSON
   crudo en `data/contratos_raw.json` (tal como llega de la fuente, sin
   modificar).
2. **Transform** (`src/transform.py`): limpia tipos de dato (fechas, montos
   numéricos), descarta filas sin llave primaria, y **normaliza** la tabla
   ancha original en 3 tablas relacionales para eliminar redundancia.
3. **Load** (`src/load.py`): crea el esquema (si no existe) y carga las 3
   tablas con `INSERT OR REPLACE`, de forma que correr el pipeline varias
   veces **no duplica datos** (idempotencia).

## Modelo de datos

```mermaid
erDiagram
    ENTIDADES ||--o{ CONTRATOS : contrata
    PROVEEDORES ||--o{ CONTRATOS : ejecuta

    ENTIDADES {
        string codigo_entidad PK
        string entidad
        string nit_entidad
        string departamento
        string ciudad
    }
    PROVEEDORES {
        string documento_proveedor PK
        string proveedor_adjudicado
        string es_pyme
    }
    CONTRATOS {
        string id_contrato PK
        string codigo_entidad FK
        string documento_proveedor FK
        string tipo_de_contrato
        string estado_contrato
        real valor_del_contrato
    }
```

La tabla original de la API es una sola vista "plana" con ~60 columnas que
repite el nombre de la entidad y del proveedor en cada fila. Separarla en
`entidades`, `proveedores` y `contratos` sigue el mismo principio de
normalización usado en un modelo relacional clásico: cada dato vive en un
solo lugar y se referencia por llave foránea.

## Instalación

```bash
git clone <url-de-tu-repo>
cd etl-secop
pip install -r requirements.txt
```

## Uso

```bash
# Correr con datos reales de la API (por defecto trae 5000 registros)
python main.py

# Correr con datos de muestra locales (no requiere internet)
python main.py --sample

# Cambiar cuántos registros se piden a la API
python main.py --limit 2000
```

Al terminar, los datos quedan en `data/secop.db` (SQLite). Ejemplo de
consulta:

```python
import sqlite3
conn = sqlite3.connect("data/secop.db")
cur = conn.execute("""
    SELECT e.entidad, p.proveedor_adjudicado, c.valor_del_contrato
    FROM contratos c
    JOIN entidades e ON c.codigo_entidad = e.codigo_entidad
    JOIN proveedores p ON c.documento_proveedor = p.documento_proveedor
    ORDER BY c.valor_del_contrato DESC
    LIMIT 10
""")
for fila in cur.fetchall():
    print(fila)
```

## Decisiones de diseño

- **SQLite en vez de Postgres/MySQL**: para que el proyecto corra sin
  instalar un motor de base de datos aparte. El esquema (`sql/schema.sql`)
  usa SQL estándar; migrar a Postgres o MySQL solo requiere cambiar la
  conexión en `src/load.py`.
- **Idempotencia con `INSERT OR REPLACE`**: correr el pipeline dos veces
  con los mismos datos no genera duplicados, algo esencial en un proceso
  que se ejecutará de forma recurrente.
- **Separación en 3 módulos (extract/transform/load)**: cada fase se puede
  probar y modificar de forma independiente, y es la misma estructura que
  se usa en herramientas de orquestación como Airflow.
- **`--sample`**: permite verificar que el pipeline completo funciona sin
  depender de la disponibilidad de la API externa.

## Posibles extensiones

- Migrar la carga a PostgreSQL y desplegarlo en la nube (AWS RDS, Supabase).
- Orquestar con Airflow o un cron job para correrlo diariamente.
- Agregar un dashboard en Power BI conectado directamente a la base de datos.
- Agregar pruebas unitarias con `pytest` para `transform.py`.

## Estructura del proyecto

```
etl-secop/
├── main.py              # orquestador: extract -> transform -> load
├── config.py             # configuración central (endpoint, columnas, rutas)
├── requirements.txt
├── sql/
│   └── schema.sql        # definición de las 3 tablas
├── src/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── sample_data/
│   └── sample_contratos.json   # datos de ejemplo para probar sin internet
└── data/                  # se genera al correr el pipeline (ignorado en git)
```
