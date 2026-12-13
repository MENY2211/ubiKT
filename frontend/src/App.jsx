import { useEffect, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
import { MapboxOverlay } from "@deck.gl/mapbox";
import { H3HexagonLayer } from "@deck.gl/geo-layers";
import { GeoJsonLayer, ScatterplotLayer } from "@deck.gl/layers";
import { cellToLatLng } from "h3-js";
import "./App.css";

maplibregl.setWorkerUrl(workerUrl); // necesario con Vite para que el mapa cargue sus "workers"

// URL de la API (backend en AWS). Se puede cambiar con VITE_API_URL en un archivo .env
const API = import.meta.env.VITE_API_URL || "https://862rjgfbwj.execute-api.us-east-2.amazonaws.com";
const MAPA_BASE = "https://tiles.openfreemap.org/styles/positron"; // gratuito, sin llave
const CENTRO = { longitude: -92.93, latitude: 17.99, zoom: 11.5 };
const EJEMPLOS = ["papelería", "cafetería", "gimnasio", "farmacia", "taquería"];

// Puntuacion 0..1 -> color (rojo = saturado, verde = oportunidad)
function color(p) {
  const r = p < 0.5 ? 220 : Math.round(220 - (p - 0.5) * 2 * 180);
  const g = p < 0.5 ? Math.round(60 + p * 2 * 160) : 200;
  return [r, g, 70, 150];
}

export default function App() {
  const contenedor = useRef(null);
  const mapa = useRef(null);
  const capas = useRef(null);

  const [texto, setTexto] = useState("");
  const [datos, setDatos] = useState(null);
  const [zona, setZona] = useState(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState("");

  // Crear el mapa una sola vez
  useEffect(() => {
    mapa.current = new maplibregl.Map({
      container: contenedor.current,
      style: MAPA_BASE,
      center: [CENTRO.longitude, CENTRO.latitude],
      zoom: CENTRO.zoom,
    });
    mapa.current.addControl(new maplibregl.NavigationControl(), "top-right");
    capas.current = new MapboxOverlay({ interleaved: false, layers: [] });
    mapa.current.addControl(capas.current);
    return () => mapa.current.remove();
  }, []);

  // Redibujar capas cuando cambian los datos
  useEffect(() => {
    if (!capas.current) return;
    const layers = [];
    if (datos) {
      layers.push(new H3HexagonLayer({
        id: "hexagonos",
        data: datos.hexagonos,
        getHexagon: (d) => d.h3,
        extruded: false,
        getFillColor: (d) => color(d.puntuacion),
        getLineColor: [255, 255, 255, 200],
        lineWidthMinPixels: 1,
        pickable: true,
        onClick: ({ object }) => object && verZona(...cellToLatLng(object.h3)),
      }));
      layers.push(new ScatterplotLayer({
        id: "competidores",
        data: datos.competidores,
        getPosition: (d) => [d.lng, d.lat],
        getRadius: 25,
        radiusMinPixels: 2,
        getFillColor: [40, 40, 60, 200],
        pickable: true,
      }));
    }
    if (zona?.poligono) {
      layers.push(new GeoJsonLayer({
        id: "zona",
        data: zona.poligono,
        getFillColor: [30, 120, 255, 50],
        getLineColor: [30, 120, 255, 255],
        lineWidthMinPixels: 2,
      }));
    }
    capas.current.setProps({
      layers,
      getTooltip: ({ object, layer }) => {
        if (!object) return null;
        if (layer.id === "competidores") return `${object.nombre}\n${object.colonia || ""}`;
        if (layer.id === "hexagonos")
          return `${object.poblacion.toLocaleString("es-MX")} habitantes\n` +
                 `${object.competidores} competidores\n` +
                 `Marginación: ${object.marginacion || "sin dato"}\n` +
                 `Oportunidad: ${Math.round(object.puntuacion * 100)} / 100`;
        return null;
      },
    });
  }, [datos, zona]);

  async function buscar(params) {
    setCargando(true); setError(""); setZona(null);
    try {
      const r = await fetch(`${API}/oportunidad?${new URLSearchParams(params)}`);
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || "No se pudo consultar");
      setDatos(j);
      mapa.current.flyTo({ center: [CENTRO.longitude, CENTRO.latitude], zoom: CENTRO.zoom });
    } catch (e) {
      setError(e instanceof TypeError ? "No pude conectar con el servidor. Revisa tu internet e intenta de nuevo." : e.message);
      setDatos(null);
    } finally {
      setCargando(false);
    }
  }

  async function verZona(lat, lng) {
    if (!datos) return;
    setZona({ cargando: true });
    mapa.current.flyTo({ center: [lng, lat], zoom: 14 });
    try {
      const p = new URLSearchParams({ lat, lng, codigo: datos.giro.codigo_act, minutos: 10 });
      const r = await fetch(`${API}/zona?${p}`);
      const j = await r.json();
      if (!r.ok) throw new Error(j.error);
      setZona(j);
    } catch (e) {
      setZona({ error: e.message || "No se pudo calcular la zona" });
    }
  }

  return (
    <div className="app">
      <aside className="panel">
        <h1>UbiKT</h1>
        <p className="sub">¿Dónde conviene abrir tu negocio en Villahermosa?</p>

        <form onSubmit={(e) => { e.preventDefault(); if (texto.trim()) buscar({ giro: texto.trim() }); }}>
          <label htmlFor="giro">¿Qué negocio quieres abrir?</label>
          <div className="fila">
            <input id="giro" value={texto} onChange={(e) => setTexto(e.target.value)}
                   placeholder="Ej. papelería, cafetería, gimnasio" />
            <button disabled={cargando}>{cargando ? "Buscando…" : "Buscar"}</button>
          </div>
        </form>
        <div className="chips">
          {EJEMPLOS.map((e) => (
            <button key={e} className="chip" onClick={() => { setTexto(e); buscar({ giro: e }); }}>{e}</button>
          ))}
        </div>

        {error && <p className="error" role="alert">{error}</p>}

        {datos && (
          <>
            <h2>{datos.giro.nombre_act}</h2>
            <p className="meta">
              {datos.resumen.total_competidores.toLocaleString("es-MX")} negocios de este giro en la ciudad ·
              {" "}{datos.resumen.zonas} zonas analizadas
            </p>
            {datos.alternativas?.length > 0 && (
              <p className="meta">¿Buscabas otra cosa?{" "}
                {datos.alternativas.map((a) => (
                  <button key={a.codigo_act} className="link" onClick={() => buscar({ codigo: a.codigo_act })}>
                    {a.nombre_act}
                  </button>
                ))}
              </p>
            )}

            <h3>Las 5 mejores zonas</h3>
            <ol className="top">
              {datos.top5.map((z) => (
                <li key={z.h3} onClick={() => verZona(z.lat, z.lng)}>
                  <strong>{z.poblacion.toLocaleString("es-MX")} habitantes · {z.competidores} competidores</strong>
                  <span>{z.explicacion}</span>
                  <em>Ver zona a 10 min caminando →</em>
                </li>
              ))}
            </ol>
          </>
        )}

        {zona && (
          <div className="zona" aria-live="polite">
            {zona.cargando && <p>Calculando la zona caminable…</p>}
            {zona.error && <p className="error">{zona.error}</p>}
            {zona.poligono && (
              <p>Caminando <strong>{zona.minutos} minutos</strong> llegas a un área con
                {" "}<strong>~{zona.poblacion_aprox.toLocaleString("es-MX")} habitantes</strong> y
                {" "}<strong>{zona.total_competidores} competidores</strong>.</p>
            )}
          </div>
        )}

        <div className="leyenda">
          <span><i style={{ background: "rgb(40,200,70)" }} /> Más oportunidad</span>
          <span><i style={{ background: "rgb(220,60,70)" }} /> Más saturado</span>
          <span><i style={{ background: "rgb(40,40,60)" }} /> Competidor</span>
        </div>
        <p className="fuente">Datos: INEGI (DENUE 11/2026, Censo 2020, Intercensal 2025) y CONAPO.</p>
      </aside>
      <div ref={contenedor} className="mapa" />
    </div>
  );
}
