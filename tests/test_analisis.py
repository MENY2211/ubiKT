from api.analisis import puntuacion


def test_sin_competencia_es_mayor():
    assert puntuacion(1000, 0) > puntuacion(1000, 5)