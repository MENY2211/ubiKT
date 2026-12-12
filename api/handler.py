"""M5 - API: GET /oportunidad?giro=&ciudad="""


def lambda_handler(event, context):
    # TODO: 1) giro -> SCIAN (asistente)  2) buscar en cache  3) si no, Athena  4) responder
    return {"statusCode": 200, "body": "{}"}