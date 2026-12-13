# Guía del frontend de UbiKT

El backend ya está en línea. Esta guía es todo lo que necesitas para trabajar el mapa y publicarlo.

## 1. Accesos
- **GitHub:** acepta la invitación de colaborador a `MENY2211/ubiKT`. Haz commits con tu propia cuenta (es la evidencia de participación que pide el reglamento).
- **AWS:** acepta la invitación al proyecto **ubiKT** (región **us-east-2**, Ohio). Solo la necesitas para Amplify.

## 2. Arrancar en tu computadora
Requisitos: Git y Node.js 20 o más nuevo.

```bash
git clone https://github.com/MENY2211/ubiKT.git
cd ubiKT/frontend
npm install
npm run dev
```
Abre la dirección que imprime (normalmente http://localhost:5173). La app ya consulta la API real.

## 3. La API (backend)
URL base: `https://862rjgfbwj.execute-api.us-east-2.amazonaws.com`

| Ruta | Para qué | Ejemplo |
|---|---|---|
| `GET /oportunidad?giro=texto` | Zonas para un giro escrito libremente | `/oportunidad?giro=papelería` |
| `GET /oportunidad?codigo=SCIAN` | Lo mismo con el código exacto (para las "alternativas") | `/oportunidad?codigo=465311` |
| `GET /zona?lat=&lng=&codigo=&minutos=10` | Área a N minutos caminando (Amazon Location Service) y competidores dentro | `/zona?lat=17.9886&lng=-92.9303&codigo=465311` |
| `GET /giros?q=texto` | Sugerencias para autocompletar | `/giros?q=cafe` |
| `GET /salud` | Comprobar que responde | `/salud` |

Respuesta de `/oportunidad` (resumida):
```json
{
  "giro": {"texto": "papelería", "codigo_act": "465311", "nombre_act": "...", "metodo": "palabras_clave"},
  "alternativas": [{"codigo_act": "...", "nombre_act": "..."}],
  "hexagonos": [{"h3": "886d20c457fffff", "poblacion": 4552, "competidores": 0, "marginacion": "Bajo", "puntuacion": 1.0}],
  "top5": [{"h3": "...", "lat": 17.96, "lng": -92.95, "poblacion": 4552, "competidores": 0, "explicacion": "..."}],
  "competidores": [{"nombre": "...", "colonia": "...", "lat": 17.99, "lng": -92.93, "h3": "..."}],
  "resumen": {"total_competidores": 343, "poblacion_total": 350593, "zonas": 119},
  "fuente_explicacion": "plantilla"
}
```
- `puntuacion` va de 0 a 1 (1 = mejor zona de la ciudad para ese giro).
- `fuente_explicacion` dice si la explicación la escribió la IA (`bedrock`) o el respaldo (`plantilla`).
- La primera consulta de un giro tarda unos segundos (Athena); las siguientes son instantáneas (caché en DynamoDB).

Respuesta de `/zona`: `poligono` (GeoJSON listo para dibujar), `competidores`, `total_competidores`, `poblacion_aprox`, `minutos`.

**Datos de prueba sin internet:** `frontend/public/mock/oportunidad_*.json` tienen el mismo formato.

## 4. Cómo está hecho el código
Todo está en `frontend/src/App.jsx`:
- **Mapa base:** MapLibre GL con OpenFreeMap (gratis, sin llave). Ojo: la línea `maplibregl.setWorkerUrl(workerUrl)` es necesaria con Vite; sin ella el mapa no carga.
- **Hexágonos:** `H3HexagonLayer` de deck.gl, color por `puntuacion` (rojo = saturado, verde = oportunidad).
- **Competidores:** `ScatterplotLayer` (puntos oscuros, con nombre al pasar el mouse).
- **Zona caminable:** al hacer clic en un hexágono o en una de las 5 mejores zonas se llama a `/zona` y se dibuja el polígono azul con `GeoJsonLayer`.

Ideas para mejorarlo si hay tiempo: autocompletar con `/giros`, botón para cambiar 5/10/15 minutos, modo oscuro, mejor diseño en celular, logo.

## 5. Publicar en AWS Amplify (URL pública)
1. Consola de AWS (proyecto ubiKT, región us-east-2) → **AWS Amplify** → **Crear nueva aplicación** → **GitHub** → autoriza y elige `MENY2211/ubiKT`, rama `main`.
2. Marca que es un **monorepo** y como carpeta raíz pon `frontend`. Amplify detecta el archivo `amplify.yml` de la raíz.
3. **Guardar e implementar.** En unos minutos te da una URL como `https://main.xxxxxx.amplifyapp.com`.
4. Cada `git push` a `main` vuelve a publicar solo.

Esa URL es la que se entrega en el hackathon.
