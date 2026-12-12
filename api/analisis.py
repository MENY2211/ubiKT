"""M3 - Motor de analisis: consulta Athena y calcula la puntuacion de oportunidad."""


def puntuacion(poblacion: float, competidores: int, ajuste: float = 1.0) -> float:
    return poblacion / (competidores + 1) * ajuste