import { useEffect, useRef } from "react";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
import { MapboxOverlay } from "@deck.gl/mapbox";
import { H3HexagonLayer } from "@deck.gl/geo-layers";
import { GeoJsonLayer, ScatterplotLayer } from "@deck.gl/layers";
import { cellToLatLng } from "h3-js";
import { colorPuntuacion, fmt, COLOR_DESIERTO } from "../utils";

maplibregl.setWorkerUrl(workerUrl);

const MAPA_BASE = "https://tiles.openfreemap.org/styles/positron";
const VISTA = { centro: [-92.93, 17.99], zoom: 11.5 };

export default function Mapa({ datos, zona, seleccion, onHexagono }) {
  const contenedor = useRef(null);
  const mapa = useRef(null);
  const capas = useRef(null);
  const alClic = useRef(onHexagono);
  useEffect(() => { alClic.current = onHexagono; });

  useEffect(() => {
    mapa.current = new maplibregl.Map({
      container: contenedor.current, style: MAPA_BASE, center: VISTA.centro, zoom: VISTA.zoom,
    });
    mapa.current.addControl(new maplibregl.NavigationControl(), "top-right");
    capas.current = new MapboxOverlay({ interleaved: false, layers: [] });
    mapa.current.addControl(capas.current);
    return () => mapa.current.remove();
  }, []);

  useEffect(() => {
    if (datos) mapa.current.flyTo({ center: VISTA.centro, zoom: VISTA.zoom });
  }, [datos]);

  useEffect(() => {
    if (seleccion) {
      const [lat, lng] = cellToLatLng(seleccion.h3);
      mapa.current.flyTo({ center: [lng, lat], zoom: 14 });
    }
  }, [seleccion]);

  useEffect(() => {
    const layers = [];
    if (datos) {
      layers.push(new H3HexagonLayer({
        id: "hexagonos",
        data: datos.hexagonos,
        getHexagon: (d) => d.h3,
        extruded: false,
        getFillColor: (d) => colorPuntuacion(d.puntuacion),
        getLineColor: (d) => (d.h3 === seleccion?.h3 ? [17, 24, 39, 255]
          : d.desierto ? COLOR_DESIERTO : [255, 255, 255, 200]),
        getLineWidth: (d) => (d.h3 === seleccion?.h3 ? 3 : d.desierto ? 2.5 : 1),
        lineWidthUnits: "pixels",
        pickable: true,
        updateTriggers: { getLineColor: seleccion?.h3, getLineWidth: seleccion?.h3 },
        onClick: ({ object }) => object && alClic.current(object.h3),
      }));
      layers.push(new ScatterplotLayer({
        id: "competidores",
        data: datos.competidores,
        getPosition: (d) => [d.lng, d.lat],
        getRadius: 25,
        radiusMinPixels: 3,
        getFillColor: [31, 41, 55, 220],
        pickable: true,
      }));
    }
    if (zona?.poligono) {
      layers.push(new GeoJsonLayer({
        id: "zona",
        data: zona.poligono,
        getFillColor: [37, 99, 235, 40],
        getLineColor: [37, 99, 235, 255],
        lineWidthMinPixels: 2,
      }));
      // Competidores dentro de la zona caminable: resaltados con un aro azul
      layers.push(new ScatterplotLayer({
        id: "competidores-zona",
        data: zona.competidores || [],
        getPosition: (d) => [d.lng, d.lat],
        getRadius: 30,
        radiusMinPixels: 6,
        stroked: true,
        getFillColor: [31, 41, 55, 255],
        getLineColor: [37, 99, 235, 255],
        lineWidthMinPixels: 2,
        pickable: true,
      }));
    }
    capas.current.setProps({
      layers,
      getTooltip: ({ object, layer }) => {
        if (!object) return null;
        if (layer.id.startsWith("competidores")) return `${object.nombre}\n${object.colonia || ""}`;
        if (layer.id === "hexagonos")
          return `${fmt(object.poblacion)} habitantes\n${object.competidores} competidores\n` +
                 `Marginación: ${object.marginacion || "sin dato"}\n` +
                 `Oportunidad: ${Math.round(object.puntuacion * 100)} / 100` +
                 (object.desierto ? "\nDesierto comercial: mucha gente y ningún competidor" : "");
        return null;
      },
    });
  }, [datos, zona, seleccion]);

  return <div ref={contenedor} className="mapa" />;
}
