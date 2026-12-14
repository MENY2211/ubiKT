# UbiKT

**¿Dónde conviene abrir tu negocio en Villahermosa?**

UbiKT es una aplicación web que le dice a un emprendedor en qué zonas de Villahermosa, Tabasco, conviene abrir un negocio de un giro concreto: donde vive mucha gente y hay poca competencia. Escribes "papelería", "cafetería" o "gimnasio" y obtienes un mapa de calor de la ciudad, los desiertos comerciales del giro, las cinco mejores zonas explicadas en español y la lista de competidores a los que llegan tus clientes caminando.

- **Demo:** https://ubikt.amplify.app/
- **Video:** https://drive.google.com/file/d/18QQxuzYwppn1wHsxk2uEHzzmfNKj96i9/view?usp=sharing
- **Reto:** Inteligencia de Datos · Hackathon AWS desde Cero (Código Facilito × AWS), diciembre 2026

## El problema

Elegir mal la ubicación es una de las causas más comunes de cierre de negocios pequeños. Los datos para decidir mejor ya existen y son públicos (INEGI, CONAPO), pero están dispersos en archivos que un emprendedor no puede cruzar por su cuenta. Hoy solo las grandes cadenas pagan consultorías de geointeligencia para responder esta pregunta.

## La solución

UbiKT cruza cinco fuentes públicas y responde una sola pregunta de negocio: **¿dónde abro?**

1. El usuario escribe su giro en lenguaje natural.
2. UbiKT lo traduce al código de actividad económica del INEGI (SCIAN).
3. Divide la ciudad en 119 hexágonos de unos 0.7 km² y calcula para cada uno una **puntuación de oportunidad**.
4. Muestra el mapa, el top 5 con una explicación y los **desiertos comerciales**.
5. Al elegir una zona, calcula el área a la que se llega caminando 5, 10 o 15 minutos y muestra la **ficha de competidores** que hay dentro, con nombre y colonia.

### Funciones

| Función | Qué responde |
|---|---|
| **Mapa de oportunidad** | ¿Qué zonas de la ciudad tienen más gente por cada negocio del giro? |
| **Las 5 mejores zonas** | ¿Dónde empiezo a buscar local?, con una explicación en español |
| **Desiertos comerciales** | ¿Dónde vive mucha gente y no hay ningún negocio de mi giro? (zonas sin competidores y con más habitantes que la zona mediana de la ciudad) |
| **Zona caminable** | ¿A cuánta gente llego caminando 5, 10 o 15 minutos desde aquí? |
| **Ficha de competidores** | ¿Quiénes son mis competidores cercanos y en qué colonia están? |
| **Búsqueda en lenguaje natural** | Escribe "quiero poner una cafetería" o "gym" y UbiKT encuentra el giro oficial, con autocompletado y alternativas |

### Puntuación de oportunidad

```
oportunidad = población 2025 / (competidores del mismo giro + 1) × ajuste socioeconómico
```

- **Población 2025:** Censo 2020 por AGEB, repartida en hexágonos según su área y ajustada al total municipal de la Encuesta Intercensal 2025 (factor 1.031).
- **Competidores:** negocios del mismo código SCIAN dentro del hexágono, según el DENUE 11/2026.
- **Ajuste socioeconómico:** de 0.8 (más marginación) a 1.2 (menos marginación), con el índice de marginación urbana 2020 de CONAPO.
- Se normaliza de 0 a 1 respecto a la mejor zona de la ciudad.

## Arquitectura

```mermaid
flowchart LR
    subgraph Datos["Preparación de datos"]
        F["Fuentes públicas<br/>INEGI y CONAPO"] --> S3R["Amazon S3<br/>raw/"]
        S3R --> G["AWS Glue<br/>ETL a hexágonos H3"]
        G --> S3C["Amazon S3<br/>clean/ (Parquet)"]
        SF["AWS Step Functions"] -->|orquesta| G
        EB["EventBridge Scheduler<br/>junio y diciembre"] -->|dispara| SF
        S3C --- GC["Glue Data Catalog"]
    end

    subgraph Consulta["Consulta del usuario"]
        U["Usuario"] --> AMP["AWS Amplify<br/>React + MapLibre + deck.gl"]
        AMP --> APIG["Amazon API Gateway"]
        APIG --> L["AWS Lambda"]
        L <--> DDB["Amazon DynamoDB<br/>caché"]
        L --> ATH["Amazon Athena"]
        L -.-> BR["Amazon Bedrock<br/>integrado, pendiente de cuota"]
        L --> LOC["Amazon Location Service<br/>isócronas a pie"]
    end

    ATH --> GC
    ATH --> S3C
    L -.-> CW["Amazon CloudWatch<br/>panel y registros"]
```

Toda la infraestructura del backend se define como código en `template.yaml` (AWS SAM / CloudFormation) y se despliega con un solo comando.

## Servicios de AWS

| Servicio | Uso en UbiKT |
|---|---|
| **Amazon S3** | Lago de datos: archivos originales (`raw/`), datos procesados en Parquet (`clean/`) y resultados de Athena |
| **AWS Glue** | Job de Python que limpia los datos, ajusta la población a 2025 y la reparte en hexágonos H3 |
| **AWS Glue Data Catalog** | Esquema de las tablas que consulta Athena |
| **AWS Step Functions** | Orquesta el proceso de datos, con reintento automático |
| **Amazon EventBridge Scheduler** | Reprocesa los datos cada vez que el INEGI actualiza el DENUE (junio y diciembre) |
| **Amazon Athena** | Consultas SQL sobre los Parquet: población, competencia y competidores por giro |
| **AWS Lambda** | Backend de la API (Python 3.12, sin dependencias externas) |
| **Amazon API Gateway** | API HTTP pública con CORS y límite de 10 solicitudes por segundo |
| **Amazon DynamoDB** | Caché de resultados por giro y zona: la primera consulta tarda segundos y las siguientes son instantáneas |
| **Amazon Location Service** | Isócronas: área real a la que se llega caminando N minutos |
| **Amazon Bedrock** | Integrado en la API para elegir el giro SCIAN y redactar las recomendaciones. Nuestra cuenta nueva aún espera la aprobación de cuota de AWS, así que en producción responde el motor de respaldo (sinónimos y plantillas) y la app nunca se cae. Se activa con un solo despliegue, sin cambiar código |
| **Amazon CloudWatch** | Panel con consultas, tiempos de respuesta, errores y uso del caché |
| **AWS CloudFormation (SAM)** | Infraestructura como código |
| **AWS IAM** | Un rol con permisos mínimos para cada componente |
| **AWS Amplify** | Hosting del frontend con publicación automática desde GitHub |

## Datos públicos

| Fuente | Qué aporta | Edición |
|---|---|---|
| [DENUE](https://www.inegi.org.mx/app/mapa/denue/), INEGI | Ubicación y giro (SCIAN) de 24,935 negocios de Villahermosa | 11/2026 |
| [Censo de Población y Vivienda](https://www.inegi.org.mx/programas/ccpv/2020/), INEGI | Población por AGEB urbana | 2020 |
| [Encuesta Intercensal](https://www.inegi.org.mx/programas/eic/2025/), INEGI | Población 2025 del municipio de Centro (704,777) para el ajuste | 2025 |
| [Marco Geoestadístico](https://www.inegi.org.mx/temas/mg/), INEGI | Polígonos de las AGEB, versión del Censo 2020 para que las claves coincidan | 2020 |
| [Índice de marginación urbana](https://datos.gob.mx/dataset/indices_marginacion), CONAPO | Nivel socioeconómico por AGEB | 2020 |

Ningún dato identifica a personas. Los archivos no se guardan en el repositorio: viven en S3.

## API

URL base: `https://862rjgfbwj.execute-api.us-east-2.amazonaws.com`

| Ruta | Descripción |
|---|---|
| `GET /oportunidad?giro=papelería` | Zonas de oportunidad, top 5 y desiertos comerciales para un giro escrito libremente |
| `GET /oportunidad?codigo=465311` | Lo mismo con un código SCIAN exacto |
| `GET /zona?lat=17.9886&lng=-92.9303&codigo=465311&minutos=10` | Área caminable, ficha de competidores dentro y población aproximada |
| `GET /giros?q=cafe` | Sugerencias de giros para autocompletar |
| `GET /salud` | Comprobación de estado |

## Estructura del repositorio

```
ubiKT/
├── etl/glue_job.py        # ETL (corre en AWS Glue o en local)
├── sql/                   # Tablas de Athena y consulta de oportunidad
├── api/                   # Lambda: handler, análisis (Athena), asistente (Bedrock), zona (Location), caché
├── tests/                 # Pruebas con pytest
├── frontend/              # React + Vite + MapLibre + deck.gl
├── template.yaml          # Infraestructura (AWS SAM)
├── amplify.yml            # Configuración de Amplify Hosting
├── docs/                  # Guía del frontend y guion del video
└── .kiro/                 # Specs y steering usados con Kiro
```

## Cómo desplegarlo

Requisitos: AWS CLI v2, AWS SAM CLI, Python 3.12 con [uv](https://docs.astral.sh/uv/) y Node.js 20+.

```bash
# 1. Entorno de Python
uv sync
uv run pytest -q tests

# 2. Datos: descargar las fuentes en data/raw/ (ver tabla) y subirlas
aws s3 mb s3://<tu-bucket>
aws s3 sync data/raw s3://<tu-bucket>/raw/
aws s3 cp etl/glue_job.py s3://<tu-bucket>/scripts/glue_job.py

# 3. Infraestructura (la primera vez con --guided; BucketDatos=<tu-bucket>)
sam deploy --guided

# 4. Procesar los datos en la nube
aws stepfunctions start-execution --state-machine-arn <PipelineArn de las salidas>

# 5. Crear las tablas en Athena con sql/01_crear_tablas.sql (cambiando el bucket)

# 6. Frontend en local
cd frontend && npm install && npm run dev
```

Para activar la IA: `sam deploy --parameter-overrides BucketDatos=<tu-bucket> BedrockModelId=<id-del-modelo>`.

## Limitaciones

- **Población residente, no flotante.** El Censo cuenta dónde vive la gente, no dónde trabaja o compra. Zonas comerciales como el Centro aparecen con poca población aunque de día estén llenas.
- **Población 2025 estimada.** La Encuesta Intercensal tiene un coeficiente de variación de alrededor de 10% a nivel municipal, y el ajuste supone que todas las zonas crecieron al mismo ritmo.
- **El DENUE no captura todo el comercio informal** (puestos ambulantes, ventas desde casa), así que la competencia real puede ser mayor.
- **Solo competencia directa.** No considera negocios sustitutos (una tienda de conveniencia también vende café) ni complementarios (una escuela cerca de una papelería).
- **Alcance del MVP:** solo la ciudad de Villahermosa (localidad 0001 del municipio de Centro, 101 AGEB).
- UbiKT no predice ventas ni rentabilidad: indica dónde vale la pena ir a buscar local y dónde no.

## Siguientes pasos

- Extender a todo el municipio de Centro y a otras ciudades de Tabasco.
- Capa de **riesgo de inundación** (Atlas Nacional de Riesgos, CENAPRED), clave en Villahermosa.
- Contar competidores en hexágonos vecinos y negocios complementarios.
- Población flotante con datos de movilidad.

## Equipo

| Integrante | GitHub | Rol |
|---|---|---|
| **perezancerof** | [MENY2211](https://github.com/MENY2211) | Datos, ETL, backend e infraestructura en AWS |
| **angelaledev** | [AngelAleDev17](https://github.com/AngelAleDev17) | Frontend, diseño de la interfaz y video |

Desarrollado con [Kiro](https://kiro.dev) durante el Hackathon AWS desde Cero de Código Facilito, del 11 al 14 de diciembre de 2026.

Datos: INEGI y CONAPO, bajo sus términos de libre uso.
