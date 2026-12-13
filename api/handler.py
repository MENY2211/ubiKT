"""M5 - API de UbiKT (AWS Lambda detras de API Gateway HTTP API).

Rutas:
  GET /oportunidad?giro=papeleria     -> mapa de oportunidad para un giro escrito libremente
  GET /oportunidad?codigo=465311      -> lo mismo con un codigo SCIAN exacto
  GET /giros?q=cafe                   -> sugerencias de giros (para autocompletar)
  GET /zona?lat=17.99&lng=-92.93&codigo=465311&minutos=10
                                      -> area a N minutos caminando (Amazon Location Service)
                                         y competidores dentro de ella
  GET /salud                          -> comprobacion rapida
"""

import json

import analisis
import asistente
import cache
import zona

CIUDAD = "Villahermosa, Tabasco"
_catalogo = None


def catalogo() -> list:
    global _catalogo
    if _catalogo is None:
        _catalogo = cache.leer("giros")
        if _catalogo is None:
            _catalogo = analisis.consultar(analisis.SQL_GIROS)
            cache.guardar("giros", _catalogo)
    return _catalogo


def responder(codigo: int, cuerpo) -> dict:
    return {"statusCode": codigo,
            "headers": {"Content-Type": "application/json; charset=utf-8"},
            "body": json.dumps(cuerpo, ensure_ascii=False)}


def resolver_giro(texto: str, codigo: str):
    """Devuelve (giro, alternativas, metodo)."""
    cat = catalogo()
    por_codigo = {g["codigo_act"]: g for g in cat}
    if codigo:
        g = por_codigo.get(codigo)
        return (g, [], "codigo") if g else (None, [], "codigo")

    norm = asistente.normalizar(texto)
    candidatos = asistente.buscar_candidatos(texto, cat, n=12)
    if not candidatos:
        return None, [], "sin_resultados"

    guardado = cache.leer(f"texto#{norm}")
    elegido, metodo = (guardado, "cache") if guardado in por_codigo else (None, None)
    if elegido is None:
        elegido = asistente.elegir_giro_con_ia(texto, candidatos)
        metodo = "bedrock" if elegido else "palabras_clave"
        elegido = elegido or candidatos[0]["codigo_act"]
        cache.guardar(f"texto#{norm}", elegido)

    alternativas = [c for c in candidatos if c["codigo_act"] != elegido][:3]
    return por_codigo[elegido], alternativas, metodo


def oportunidad(texto: str, codigo: str) -> dict:
    giro, alternativas, metodo = resolver_giro(texto, codigo)
    if giro is None:
        return responder(404, {"error": "No encontre ese giro. Prueba con otra palabra, "
                                        "por ejemplo: papeleria, cafeteria o gimnasio."})
    cod = giro["codigo_act"]

    resultado = cache.leer(f"resultado#{cod}")
    if resultado is None:
        datos = analisis.consultar_varias({
            "hexagonos": analisis.sql_hexagonos(cod),
            "competidores": analisis.sql_competidores(cod),
        })
        hexagonos = analisis.puntuar(datos["hexagonos"])
        top5 = [dict(h) for h in hexagonos[:5]]

        textos = asistente.explicar_con_ia(giro["nombre_act"], top5)
        fuente = "bedrock" if textos else "plantilla"
        for z, t in zip(top5, textos or [asistente.explicar_con_plantilla(z) for z in top5]):
            z["explicacion"] = t

        desiertos = sorted((h for h in hexagonos if h["desierto"]),
                           key=lambda h: h["poblacion"], reverse=True)
        resultado = {
            "ciudad": CIUDAD,
            "hexagonos": [{k: h[k] for k in ("h3", "poblacion", "competidores", "marginacion",
                                              "puntuacion", "desierto")} for h in hexagonos],
            "desiertos": [{k: h[k] for k in ("h3", "lat", "lng", "poblacion", "marginacion")}
                          for h in desiertos],
            "top5": top5,
            "competidores": [{"nombre": c["nombre"], "colonia": c["colonia"],
                              "lat": float(c["lat"]), "lng": float(c["lng"]), "h3": c["h3"]}
                             for c in datos["competidores"]],
            "resumen": {"total_competidores": len(datos["competidores"]),
                        "poblacion_total": sum(h["poblacion"] for h in hexagonos),
                        "zonas": len(hexagonos),
                        "desiertos": len(desiertos),
                        "poblacion_desiertos": sum(h["poblacion"] for h in desiertos)},
            "fuente_explicacion": fuente,
        }
        cache.guardar(f"resultado#{cod}", resultado)

    return responder(200, {
        "giro": {"texto": texto or giro["nombre_act"], "codigo_act": cod,
                 "nombre_act": giro["nombre_act"], "metodo": metodo},
        "alternativas": alternativas,
        **resultado,
    })


def zona_caminable(params: dict) -> dict:
    try:
        lat, lng = float(params["lat"]), float(params["lng"])
    except (KeyError, ValueError):
        return responder(400, {"error": "Faltan 'lat' y 'lng' numericos."})
    if not (17.85 <= lat <= 18.15 and -93.10 <= lng <= -92.75):
        return responder(400, {"error": "El punto esta fuera de Villahermosa."})
    codigo = (params.get("codigo") or "").strip()
    minutos = min(max(int(float(params.get("minutos") or 10)), 1), 20)

    clave = f"zona#{codigo}#{lat:.4f}#{lng:.4f}#{minutos}"
    resultado = cache.leer(clave)
    if resultado is None:
        resultado = zona.analizar_zona(lat, lng, codigo, minutos)
        cache.guardar(clave, resultado)
    return responder(200, {"lat": lat, "lng": lng, "codigo_act": codigo, "minutos": minutos, **resultado})


def lambda_handler(event, context):
    ruta = event.get("rawPath", "/")
    params = event.get("queryStringParameters") or {}
    try:
        if ruta.endswith("/salud"):
            return responder(200, {"ok": True})
        if ruta.endswith("/giros"):
            q = (params.get("q") or "").strip()
            sugerencias = asistente.buscar_candidatos(q, catalogo(), n=8) if q else []
            return responder(200, {"giros": sugerencias})
        if ruta.endswith("/zona"):
            return zona_caminable(params)
        if ruta.endswith("/oportunidad"):
            texto = (params.get("giro") or "").strip()[:100]
            codigo = (params.get("codigo") or "").strip()
            if not texto and not codigo:
                return responder(400, {"error": "Falta el parametro 'giro' o 'codigo'."})
            return oportunidad(texto, codigo)
        return responder(404, {"error": f"Ruta no encontrada: {ruta}"})
    except ValueError as e:
        return responder(400, {"error": str(e)})
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        return responder(500, {"error": "Error interno. Intenta de nuevo en unos segundos."})
