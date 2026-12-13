# Estructura

- `etl/glue_job.py`: ETL (local o en Glue). Parámetros `--ENTRADA` y `--SALIDA` (carpeta local o `s3://`).
- `sql/`: tablas de Athena y consulta de referencia.
- `api/`: Lambda. `handler.py` (rutas), `analisis.py` (Athena y puntuación), `asistente.py` (giro y explicaciones, Bedrock con respaldo), `zona.py` (Location Service), `cache.py` (DynamoDB).
- `tests/`: pytest. Toda regla de puntuación nueva lleva su prueba.
- `frontend/src/`: `App.jsx` (estado y flujo), `api.js` (llamadas), `utils.js` (formato y colores), `components/` (una pieza de interfaz por archivo).
- `template.yaml`: toda la infraestructura del backend. `amplify.yml`: compilación del frontend.
- `docs/`: guía del frontend, fuentes y guion del video.
