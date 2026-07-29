"""
Configuración central del pipeline ETL.
Modifica aquí valores como el límite de registros o la ruta de la base de datos
sin tocar la lógica de extract/transform/load.
"""

import os

# --- Fuente de datos: SECOP II (Contratos Electrónicos) en datos.gov.co ---
# Portal de datos abiertos del Estado colombiano, API Socrata (SODA).
SOCRATA_BASE_URL = "https://www.datos.gov.co/resource"
DATASET_ID = "p6dx-8zbt"  # SECOP II - Contratos Electrónicos

# Columnas que se piden a la API (evita traer las ~60 columnas del dataset original)
SELECT_FIELDS = [
    "id_contrato",
    "referencia_del_contrato",
    "codigo_entidad",
    "entidad",
    "nit_entidad",
    "departamento",
    "ciudad",
    "orden",
    "sector",
    "documento_proveedor",
    "proveedor_adjudicado",
    "tipodocproveedor",
    "es_pyme",
    "tipo_de_contrato",
    "modalidad_de_contratacion",
    "estado_contrato",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "valor_del_contrato",
    "objeto_del_contrato",
]

DEFAULT_LIMIT = 5000  # registros por corrida (ajustable)

# --- Rutas locales ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_JSON_PATH = os.path.join(DATA_DIR, "contratos_raw.json")
SCHEMA_PATH = os.path.join(BASE_DIR, "sql", "schema.sql")
DB_PATH = os.path.join(DATA_DIR, "secop.db")

# Archivo de datos de ejemplo para probar el pipeline sin conexión a internet
SAMPLE_DATA_PATH = os.path.join(BASE_DIR, "sample_data", "sample_contratos.json")
