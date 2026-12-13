import { useEffect, useRef, useState } from "react";
import { Search, Loader2 } from "lucide-react";
import { sugerirGiros } from "../api";

const EJEMPLOS = ["papelería", "cafetería", "gimnasio", "farmacia", "taquería"];

export default function Buscador({ cargando, onBuscar, inicial }) {
  const [texto, setTexto] = useState("");

  // Si el resultado llega desde un enlace compartido, mostrar el giro en el campo
  useEffect(() => {
    if (inicial) setTexto((t) => t || inicial);
  }, [inicial]);
  const [sugerencias, setSugerencias] = useState([]);
  const [abierto, setAbierto] = useState(false);
  const caja = useRef(null);

  useEffect(() => {
    const q = texto.trim();
    if (q.length < 2) return;
    const ctrl = new AbortController();
    const t = setTimeout(() => {
      sugerirGiros(q, ctrl.signal)
        .then((j) => setSugerencias(j.giros || []))
        .catch(() => {});
    }, 250);
    return () => { clearTimeout(t); ctrl.abort(); };
  }, [texto]);

  useEffect(() => {
    const cerrar = (e) => { if (!caja.current?.contains(e.target)) setAbierto(false); };
    document.addEventListener("mousedown", cerrar);
    return () => document.removeEventListener("mousedown", cerrar);
  }, []);

  function enviar(e) {
    e.preventDefault();
    if (!texto.trim()) return;
    setAbierto(false);
    onBuscar({ giro: texto.trim() });
  }

  function elegir(g) {
    setTexto(g.nombre_act);
    setAbierto(false);
    onBuscar({ codigo: g.codigo_act });
  }

  return (
    <section className="buscador">
      <form onSubmit={enviar}>
        <label htmlFor="giro">¿Qué negocio quieres abrir?</label>
        <div className="campo" ref={caja}>
          <Search size={18} className="campo-icono" aria-hidden="true" />
          <input
            id="giro"
            value={texto}
            autoComplete="off"
            onChange={(e) => { setTexto(e.target.value); setAbierto(true); }}
            onFocus={() => setAbierto(true)}
            placeholder="Ej. papelería, cafetería, gimnasio"
          />
          <button className="primario" disabled={cargando || !texto.trim()}>
            {cargando ? <Loader2 size={16} className="girar" /> : "Buscar"}
          </button>
          {abierto && texto.trim().length >= 2 && sugerencias.length > 0 && (
            <ul className="sugerencias" role="listbox">
              {sugerencias.map((g) => (
                <li key={g.codigo_act} role="option" onMouseDown={() => elegir(g)}>
                  <span>{g.nombre_act}</span>
                  <small>{g.negocios} negocios</small>
                </li>
              ))}
            </ul>
          )}
        </div>
      </form>
      <div className="chips">
        {EJEMPLOS.map((e) => (
          <button key={e} type="button" className="chip" disabled={cargando}
                  onClick={() => { setTexto(e); setAbierto(false); onBuscar({ giro: e }); }}>
            {e}
          </button>
        ))}
      </div>
    </section>
  );
}
