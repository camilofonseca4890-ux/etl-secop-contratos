"""
Orquestador del pipeline ETL: Extract -> Transform -> Load.

Uso:
    python main.py                # descarga datos reales de la API
    python main.py --sample       # usa datos de muestra locales (sin internet)
    python main.py --limit 2000   # cambia cuántos registros se piden a la API
"""

import argparse
import logging

import config
from src import extract, transform, load


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pipeline ETL de contratos SECOP II")
    parser.add_argument("--sample", action="store_true",
                         help="usar datos de muestra locales en vez de llamar a la API")
    parser.add_argument("--limit", type=int, default=config.DEFAULT_LIMIT,
                         help="cantidad de registros a solicitar a la API")
    return parser.parse_args()


def run(use_sample: bool, limit: int) -> None:
    logging.info("=== Iniciando pipeline ETL ===")

    # Extract
    if use_sample:
        datos_crudos = extract.load_sample_data()
    else:
        datos_crudos = extract.fetch_contratos(limit=limit)
    extract.save_raw(datos_crudos)

    # Transform
    tablas = transform.transform(datos_crudos)

    # Load
    load.load_all(tablas)

    logging.info("=== Pipeline terminado. Base de datos en: %s ===", config.DB_PATH)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    args = parse_args()
    run(use_sample=args.sample, limit=args.limit)
