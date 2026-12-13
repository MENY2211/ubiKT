"""Zona caminable: area a la que se llega caminando N minutos desde un punto
(Amazon Location Service, isocronas) y competidores dentro de esa area."""

import boto3

import analisis

_rutas = None


def _cliente():
    global _rutas
    if _rutas is None:
        _rutas = boto3.client("geo-routes")
    return _rutas


def isocrona(lat: float, lng: float, minutos: int) -> list:
    """Devuelve una lista de poligonos; cada poligono es [anillo_exterior, huecos...]
    y cada anillo es [[lng, lat], ...]."""
    r = _cliente().calculate_isolines(
        Origin=[lng, lat],
        Thresholds={"Time": [minutos * 60]},
        TravelMode="Pedestrian",
        IsolineGeometryFormat="Simple",
    )
    poligonos = []
    for iso in r.get("Isolines", []):
        for g in iso.get("Geometries", []):
            if g.get("Polygon"):
                poligonos.append(g["Polygon"])
    return poligonos


def _dentro_anillo(x, y, anillo) -> bool:
    dentro = False
    j = len(anillo) - 1
    for i in range(len(anillo)):
        xi, yi = anillo[i][0], anillo[i][1]
        xj, yj = anillo[j][0], anillo[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            dentro = not dentro
        j = i
    return dentro


def dentro(lng: float, lat: float, poligonos: list) -> bool:
    for pol in poligonos:
        if pol and _dentro_anillo(lng, lat, pol[0]) and not any(
                _dentro_anillo(lng, lat, hueco) for hueco in pol[1:]):
            return True
    return False


def caja(poligonos: list):
    puntos = [p for pol in poligonos for anillo in pol for p in anillo]
    xs, ys = [p[0] for p in puntos], [p[1] for p in puntos]
    return min(xs), min(ys), max(xs), max(ys)


def analizar_zona(lat: float, lng: float, codigo: str, minutos: int) -> dict:
    codigo = analisis.validar_codigo(codigo)
    poligonos = isocrona(lat, lng, minutos)
    if not poligonos:
        return {"poligono": None, "competidores": [], "total_competidores": 0, "poblacion_aprox": 0}

    x0, y0, x1, y1 = caja(poligonos)
    datos = analisis.consultar_varias({
        "negocios": f"""SELECT nombre, colonia, lat, lng FROM negocios
                        WHERE codigo_act = '{codigo}'
                          AND lat BETWEEN {y0:.6f} AND {y1:.6f}
                          AND lng BETWEEN {x0:.6f} AND {x1:.6f}""",
        "poblacion": f"""SELECT lat, lng, pob_2025 FROM hex_poblacion
                         WHERE lat BETWEEN {y0 - 0.005:.6f} AND {y1 + 0.005:.6f}
                           AND lng BETWEEN {x0 - 0.005:.6f} AND {x1 + 0.005:.6f}""",
    })
    competidores = [
        {"nombre": n["nombre"], "colonia": n["colonia"], "lat": float(n["lat"]), "lng": float(n["lng"])}
        for n in datos["negocios"] if dentro(float(n["lng"]), float(n["lat"]), poligonos)
    ]
    # Aproximada: suma de los hexagonos cuyo centro cae dentro de la zona caminable
    poblacion = sum(float(h["pob_2025"]) for h in datos["poblacion"]
                    if dentro(float(h["lng"]), float(h["lat"]), poligonos))

    return {
        "poligono": {"type": "Feature", "properties": {"minutos": minutos, "modo": "caminando"},
                     "geometry": {"type": "MultiPolygon", "coordinates": poligonos}},
        "competidores": competidores,
        "total_competidores": len(competidores),
        "poblacion_aprox": int(round(poblacion)),
    }
