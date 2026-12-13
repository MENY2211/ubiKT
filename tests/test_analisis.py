import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))

import analisis  # noqa: E402
import asistente  # noqa: E402


def fila(h3, pob, comp, im="122.0"):
    return {"h3": h3, "pob_2025": str(pob), "competidores": str(comp), "im_2020": im,
            "lat": "18.0", "lng": "-92.9"}


def test_sin_competencia_gana():
    hexes = analisis.puntuar([fila("a", 1000, 5), fila("b", 1000, 0)])
    assert hexes[0]["h3"] == "b"
    assert hexes[0]["puntuacion"] == 1.0


def test_menos_marginacion_suma():
    hexes = analisis.puntuar([fila("pobre", 1000, 0, "116.0"), fila("media", 1000, 0, "125.0")])
    assert hexes[0]["h3"] == "media"


def test_grados_de_marginacion():
    assert analisis.grado_marginacion(110) == "Muy alto"
    assert analisis.grado_marginacion(125) == "Muy bajo"
    assert analisis.grado_marginacion(None) is None


def test_codigo_invalido():
    try:
        analisis.validar_codigo("12; DROP")
        assert False
    except ValueError:
        pass


CATALOGO = [
    {"codigo_act": "465311", "nombre_act": "Comercio al por menor de artículos de papelería", "negocios": "343"},
    {"codigo_act": "722515", "nombre_act": "Cafeterías, fuentes de sodas, neverías", "negocios": "342"},
    {"codigo_act": "713943", "nombre_act": "Centros de acondicionamiento físico del sector privado", "negocios": "113"},
]


def test_sinonimos_y_acentos():
    assert asistente.buscar_candidatos("Papelería", CATALOGO)[0]["codigo_act"] == "465311"
    assert asistente.buscar_candidatos("quiero abrir un gym", CATALOGO)[0]["codigo_act"] == "713943"
    assert asistente.buscar_candidatos("cafe", CATALOGO)[0]["codigo_act"] == "722515"
    assert asistente.buscar_candidatos("xyzqq", CATALOGO) == []


import zona  # noqa: E402

CUADRO = [[[[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]], [[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]]]]


def test_punto_en_poligono_con_hueco():
    assert zona.dentro(1, 1, CUADRO)
    assert not zona.dentro(5, 5, CUADRO)      # dentro del hueco
    assert not zona.dentro(11, 1, CUADRO)
    assert zona.caja(CUADRO) == (0, 0, 10, 10)


def test_fraccion_dentro():
    lejos = [[[[0, 0], [0.001, 0], [0.001, 0.001], [0, 0.001], [0, 0]]]]
    cubre = [[[[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]]]
    assert zona.fraccion_dentro(0.5, 0.5, lejos) == 0
    assert zona.fraccion_dentro(0, 0, cubre) == 1


def test_desierto_comercial():
    hexes = analisis.puntuar([
        fila("poblada_sin", 5000, 0),     # desierto: mucha gente, ningun competidor
        fila("poblada_con", 5000, 3),     # tiene competencia
        fila("vacia_sin", 100, 0),        # sin competencia pero casi sin gente
        fila("media", 2000, 1),
    ])
    desiertos = {h["h3"] for h in hexes if h["desierto"]}
    assert desiertos == {"poblada_sin"}


def test_mediana():
    assert analisis.mediana([3, 1, 2]) == 2
    assert analisis.mediana([1, 2, 3, 4]) == 2.5
    assert analisis.mediana([]) == 0
