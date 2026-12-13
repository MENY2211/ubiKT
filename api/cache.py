"""M5 - Cache en DynamoDB. Guarda resultados por giro para responder al instante."""

import json
import os
import time

import boto3

TABLA = os.environ.get("DYNAMO_TABLE", "")
VERSION = "v3"          # cambiala si cambias el formato de la respuesta
DIAS = 7

_tabla = None


def _t():
    global _tabla
    if _tabla is None and TABLA:
        _tabla = boto3.resource("dynamodb").Table(TABLA)
    return _tabla


def leer(clave: str):
    try:
        t = _t()
        if t is None:
            return None
        item = t.get_item(Key={"pk": f"{VERSION}#{clave}"}).get("Item")
        return json.loads(item["datos"]) if item else None
    except Exception as e:
        print(f"Cache no disponible (lectura): {e}")
        return None


def guardar(clave: str, datos) -> None:
    try:
        t = _t()
        if t is not None:
            t.put_item(Item={"pk": f"{VERSION}#{clave}",
                             "datos": json.dumps(datos, ensure_ascii=False),
                             "ttl": int(time.time()) + DIAS * 86400})
    except Exception as e:
        print(f"Cache no disponible (escritura): {e}")
