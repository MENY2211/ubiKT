"""M3 - Motor de analisis: consulta Athena y calcula la puntuacion de oportunidad.

La puntuacion de cada hexagono (~0.7 km2) es:

    oportunidad = poblacion_2025 / (competidores + 1) * ajuste_socioeconomico

- poblacion_2025: Censo 2020 por AGEB ajustado con la Encuesta Intercensal 2025.
- competidores: negocios del mismo codigo SCIAN dentro del hexagono (DENUE 11/2026).
- ajuste_socioeconomico: de 0.8 (mas marginacion) a 1.2 (menos marginacion), segun el
  indice de marginacion urbana 2020 de CONAPO. Sin dato, vale 1.0.

Despues se normaliza de 0 a 1 dividiendo entre el maximo de la ciudad.

Desierto comercial: zona sin ningun negocio del giro y con al menos tantos habitantes
como la zona mediana de la ciudad. Es decir, demanda probable sin oferta.
"""

import os
import re
import time

import boto3

ATHENA_DB = os.environ.get("ATHENA_DATABASE", "ubikt")
ATHENA_OUTPUT = os.environ.get("ATHENA_OUTPUT", "")
ATHENA_WORKGROUP = os.environ.get("ATHENA_WORKGROUP", "primary")

# En el IM_2020 de CONAPO un valor MAS ALTO significa MENOS marginacion.
LIMITES_GM = [(115.2, "Muy alto"), (118.6, "Alto"), (121.16, "Medio"), (123.7, "Bajo")]
IM_MIN, IM_MAX = 115.0, 126.0   # rango observado en Villahermosa (116.5 a 125.1)

_athena = None


def _cliente():
    global _athena
    if _athena is None:
        _athena = boto3.client("athena")
    return _athena


def validar_codigo(codigo: str) -> str:
    if not re.fullmatch(r"\d{6}", codigo or ""):
        raise ValueError(f"Codigo SCIAN invalido: {codigo!r}")
    return codigo


def consultar_varias(consultas: dict) -> dict:
    """Lanza varias consultas de Athena en paralelo y devuelve {nombre: [filas]}."""
    cli = _cliente()
    ids = {}
    for nombre, sql in consultas.items():
        ids[nombre] = cli.start_query_execution(
            QueryString=sql,
            QueryExecutionContext={"Database": ATHENA_DB},
            ResultConfiguration={"OutputLocation": ATHENA_OUTPUT},
            WorkGroup=ATHENA_WORKGROUP,
        )["QueryExecutionId"]

    pendientes, espera = set(ids), 0.2
    while pendientes:
        time.sleep(espera)
        espera = min(espera * 1.5, 1.0)
        for nombre in list(pendientes):
            estado = cli.get_query_execution(QueryExecutionId=ids[nombre])["QueryExecution"]["Status"]
            if estado["State"] == "SUCCEEDED":
                pendientes.discard(nombre)
            elif estado["State"] in ("FAILED", "CANCELLED"):
                raise RuntimeError(f"Athena fallo en '{nombre}': {estado.get('StateChangeReason')}")

    resultados = {}
    for nombre, qid in ids.items():
        filas, encabezado = [], None
        for pagina in cli.get_paginator("get_query_results").paginate(QueryExecutionId=qid):
            for fila in pagina["ResultSet"]["Rows"]:
                valores = [c.get("VarCharValue") for c in fila["Data"]]
                if encabezado is None:
                    encabezado = valores
                else:
                    filas.append(dict(zip(encabezado, valores)))
        resultados[nombre] = filas
    return resultados


def consultar(sql: str) -> list:
    return consultar_varias({"q": sql})["q"]


# ---------------------------------------------------------------------------
# Consultas SQL
# ---------------------------------------------------------------------------
SQL_GIROS = "SELECT codigo_act, nombre_act, negocios FROM giros"


def sql_hexagonos(codigo: str) -> str:
    codigo = validar_codigo(codigo)
    return f"""
        SELECT p.h3, p.pob_2025, p.im_2020, p.lat, p.lng,
               coalesce(c.competidores, 0) AS competidores
        FROM hex_poblacion p
        LEFT JOIN hex_competencia c ON c.h3 = p.h3 AND c.codigo_act = '{codigo}'
    """


def sql_competidores(codigo: str) -> str:
    codigo = validar_codigo(codigo)
    return f"SELECT nombre, colonia, lat, lng, h3 FROM negocios WHERE codigo_act = '{codigo}'"


# ---------------------------------------------------------------------------
# Puntuacion
# ---------------------------------------------------------------------------
def grado_marginacion(im):
    if im is None:
        return None
    for limite, nombre in LIMITES_GM:
        if im < limite:
            return nombre
    return "Muy bajo"


def ajuste_socioeconomico(im):
    if im is None:
        return 1.0
    x = min(max((im - IM_MIN) / (IM_MAX - IM_MIN), 0.0), 1.0)
    return 0.8 + 0.4 * x


def mediana(valores: list) -> float:
    v = sorted(valores)
    if not v:
        return 0
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def puntuar(filas: list) -> list:
    """Convierte las filas de Athena en hexagonos ordenados por oportunidad (mayor primero)."""
    hexes = []
    for f in filas:
        pob = float(f["pob_2025"] or 0)
        comp = int(float(f["competidores"] or 0))
        im = float(f["im_2020"]) if f.get("im_2020") not in (None, "") else None
        hexes.append({
            "h3": f["h3"],
            "lat": round(float(f["lat"]), 6),
            "lng": round(float(f["lng"]), 6),
            "poblacion": int(round(pob)),
            "competidores": comp,
            "marginacion": grado_marginacion(im),
            "_bruta": pob / (comp + 1) * ajuste_socioeconomico(im),
        })
    maximo = max((h["_bruta"] for h in hexes), default=0) or 1
    umbral = mediana([h["poblacion"] for h in hexes])
    for h in hexes:
        h["puntuacion"] = round(h.pop("_bruta") / maximo, 3)
        h["desierto"] = h["competidores"] == 0 and h["poblacion"] > 0 and h["poblacion"] >= umbral
    hexes.sort(key=lambda h: h["puntuacion"], reverse=True)
    return hexes
