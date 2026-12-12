"""M2 - ETL de UbiKT (AWS Glue Python Shell o local).

Alcance del MVP: ciudad de Villahermosa (localidad 0001, municipio 004 Centro, Tabasco).

Pasos:
1. Leer los datos crudos (carpeta local o s3://<bucket>/raw/).
2. Censo 2020: poblacion por AGEB urbana de Villahermosa.
3. Ajustar la poblacion a 2025 con la Encuesta Intercensal 2025.
4. Unir el indice de marginacion urbana 2020 (CONAPO) por AGEB.
5. Repartir la poblacion de cada AGEB en hexagonos H3 segun su area.
6. Ubicar los negocios del DENUE 11/2026 en los mismos hexagonos.
7. Escribir Parquet (carpeta local o s3://<bucket>/clean/).

Uso local, desde la raiz del proyecto:
    python etl/glue_job.py
Uso en Glue (parametros del job):
    --ENTRADA s3://ubikt-datos/raw/  --SALIDA s3://ubikt-datos/clean/
    --additional-python-modules geopandas,pyogrio,h3,pyarrow
"""

import os
import sys
import tempfile

import geopandas as gpd
import h3
import pandas as pd

# ---------------------------------------------------------------------------
# Parametros
# ---------------------------------------------------------------------------
CVE_ENT, CVE_MUN, CVE_LOC = "27", "004", "0001"   # Tabasco, Centro, Villahermosa

# Poblacion total en viviendas particulares habitadas, municipio 004 Centro, Tabasco.
# Fuente: INEGI, Encuesta Intercensal 2025, tabulado predefinido "Poblacion", hoja 02
# (docs/eic2025_poblacion_27.xlsx). Estimador puntual; coeficiente de variacion 10.1 %,
# intervalo de confianza: 587,237 a 822,317.
POB_CENTRO_2025 = 704_777

# Hexagonos: la app trabaja en resolucion 8 (~0.74 km2). La poblacion se reparte
# usando celdas de resolucion 10 (~0.015 km2) para respetar la forma de cada AGEB.
RES_APP = 8
RES_REPARTO = 10

# Rutas relativas dentro de la carpeta de entrada (igual en local y en S3)
ARCH = {
    "censo": "censo2020/ageb_mza_urbana_27_cpv2020/conjunto_de_datos/"
             "conjunto_de_datos_ageb_urbana_27_cpv2020.csv",
    "ageb_shp": "marco_geoestadistico/conjunto_de_datos/27a",   # + .shp .shx .dbf .prj .cpg
    "conapo": "conapo/imu_2020.csv",
    "denue": "denue/conjunto_de_datos/denue_inegi_27_.csv",
}


# ---------------------------------------------------------------------------
# Entrada y salida (local o S3)
# ---------------------------------------------------------------------------
def leer_argumento(nombre, defecto):
    bandera = f"--{nombre}"
    if bandera in sys.argv:
        return sys.argv[sys.argv.index(bandera) + 1]
    return defecto


def preparar_entrada(entrada):
    """Si la entrada es S3, descarga los archivos a /tmp y devuelve esa carpeta."""
    if not entrada.startswith("s3://"):
        return entrada
    import boto3

    s3 = boto3.client("s3")
    bucket, prefijo = entrada[5:].split("/", 1)
    destino = tempfile.mkdtemp()
    rutas = [ARCH["censo"], ARCH["conapo"], ARCH["denue"]]
    rutas += [ARCH["ageb_shp"] + ext for ext in (".shp", ".shx", ".dbf", ".prj", ".cpg")]
    for r in rutas:
        local = os.path.join(destino, r)
        os.makedirs(os.path.dirname(local), exist_ok=True)
        s3.download_file(bucket, prefijo.rstrip("/") + "/" + r, local)
    return destino


def escribir(df, salida, nombre):
    if salida.startswith("s3://"):
        import boto3

        tmp = os.path.join(tempfile.mkdtemp(), f"{nombre}.parquet")
        df.to_parquet(tmp, index=False)
        bucket, prefijo = salida[5:].split("/", 1)
        clave = f"{prefijo.rstrip('/')}/{nombre}/{nombre}.parquet"
        boto3.client("s3").upload_file(tmp, bucket, clave)
    else:
        carpeta = os.path.join(salida, nombre)
        os.makedirs(carpeta, exist_ok=True)
        df.to_parquet(os.path.join(carpeta, f"{nombre}.parquet"), index=False)
    print(f"  -> {nombre}: {len(df):,} filas")


# ---------------------------------------------------------------------------
# Pasos del ETL
# ---------------------------------------------------------------------------
def cargar_agebs(base):
    """Poblacion 2020 por AGEB de Villahermosa, ajustada a 2025."""
    censo = pd.read_csv(os.path.join(base, ARCH["censo"]), dtype=str, encoding="utf-8-sig")
    censo = censo[censo.ENTIDAD == CVE_ENT]

    # Total municipal 2020 (fila con LOC = 0000 y AGEB = 0000): base del ajuste a 2025
    fila_mun = censo[(censo.MUN == CVE_MUN) & (censo.LOC == "0000") & (censo.AGEB == "0000")]
    pob_mun_2020 = int(fila_mun.POBTOT.iloc[0])
    factor = POB_CENTRO_2025 / pob_mun_2020
    print(f"Poblacion Centro 2020: {pob_mun_2020:,} | 2025: {POB_CENTRO_2025:,} | factor {factor:.4f}")

    # Filas de total por AGEB: MZA = 000 y AGEB distinta de 0000
    ageb = censo[(censo.MUN == CVE_MUN) & (censo.LOC == CVE_LOC)
                 & (censo.MZA == "000") & (censo.AGEB != "0000")].copy()
    ageb["CVEGEO"] = ageb.ENTIDAD + ageb.MUN + ageb.LOC + ageb.AGEB
    ageb["pob_2020"] = pd.to_numeric(ageb.POBTOT, errors="coerce").fillna(0)
    ageb["pob_2025"] = ageb.pob_2020 * factor
    return ageb[["CVEGEO", "pob_2020", "pob_2025"]]


def unir_marginacion(ageb, base):
    imu = pd.read_csv(os.path.join(base, ARCH["conapo"]), dtype={"CVE_AGEB": str})
    imu = imu[["CVE_AGEB", "IM_2020", "GM_2020", "IMN_2020"]].rename(columns={"CVE_AGEB": "CVEGEO"})
    ageb = ageb.merge(imu, on="CVEGEO", how="left")
    print(f"AGEB con indice de marginacion: {ageb.IM_2020.notna().sum()} de {len(ageb)}")
    return ageb


def unir_poligonos(ageb, base):
    shp = gpd.read_file(os.path.join(base, ARCH["ageb_shp"] + ".shp"))
    shp = shp[(shp.CVE_MUN == CVE_MUN) & (shp.CVE_LOC == CVE_LOC)][["CVEGEO", "geometry"]]
    geo = shp.merge(ageb, on="CVEGEO", how="inner").to_crs(4326)
    print(f"AGEB con poligono: {len(geo)} de {len(ageb)}")
    return geo


def poblacion_a_hexagonos(geo):
    """Reparte la poblacion de cada AGEB entre las celdas finas que cubre y suma por hexagono."""
    filas = []
    for _, r in geo.iterrows():
        celdas = []
        partes = getattr(r.geometry, "geoms", [r.geometry])
        for parte in partes:
            celdas += h3.geo_to_cells(parte.__geo_interface__, RES_REPARTO)
        if not celdas:  # AGEB muy pequena: usar su punto representativo
            p = r.geometry.representative_point()
            celdas = [h3.latlng_to_cell(p.y, p.x, RES_REPARTO)]
        peso = 1 / len(celdas)
        for c in celdas:
            filas.append((h3.cell_to_parent(c, RES_APP), r.pob_2020 * peso,
                          r.pob_2025 * peso, r.IM_2020, r.CVEGEO))
    df = pd.DataFrame(filas, columns=["h3", "pob_2020", "pob_2025", "im_2020", "cvegeo"])

    # Marginacion por hexagono: promedio ponderado por poblacion (solo AGEB con indice).
    # En el IM_2020 de CONAPO un valor MAS ALTO significa MENOS marginacion:
    # muy alto < 115.2 | alto < 118.6 | medio < 121.2 | bajo < 123.7 | muy bajo >= 123.7
    con_im = df.dropna(subset=["im_2020"]).copy()
    con_im["im_x_pob"] = con_im.im_2020 * con_im.pob_2025
    im = con_im.groupby("h3").agg(im_x_pob=("im_x_pob", "sum"), pob_im=("pob_2025", "sum"))
    im["im_2020"] = im.im_x_pob / im.pob_im

    hexes = df.groupby("h3").agg(pob_2020=("pob_2020", "sum"), pob_2025=("pob_2025", "sum"),
                                 agebs=("cvegeo", "nunique"))
    hexes = hexes.join(im[["im_2020"]]).reset_index()
    hexes["lat"], hexes["lng"] = zip(*hexes.h3.map(h3.cell_to_latlng))
    hexes["pob_2020"] = hexes.pob_2020.round(1)
    hexes["pob_2025"] = hexes.pob_2025.round(1)
    return hexes


def cargar_negocios(base, hex_validos):
    denue = pd.read_csv(os.path.join(base, ARCH["denue"]), dtype=str, encoding="latin-1")
    denue = denue.apply(lambda s: s.str.strip())
    denue = denue[(denue.CVE_ENT == CVE_ENT) & (denue.CVE_MUN == CVE_MUN)].copy()
    denue["lat"] = denue.LATITUD.astype(float)
    denue["lng"] = denue.LONGITUD.astype(float)
    denue["h3"] = [h3.latlng_to_cell(a, o, RES_APP) for a, o in zip(denue.lat, denue.lng)]
    # Se conservan los negocios que caen en algun hexagono de la ciudad, aunque su
    # localidad oficial sea otra: un competidor a 200 m cuenta igual.
    denue = denue[denue.h3.isin(hex_validos)]
    negocios = denue.rename(columns={"NOM_ESTAB": "nombre", "CODIGO_ACT": "codigo_act",
                                     "NOMBRE_ACT": "nombre_act", "PER_OCU": "per_ocu",
                                     "NOMB_ASENT": "colonia"})
    return negocios[["h3", "codigo_act", "nombre_act", "nombre", "per_ocu", "colonia", "lat", "lng"]]


# ---------------------------------------------------------------------------
def main():
    entrada = leer_argumento("ENTRADA", os.path.join("data", "raw"))
    salida = leer_argumento("SALIDA", os.path.join("data", "clean"))
    base = preparar_entrada(entrada)

    print("1/4 AGEB, poblacion y marginacion")
    ageb = unir_marginacion(cargar_agebs(base), base)
    geo = unir_poligonos(ageb, base)

    print("2/4 Poblacion a hexagonos")
    hexes = poblacion_a_hexagonos(geo)
    print(f"Hexagonos: {len(hexes)} | poblacion 2025 repartida: {hexes.pob_2025.sum():,.0f}")

    print("3/4 Negocios del DENUE")
    negocios = cargar_negocios(base, set(hexes.h3))
    competencia = (negocios.groupby(["h3", "codigo_act"]).size()
                   .rename("competidores").reset_index())
    giros = (negocios.groupby(["codigo_act", "nombre_act"]).size()
             .rename("negocios").reset_index().sort_values("negocios", ascending=False))
    print(f"Negocios en la ciudad: {len(negocios):,} | giros distintos: {len(giros)}")

    print("4/4 Escribiendo Parquet")
    escribir(hexes, salida, "hex_poblacion")         # h3, pob_2020, pob_2025, agebs, im_2020, lat, lng
    escribir(competencia, salida, "hex_competencia")  # h3, codigo_act, competidores
    escribir(negocios, salida, "negocios")            # cada negocio con su h3 y coordenadas
    escribir(giros, salida, "giros")                  # catalogo SCIAN presente en la ciudad
    print("Listo.")


if __name__ == "__main__":
    main()
