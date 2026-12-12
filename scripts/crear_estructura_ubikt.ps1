<#
  crear_estructura_ubikt.ps1
  Crea la estructura de carpetas y archivos base del proyecto UbiKT.

  Uso (desde PowerShell, en la carpeta donde quieras el proyecto):
      powershell -ExecutionPolicy Bypass -File .\crear_estructura_ubikt.ps1
  Opcional, con otra ruta o nombre:
      powershell -ExecutionPolicy Bypass -File .\crear_estructura_ubikt.ps1 -Raiz "C:\proyectos\ubikt"

  No sobrescribe archivos que ya existan: se puede correr varias veces sin riesgo.
#>

param(
    [string]$Raiz = (Join-Path (Get-Location) "ubikt")
)

$ErrorActionPreference = "Stop"

function Nueva-Carpeta([string]$ruta) {
    $completa = Join-Path $Raiz $ruta
    if (-not (Test-Path $completa)) {
        New-Item -ItemType Directory -Path $completa -Force | Out-Null
        Write-Host "  [carpeta] $ruta" -ForegroundColor Cyan
    }
}

function Nuevo-Archivo([string]$ruta, [string]$contenido = "") {
    $completa = Join-Path $Raiz $ruta
    $carpeta = Split-Path $completa -Parent
    if (-not (Test-Path $carpeta)) { New-Item -ItemType Directory -Path $carpeta -Force | Out-Null }
    if (-not (Test-Path $completa)) {
        # UTF-8 sin BOM para que Python, Git y Linux lo lean sin problemas
        [System.IO.File]::WriteAllText($completa, $contenido, (New-Object System.Text.UTF8Encoding($false)))
        Write-Host "  [archivo] $ruta" -ForegroundColor Green
    } else {
        Write-Host "  [existe]  $ruta (no se modifico)" -ForegroundColor DarkGray
    }
}

Write-Host ""
Write-Host "Creando proyecto UbiKT en: $Raiz" -ForegroundColor Yellow
Write-Host ""

# ---------------------------------------------------------------
# 1. Carpetas
# ---------------------------------------------------------------
$carpetas = @(
    ".kiro\specs\ubikt",
    ".kiro\steering",
    "docs\arquitectura",
    "docs\video",
    "data\raw\denue",
    "data\raw\censo2020",
    "data\raw\marco_geoestadistico",
    "data\raw\conapo",
    "data\clean",
    "ingesta",
    "etl\notebooks",
    "api",
    "sql",
    "infra\statemachine",
    "tests",
    "scripts"
)
foreach ($c in $carpetas) { Nueva-Carpeta $c }

# ---------------------------------------------------------------
# 2. Archivos de la raiz
# ---------------------------------------------------------------
Nuevo-Archivo ".gitignore" @'
# Entornos y secretos (NUNCA subir)
.env
.venv/
venv/
*.pem
.aws/

# Datos (pesan mucho; viven en S3)
data/raw/**
data/clean/**
!data/**/.gitkeep

# Python
__pycache__/
*.pyc
.pytest_cache/
.ipynb_checkpoints/

# Node / frontend
node_modules/
frontend/dist/
frontend/.env*

# AWS SAM
.aws-sam/
samconfig.toml

# Sistema y editores
.DS_Store
Thumbs.db
'@

Nuevo-Archivo "README.md" @'
# UbiKT

Donde conviene abrir tu negocio en Villahermosa, Tabasco.

UbiKT cruza los negocios registrados en el DENUE (INEGI) con la poblacion y el nivel
socioeconomico de cada zona, y muestra un mapa de calor con las mejores ubicaciones
para el giro que elijas.

## Demo
- URL publica: (pendiente)
- Video: (pendiente)

## Arquitectura
Ver `docs/arquitectura/`.

## Servicios de AWS
S3, Glue, Step Functions, Lambda, Athena, Bedrock, API Gateway, DynamoDB,
Location Service, Amplify, IAM, CloudWatch, Budgets, EventBridge Scheduler.

## Datos publicos
- DENUE 05/2026 (INEGI)
- Censo de Poblacion y Vivienda 2020, resultados por AGEB (INEGI)
- Encuesta Intercensal 2025 (INEGI)
- Marco Geoestadistico (INEGI)
- Indice de marginacion urbana 2020 (CONAPO)

Los datos no se suben al repositorio: se descargan con `ingesta/` y viven en S3.

## Como correrlo
(pendiente)

## Equipo
(pendiente)
'@

Nuevo-Archivo ".env.example" @'
# Copia este archivo como .env y llena los valores. El .env NUNCA se sube a GitHub.
AWS_REGION=us-east-1
S3_BUCKET=ubikt-datos
ATHENA_DATABASE=ubikt
ATHENA_OUTPUT=s3://ubikt-datos/athena-results/
DYNAMO_TABLE=ubikt-cache
BEDROCK_MODEL_ID=
'@

Nuevo-Archivo "requirements-dev.txt" @'
pandas
geopandas
h3
pyarrow
boto3
requests
jupyter
pytest
ruff
python-dotenv
'@

Nuevo-Archivo "template.yaml" @'
# AWS SAM: Lambdas, API Gateway y DynamoDB de UbiKT
AWSTemplateFormatVersion: "2010-09-09"
Transform: AWS::Serverless-2016-10-31
Description: UbiKT - backend

# TODO: definir aqui
#   - IngestaFunction (ingesta/handler.py)
#   - ApiFunction (api/handler.py) + evento GET /oportunidad
#   - CacheTable (DynamoDB)
#   - Pipeline (Step Functions, infra/statemachine/pipeline.asl.json)
Resources: {}
'@

# ---------------------------------------------------------------
# 3. Kiro (specs y steering)
# ---------------------------------------------------------------
Nuevo-Archivo ".kiro\specs\ubikt\requirements.md" "# Requisitos de UbiKT`n"
Nuevo-Archivo ".kiro\specs\ubikt\design.md"       "# Diseno de UbiKT`n"
Nuevo-Archivo ".kiro\specs\ubikt\tasks.md"        "# Tareas de UbiKT`n"
Nuevo-Archivo ".kiro\steering\proyecto.md" @'
# Contexto del proyecto
- App web UbiKT: oportunidad de negocio por zona en Villahermosa (municipio de Centro, Tabasco).
- Hackathon AWS desde Cero (Codigo Facilito). Entrega: lunes 14 de diciembre de 2026, 23:59 (CDMX).
- Backend en Python 3.12 (Lambda), ETL en AWS Glue, consultas en Athena, frontend en React + Vite.
- Solo datos publicos. Nunca subir llaves ni archivos .env.
'@

# ---------------------------------------------------------------
# 4. Documentacion
# ---------------------------------------------------------------
Nuevo-Archivo "docs\arquitectura\.gitkeep"
Nuevo-Archivo "docs\video\guion.md" @'
# Guion del video (maximo 5 minutos)
1. Problema (30 s)
2. Solucion y demo (2 min)
3. Arquitectura y servicios de AWS (1 min 30 s)
4. Limitaciones y siguientes pasos (30 s)
5. Cierre (30 s)
'@

# ---------------------------------------------------------------
# 5. Datos locales (espejo de S3; ignorados por Git)
# ---------------------------------------------------------------
foreach ($d in @("data\raw\denue", "data\raw\censo2020", "data\raw\marco_geoestadistico", "data\raw\conapo", "data\clean")) {
    Nuevo-Archivo "$d\.gitkeep"
}

# ---------------------------------------------------------------
# 6. Modulo 1: Ingesta
# ---------------------------------------------------------------
Nuevo-Archivo "ingesta\handler.py" @'
"""M1 - Ingesta: descarga los datos publicos y los guarda en s3://<bucket>/raw/."""


def lambda_handler(event, context):
    # TODO: descargar DENUE, Censo 2020 por AGEB, Marco Geoestadistico y CONAPO
    return {"status": "pendiente"}
'@
Nuevo-Archivo "ingesta\requirements.txt" "requests`n"

# ---------------------------------------------------------------
# 7. Modulo 2: ETL
# ---------------------------------------------------------------
Nuevo-Archivo "etl\glue_job.py" @'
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
'@
Nuevo-Archivo "etl\notebooks\.gitkeep"

# ---------------------------------------------------------------
# 8. Modulos 3, 4 y 5: API
# ---------------------------------------------------------------
Nuevo-Archivo "api\handler.py" @'
"""M5 - API: GET /oportunidad?giro=&ciudad="""


def lambda_handler(event, context):
    # TODO: 1) giro -> SCIAN (asistente)  2) buscar en cache  3) si no, Athena  4) responder
    return {"statusCode": 200, "body": "{}"}
'@
Nuevo-Archivo "api\analisis.py" @'
"""M3 - Motor de analisis: consulta Athena y calcula la puntuacion de oportunidad."""


def puntuacion(poblacion: float, competidores: int, ajuste: float = 1.0) -> float:
    return poblacion / (competidores + 1) * ajuste
'@
Nuevo-Archivo "api\asistente.py" @'
"""M4 - Asistente con Bedrock: giro -> codigo SCIAN y explicacion de las zonas."""


def giro_a_scian(texto: str) -> str:
    raise NotImplementedError


def explicar_zonas(zonas: list) -> str:
    raise NotImplementedError
'@
Nuevo-Archivo "api\cache.py" @'
"""M5 - Cache en DynamoDB por (giro, municipio)."""
'@
Nuevo-Archivo "api\requirements.txt" "h3`n"

# ---------------------------------------------------------------
# 9. SQL de Athena
# ---------------------------------------------------------------
Nuevo-Archivo "sql\01_crear_tablas.sql" "-- Tablas externas de Athena sobre s3://<bucket>/clean/`n"
Nuevo-Archivo "sql\02_oportunidad.sql"  "-- Puntuacion de oportunidad por hexagono para un codigo SCIAN`n"

# ---------------------------------------------------------------
# 10. Infraestructura
# ---------------------------------------------------------------
Nuevo-Archivo "infra\statemachine\pipeline.asl.json" @'
{
  "Comment": "UbiKT: ingesta -> ETL -> catalogo",
  "StartAt": "Pendiente",
  "States": {
    "Pendiente": { "Type": "Pass", "End": true }
  }
}
'@

# ---------------------------------------------------------------
# 11. Pruebas y scripts
# ---------------------------------------------------------------
Nuevo-Archivo "tests\test_analisis.py" @'
from api.analisis import puntuacion


def test_sin_competencia_es_mayor():
    assert puntuacion(1000, 0) > puntuacion(1000, 5)
'@
Nuevo-Archivo "tests\__init__.py"
Nuevo-Archivo "api\__init__.py"
Nuevo-Archivo "scripts\subir_datos.ps1" @'
# Sube los datos locales a S3. Requiere AWS CLI configurado.
param([string]$Bucket = "ubikt-datos")
aws s3 sync .\data\raw "s3://$Bucket/raw/"
'@

Write-Host ""
Write-Host "Listo. Estructura de UbiKT creada en: $Raiz" -ForegroundColor Yellow
Write-Host ""
Write-Host "Siguientes pasos:" -ForegroundColor Yellow
Write-Host "  1. cd `"$Raiz`""
Write-Host "  2. git init"
Write-Host "  3. python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements-dev.txt"
Write-Host "  4. npm create vite@latest frontend -- --template react"
Write-Host "  5. Copia .env.example como .env y llena los valores"
Write-Host ""
