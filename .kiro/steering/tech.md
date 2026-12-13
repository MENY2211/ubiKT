# Tecnología

- AWS, región **us-east-2**. Infraestructura como código en `template.yaml` (AWS SAM); se despliega con `sam deploy`.
- Backend: Python 3.12 en Lambda, **sin dependencias externas** (solo `boto3`, incluido en el runtime).
- ETL: Python en AWS Glue Python Shell 3.9 (pandas, geopandas, h3, pyarrow). No usar sintaxis exclusiva de Python 3.10+ en `etl/`.
- Consultas: Amazon Athena sobre Parquet en S3. Los códigos SCIAN se validan con `^\d{6}$` antes de entrar a SQL.
- IA: Amazon Bedrock siempre con respaldo; ningún flujo puede depender de que Bedrock responda.
- Caché: DynamoDB con clave versionada. Si cambia el formato de una respuesta, sube `VERSION` en `api/cache.py`.
- Frontend: React + Vite, MapLibre GL (OpenFreeMap) y deck.gl (`H3HexagonLayer`). `maplibregl.setWorkerUrl(workerUrl)` es obligatorio con Vite.
- Entorno local con `uv` (`uv sync`, `uv run pytest -q tests`).
- Nunca subir llaves, `.env`, datos de `data/` ni el número de cuenta de AWS.
