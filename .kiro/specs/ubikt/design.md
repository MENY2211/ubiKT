# Diseño: UbiKT

## Resumen

UbiKT es una aplicación serverless en AWS (región us-east-2). Los datos públicos se procesan una vez por semestre en un pipeline de datos, y cada consulta del usuario solo lee resultados ya preparados. Así las respuestas son rápidas y el costo de operación es casi cero.

## Arquitectura

```mermaid
flowchart LR
    subgraph Datos
        F[INEGI y CONAPO] --> S3R[S3 raw/]
        S3R --> G[Glue: ETL a H3]
        G --> S3C[S3 clean/ Parquet]
        SF[Step Functions] --> G
        EB[EventBridge Scheduler] --> SF
    end
    subgraph Consulta
        U[Usuario] --> AMP[Amplify: React]
        AMP --> APIG[API Gateway]
        APIG --> L[Lambda]
        L <--> DDB[DynamoDB caché]
        L --> ATH[Athena]
        L --> BR[Bedrock]
        L --> LOC[Location Service]
    end
    ATH --> S3C
```

## Componentes

### M1. Ingesta (S3)
Archivos originales en `s3://<bucket>/raw/`: DENUE (CSV, latin-1, columnas en mayúsculas), Censo 2020 por AGEB (CSV), Marco Geoestadístico 2020 (`27a.shp`) y CONAPO (`imu_2020.csv`).

### M2. ETL (`etl/glue_job.py`, AWS Glue Python Shell 3.9)
1. Población 2020 por AGEB de Villahermosa: filas con `MZA = "000"` y `AGEB ≠ "0000"`.
2. Factor de ajuste a 2025 = 704,777 (EIC 2025, Centro) / 683,607 (Censo 2020, Centro) = 1.031.
3. Unión con el índice de marginación de CONAPO por `CVEGEO`.
4. Reparto de la población de cada AGEB entre celdas H3 de resolución 10 según su área y suma por hexágono de resolución 8.
5. Negocios del DENUE ubicados en hexágonos por latitud y longitud; se conservan los que caen en hexágonos de la ciudad.
6. Salida en Parquet: `hex_poblacion`, `hex_competencia`, `negocios`, `giros`.

Decisión: se usa el Marco Geoestadístico de 2020 y no uno más reciente, porque las claves de AGEB deben coincidir con las del Censo 2020.

### M3. Análisis (`api/analisis.py`, Athena)
Consultas en paralelo sobre las tablas del Glue Data Catalog. Calcula la oportunidad, el grado de marginación y los desiertos comerciales (competidores = 0 y población ≥ mediana de la ciudad).

### M4. Asistente (`api/asistente.py`, Bedrock con respaldo)
- Búsqueda de candidatos: sinónimos frecuentes, normalización de acentos y coincidencia de palabras con el catálogo SCIAN real de la ciudad; penalización a giros de mayoreo y fabricación.
- Bedrock elige el giro entre los candidatos y redacta las explicaciones, solo con los números calculados.
- Cualquier error de Bedrock (cuota, permisos, red, JSON inválido) activa el respaldo: el primer candidato y explicaciones con plantilla.

### M5. API (`api/handler.py`, API Gateway HTTP API + Lambda)
| Ruta | Descripción |
|---|---|
| `GET /oportunidad?giro=` o `?codigo=` | Hexágonos, top 5, desiertos, competidores, alternativas y resumen |
| `GET /zona?lat=&lng=&codigo=&minutos=` | Isócrona a pie, competidores dentro y población aproximada |
| `GET /giros?q=` | Sugerencias para autocompletar |
| `GET /salud` | Estado |

Caché en DynamoDB con clave versionada (`v3#resultado#<codigo>`) y TTL de 7 días. Sin dependencias externas: solo `boto3`.

### Zona caminable (`api/zona.py`, Location Service)
`CalculateIsolines` en modo peatonal. La población dentro del área se estima con la fracción de cada hexágono que cae dentro del polígono, muestreando una cuadrícula de puntos.

### M6. Frontend (`frontend/`, React + Vite + MapLibre + deck.gl, Amplify)
Mapa base de OpenFreeMap; hexágonos con `H3HexagonLayer`; competidores con `ScatterplotLayer`; área caminable con `GeoJsonLayer`. Componentes: `Buscador`, `Bienvenida`, `Resultados`, `DetalleZona`, `Leyenda`, `Mapa`.

### M7. Operación
SAM/CloudFormation, IAM con permisos mínimos, límite de 10 solicitudes por segundo, CORS restringido al dominio de Amplify, panel de CloudWatch y límite de gasto del proyecto.

## Modelo de datos

| Tabla | Columnas |
|---|---|
| `hex_poblacion` | h3, pob_2020, pob_2025, agebs, im_2020, lat, lng |
| `hex_competencia` | h3, codigo_act, competidores |
| `negocios` | h3, codigo_act, nombre_act, nombre, per_ocu, colonia, lat, lng |
| `giros` | codigo_act, nombre_act, negocios |

## Manejo de errores
- Giro no encontrado: 404 con sugerencia de palabras.
- Parámetros inválidos o punto fuera de la ciudad: 400.
- Fallo de Bedrock o de la caché: se registra en CloudWatch y se continúa sin ellos.
- Error interno: 500 con mensaje genérico; el detalle solo queda en los registros.

## Pruebas
`pytest` sobre la puntuación, los grados de marginación, la validación de códigos, los sinónimos, los desiertos comerciales y la geometría de la zona caminable. Pruebas de extremo a extremo del frontend en navegador con respuestas simuladas de la API.
