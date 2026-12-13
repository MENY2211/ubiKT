import { useState } from "react";
import { Footprints, Users, Store, Gauge, Scale, X, Loader2, AlertCircle, Sparkles, MapPin } from "lucide-react";
import { fmt } from "../utils";

const MINUTOS = [5, 10, 15];
const VISIBLES = 8;

export default function DetalleZona({ hex, zona, minutos, onMinutos, onCerrar }) {
  const [verTodos, setVerTodos] = useState(false);
  const competidores = [...(zona?.competidores || [])].sort((a, b) => a.nombre.localeCompare(b.nombre, "es"));
  const mostrados = verTodos ? competidores : competidores.slice(0, VISIBLES);
  return (
    <section className="detalle" aria-live="polite">
      <header>
        <h3>Zona seleccionada</h3>
        <button className="icono" onClick={onCerrar} aria-label="Cerrar detalle"><X size={16} /></button>
      </header>

      {hex?.desierto && (
        <p className="insignia-desierto">
          <Sparkles size={14} aria-hidden="true" /> Desierto comercial: mucha gente y ningún competidor en esta zona
        </p>
      )}

      {hex && (
        <dl className="metricas">
          <div><dt><Gauge size={14} aria-hidden="true" /> Oportunidad</dt><dd>{Math.round(hex.puntuacion * 100)} / 100</dd></div>
          <div><dt><Users size={14} aria-hidden="true" /> Habitantes</dt><dd>{fmt(hex.poblacion)}</dd></div>
          <div><dt><Store size={14} aria-hidden="true" /> Competidores</dt><dd>{hex.competidores}</dd></div>
          <div><dt><Scale size={14} aria-hidden="true" /> Marginación</dt><dd>{hex.marginacion || "Sin dato"}</dd></div>
        </dl>
      )}

      <div className="minutos" role="group" aria-label="Minutos caminando">
        <Footprints size={15} aria-hidden="true" />
        {MINUTOS.map((m) => (
          <button key={m} className={m === minutos ? "activo" : ""} onClick={() => onMinutos(m)}>{m} min</button>
        ))}
      </div>

      {zona?.cargando && <p className="estado"><Loader2 size={15} className="girar" /> Calculando zona caminable...</p>}
      {zona?.error && <p className="error"><AlertCircle size={15} /> {zona.error}</p>}
      {zona?.poligono && (
        <p className="estado">
          Caminando <strong>{zona.minutos} minutos</strong> llegas a un área con
          {" "}<strong>~{fmt(zona.poblacion_aprox)} habitantes</strong> y
          {" "}<strong>{zona.total_competidores} competidores</strong>.
        </p>
      )}

      {zona?.poligono && (
        <div className="ficha">
          <h4><Store size={14} aria-hidden="true" /> Competidores a {zona.minutos} min caminando</h4>
          {competidores.length === 0 ? (
            <p className="vacio">Ningún negocio de este giro en el área caminable.</p>
          ) : (
            <>
              <ul>
                {mostrados.map((c, i) => (
                  <li key={`${c.nombre}-${c.lat}-${i}`}>
                    <span className="nombre">{c.nombre}</span>
                    {c.colonia && <span className="colonia"><MapPin size={12} aria-hidden="true" /> {c.colonia}</span>}
                  </li>
                ))}
              </ul>
              {competidores.length > VISIBLES && (
                <button className="enlace" onClick={() => setVerTodos(!verTodos)}>
                  {verTodos ? "Ver menos" : `Ver los ${competidores.length}`}
                </button>
              )}
            </>
          )}
        </div>
      )}
    </section>
  );
}
