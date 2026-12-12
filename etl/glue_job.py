"""M2 - ETL (AWS Glue Python Shell).

Pasos:
1. Leer raw/ desde S3.
2. Filtrar municipio de Centro (27-004).
3. Ajustar la poblacion del Censo 2020 al total de la Encuesta Intercensal 2025.
4. Asignar poblacion y negocios a hexagonos H3 (resolucion 8).
5. Escribir Parquet en clean/.
"""

POB_CENTRO_2025 = None  # TODO: valor de los tabulados de la EIC 2025


def main():
    pass


if __name__ == "__main__":
    main()