import { useRef, useState } from "react";
import { cellToLatLng } from "h3-js";
import { MapPinned, AlertCircle } from "lucide-react";
import Mapa from "./components/Mapa";
import Buscador from "./components/Buscador";
import Resultados from "./components/Resultados";
import DetalleZona from "./components/DetalleZona";
import Leyenda from "./components/Leyenda";
import { buscarOportunidad, buscarZona } from "./api";
import "./App.css";

export default function App() {
  const [datos, setDatos] = useState(null);
  const [seleccion, setSeleccion] = useState(null);
  const [zona, setZona] = useState(null);
  const [minutos, setMinutos] = useState(10);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState("");
  const peticion = useRef(0);

  async function buscar(params) {
    setCargando(true); setError(""); setZona(null); setSeleccion(null);
    try {
      setDatos(await buscarOportunidad(params));
    } catch (e) {
      setError(e.message);
      setDatos(null);
    } finally {
      setCargando(false);
    }
  }

  async function elegirZona(h3, mins = minutos, giro = datos) {
    const hex = giro.hexagonos.find((x) => x.h3 === h3);
    if (!hex) return;
    const [lat, lng] = cellToLatLng(h3);
    const id = ++peticion.current;
    setSeleccion({ h3, lat, lng, hex });
    setZona({ cargando: true });
    try {
      const j = await buscarZona({ lat, lng, codigo: giro.giro.codigo_act, minutos: mins });
      if (id === peticion.current) setZona(j);
    } catch (e) {
      if (id === peticion.current) setZona({ error: e.message });
    }
  }

  function cambiarMinutos(m) {
    setMinutos(m);
    if (seleccion) elegirZona(seleccion.h3, m);
  }

  function cerrar() {
    peticion.current++;
    setSeleccion(null);
    setZona(null);
  }

  return (
    <div className="app">
      <aside className="panel">
        <header className="marca">
          <MapPinned size={26} aria-hidden="true" />
          <div>
            <h1>UbiKT</h1>
            <p>¿Dónde conviene abrir tu negocio en Villahermosa?</p>
          </div>
        </header>

        <Buscador cargando={cargando} onBuscar={buscar} />

        {error && <p className="error" role="alert"><AlertCircle size={16} /> {error}</p>}

        {datos && (
          <>
            {seleccion && (
              <DetalleZona hex={seleccion.hex} zona={zona} minutos={minutos}
                           onMinutos={cambiarMinutos} onCerrar={cerrar} />
            )}
            <Resultados datos={datos} seleccion={seleccion} onBuscar={buscar}
                        onElegir={(h3) => elegirZona(h3)} />
            <Leyenda />
          </>
        )}

        <p className="fuente">
          Datos: INEGI (DENUE 11/2026, Censo 2020, Intercensal 2025) y CONAPO.
          La puntuación es una estimación y no sustituye un estudio de mercado.
        </p>
      </aside>
      <Mapa datos={datos} zona={zona} seleccion={seleccion} onHexagono={(h3) => datos && elegirZona(h3)} />
    </div>
  );
}
