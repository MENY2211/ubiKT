-- Tablas de Athena para UbiKT (region us-east-2)
CREATE DATABASE IF NOT EXISTS ubikt;

CREATE EXTERNAL TABLE IF NOT EXISTS ubikt.hex_poblacion (
  h3 string, pob_2020 double, pob_2025 double, agebs bigint,
  im_2020 double, lat double, lng double)
STORED AS PARQUET
LOCATION 's3://ubikt-datos-062270568164/clean/hex_poblacion/';

CREATE EXTERNAL TABLE IF NOT EXISTS ubikt.hex_competencia (
  h3 string, codigo_act string, competidores bigint)
STORED AS PARQUET
LOCATION 's3://ubikt-datos-062270568164/clean/hex_competencia/';

CREATE EXTERNAL TABLE IF NOT EXISTS ubikt.negocios (
  h3 string, codigo_act string, nombre_act string, nombre string,
  per_ocu string, colonia string, lat double, lng double)
STORED AS PARQUET
LOCATION 's3://ubikt-datos-062270568164/clean/negocios/';

CREATE EXTERNAL TABLE IF NOT EXISTS ubikt.giros (
  codigo_act string, nombre_act string, negocios bigint)
STORED AS PARQUET
LOCATION 's3://ubikt-datos-062270568164/clean/giros/';