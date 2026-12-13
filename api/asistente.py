"""M4 - Asistente: entiende el giro que escribe el usuario y explica las mejores zonas.

Funciona en dos niveles:
1. Sin IA (siempre disponible): busqueda por palabras clave y sinonimos sobre el
   catalogo real de giros SCIAN de Villahermosa, y explicaciones con plantilla.
2. Con Amazon Bedrock (si BEDROCK_MODEL_ID esta configurado y hay cuota): el modelo
   elige el giro entre los candidatos y redacta las explicaciones.
Si Bedrock falla por cualquier motivo, se usa el nivel 1. La app nunca se rompe.
"""

import json
import math
import os
import re
import unicodedata

import boto3
from botocore.config import Config

MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "").strip()

# Palabras comunes -> codigo SCIAN 2018 (verificados contra el DENUE de Villahermosa)
SINONIMOS = {
    "papeleria": "465311", "papelerias": "465311",
    "cafeteria": "722515", "cafe": "722515", "neveria": "722515",
    "gimnasio": "713943", "gym": "713943", "crossfit": "713943",
    "estetica": "812110", "salon de belleza": "812110", "peluqueria": "812110",
    "barberia": "812110", "unas": "812110",
    "farmacia": "464111", "botica": "464111",
    "abarrotes": "461110", "tiendita": "461110", "miscelanea": "461110", "tienda": "461110",
    "minisuper": "462112",
    "taqueria": "722514", "tacos": "722514", "tortas": "722514",
    "antojitos": "722513", "tamales": "722513", "garnachas": "722513", "quesadillas": "722513", "empanadas": "722513",
    "pizzeria": "722517", "pizza": "722517", "hamburguesas": "722517", "pollo rostizado": "722517",
    "comida corrida": "722511", "cocina economica": "722511", "fonda": "722511",
    "mariscos": "722512", "marisqueria": "722512",
    "ferreteria": "467111", "tlapaleria": "467111",
    "lavanderia": "812210", "tintoreria": "812210",
    "veterinaria": "541941", "veterinario": "541941",
    "dentista": "621211", "consultorio dental": "621211",
    "consultorio": "621111", "medico": "621111",
    "panaderia": "311812", "pan": "311812",
    "tortilleria": "311830", "tortillas": "311830",
    "ropa": "463211", "boutique": "463211",
    "zapateria": "463310", "zapatos": "463310",
    "carniceria": "461121", "polleria": "461122",
    "fruteria": "461130", "verduleria": "461130",
    "taller mecanico": "811111", "mecanico": "811111",
    "refaccionaria": "468211", "autolavado": "811192", "car wash": "811192",
    "optica": "464121", "lentes": "464121",
    "regalos": "465912", "dulceria": "461160",
    "celulares": "466212", "telefonos": "466212",
    "floreria": "466312", "flores": "466312",
    "imprenta": "323119", "cerrajeria": "811491",
    "bar": "722412", "cantina": "722412",
    "deposito": "461212", "cerveza": "461212",
    "perfumeria": "465111", "cosmeticos": "465111",
    "joyeria": "465112", "bisuteria": "463215",
    "mascotas": "465911", "estetica canina": "465911", "estetica para perros": "465911", "tienda de mascotas": "465911",
    "paleteria": "461170", "helados": "461170",
    "juguetes": "465212", "jugueteria": "465212",
    "libreria": "465312", "libros": "465312",
    "ciber": "561432", "cibercafe": "561432",
    "fotografia": "541920", "despacho contable": "541211", "contador": "541211",
    "abogado": "541110", "inmobiliaria": "531210",
    "renta de mesas y sillas": "532282", "salon de fiestas": "531113",
    "guarderia": "624411", "pintura": "467113", "muebleria": "466111",
}

PALABRAS_VACIAS = {"de", "la", "el", "los", "las", "un", "una", "y", "en", "para", "con", "por",
                   "al", "del", "quiero", "poner", "abrir", "negocio", "mi", "me", "gustaria",
                   "comercio", "menor", "servicio", "servicios", "sector", "privado", "otros",
                   "venta", "vender", "vendo", "local", "negocios", "tienda", "casa"}


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", (texto or "").lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", texto).strip()


def _raiz(palabra: str) -> str:
    return palabra[:5]


def _tokens(texto: str) -> set:
    return {_raiz(p) for p in normalizar(texto).split() if p not in PALABRAS_VACIAS and len(p) > 2}


def buscar_candidatos(texto: str, catalogo: list, n: int = 8) -> list:
    """Ordena el catalogo [{codigo_act, nombre_act, negocios}] segun su parecido con el texto."""
    norm = normalizar(texto)
    por_codigo = {g["codigo_act"]: g for g in catalogo}
    puntos = {}

    # 1) Sinonimos: frase completa o palabra
    for clave, codigo in SINONIMOS.items():
        if codigo in por_codigo and re.search(rf"\b{re.escape(clave)}\b", norm):
            puntos[codigo] = puntos.get(codigo, 0) + 10 + len(clave) / 10

    # 2) Palabras en comun con el nombre oficial del giro
    buscadas = _tokens(texto)
    if buscadas:
        for g in catalogo:
            comunes = len(buscadas & _tokens(g["nombre_act"]))
            if comunes:
                p = comunes / len(buscadas) * 5
                if g["codigo_act"].startswith(("43", "31", "32", "33")):   # mayoreo / fabricacion
                    p *= 0.5
                p += math.log10(int(g["negocios"]) + 1) * 0.2               # desempate: giros comunes
                puntos[g["codigo_act"]] = puntos.get(g["codigo_act"], 0) + p

    orden = sorted(puntos, key=puntos.get, reverse=True)[:n]
    return [por_codigo[c] for c in orden]


# ---------------------------------------------------------------------------
# Bedrock (opcional)
# ---------------------------------------------------------------------------
_bedrock = None


def _cliente():
    global _bedrock
    if _bedrock is None:
        _bedrock = boto3.client("bedrock-runtime", config=Config(
            retries={"max_attempts": 1}, read_timeout=12, connect_timeout=3))
    return _bedrock


def _preguntar(prompt: str, max_tokens: int = 600):
    if not MODEL_ID:
        return None
    try:
        r = _cliente().converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": max_tokens, "temperature": 0},
        )
        texto = r["output"]["message"]["content"][0]["text"]
        inicio, fin = texto.find("{"), texto.rfind("}")
        return json.loads(texto[inicio:fin + 1]) if inicio >= 0 else None
    except Exception as e:  # cuota, permisos, red, JSON invalido: se usa el respaldo
        print(f"Bedrock no disponible: {type(e).__name__}: {e}")
        return None


def elegir_giro_con_ia(texto: str, candidatos: list):
    if not candidatos:
        return None
    lista = "\n".join(f"{c['codigo_act']}: {c['nombre_act']}" for c in candidatos)
    prompt = (
        "Un emprendedor de Villahermosa, Tabasco, quiere abrir este negocio: "
        f"\"{texto}\".\n\nElige el giro SCIAN que mejor le corresponde de esta lista "
        f"(solo de la lista):\n{lista}\n\n"
        'Responde unicamente con JSON: {"codigo_act": "######"}'
    )
    r = _preguntar(prompt, 50)
    codigo = (r or {}).get("codigo_act")
    return codigo if codigo in {c["codigo_act"] for c in candidatos} else None


def explicar_con_ia(nombre_giro: str, zonas: list):
    datos = [{"zona": i + 1, "habitantes": z["poblacion"], "competidores": z["competidores"],
              "marginacion": z["marginacion"] or "sin dato"} for i, z in enumerate(zonas)]
    prompt = (
        f"Eres un asesor de negocios. Un emprendedor quiere abrir: {nombre_giro}, en Villahermosa.\n"
        "Para cada zona (hexagono de unos 0.7 km2) tienes estos datos reales:\n"
        f"{json.dumps(datos, ensure_ascii=False)}\n\n"
        "Escribe para cada zona una recomendacion en espanol, clara y concreta, de maximo 35 palabras, "
        "usando SOLO esos numeros (no inventes otros datos). Explica por que conviene y que verificar "
        "en persona.\n"
        'Responde unicamente con JSON: {"explicaciones": ["...", "...", ...]}'
    )
    r = _preguntar(prompt, 900)
    textos = (r or {}).get("explicaciones")
    if isinstance(textos, list) and len(textos) == len(zonas) and all(isinstance(t, str) for t in textos):
        return textos
    return None


def explicar_con_plantilla(zona: dict) -> str:
    comp = zona["competidores"]
    competencia = ("ningun negocio del mismo giro" if comp == 0
                   else "1 negocio del mismo giro" if comp == 1
                   else f"{comp} negocios del mismo giro")
    texto = f"Zona con {zona['poblacion']:,} habitantes y {competencia} registrado en el DENUE."
    if zona.get("marginacion"):
        texto += f" Nivel de marginacion: {zona['marginacion'].lower()}."
    return texto + " Visita la zona para confirmar el flujo de personas y la renta de locales."
