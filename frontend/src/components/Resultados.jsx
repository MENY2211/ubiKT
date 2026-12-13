import { useState } from "react";
import { Store, Users, Map as MapaIcono, ChevronRight, CornerDownRight, Sparkles, Link2, Check } from "lucide-react";
import { fmt } from "../utils";

export default function Resultados({ datos, seleccion, onBuscar, onElegir }) {
  const { giro, resumen, alternativas, top5, desiertos = [] } = datos;
  const [copiado, setCopiado] = useState(false);

  async function copiarEnlace() {
    const url = `${window.location.origin}${window.location.pathname}?codigo=${giro.codigo_act}`;
    try {
      await navigator.clipboard.writeText(url);
      setCopiado(true);
      setTimeout(() => setCopiado(false), 2000);
    } catch {
      window.prompt("Copia este enlace:", url);
    }
  }

  return (
    <section className="resultados">
      <div className="titulo-resultados">
        <h2>{giro.nombre_act}</h2>
        <button className="compartir" onClick={copiarEnlace} aria-label="Copiar enlace a este resultado">
          {copiado ? <><Check size={14} aria-hidden="true" /> Copiado</> : <><Link2 size={14} aria-hidden="true" /> Compartir</>}
        </button>
      </div>
      <div className="cifras">
        <span><Store size={15} aria-hidden="true" /> {fmt(resumen.total_competidores)} negocios del giro</span>
        <span><MapaIcono size={15} aria-hidden="true" /> {resumen.zonas} zonas analizadas</span>
      </div>

      {alternativas?.length > 0 && (
        <div className="alternativas">
          <p>¿Buscabas otra cosa?</p>
          {alternativas.map((a) => (
            <button key={a.codigo_act} className="enlace" onClick={() => onBuscar({ codigo: a.codigo_act })}>
              <CornerDownRight size={14} aria-hidden="true" /> {a.nombre_act}
            </button>
          ))}
        </div>
      )}

      <div className="desiertos">
        <h3><Sparkles size={14} aria-hidden="true" /> Desiertos comerciales</h3>
        {desiertos.length > 0 ? (
          <>
            <p>
              <strong>{desiertos.length} {desiertos.length === 1 ? "zona" : "zonas"}</strong> con
              {" "}<strong>{fmt(resumen.poblacion_desiertos)} habitantes</strong> no tienen ningún negocio de
              este giro. Están marcadas con borde ámbar en el mapa.
            </p>
            <div className="desiertos-lista">
              {desiertos.slice(0, 6).map((d) => (
                <button key={d.h3} className={"chip-desierto" + (seleccion?.h3 === d.h3 ? " activa" : "")}
                        onClick={() => onElegir(d.h3)}>
                  <Users size={13} aria-hidden="true" /> {fmt(d.poblacion)}
                </button>
              ))}
              {desiertos.length > 6 && <span className="mas">+{desiertos.length - 6} más</span>}
            </div>
          </>
        ) : (
          <p>No hay zonas pobladas sin este giro: la ciudad ya está bien cubierta.</p>
        )}
      </div>

      <h3>Las 5 mejores zonas</h3>
      <ol className="top">
        {top5.map((z, i) => (
          <li key={z.h3}>
            <button className={"tarjeta" + (seleccion?.h3 === z.h3 ? " activa" : "")}
                    onClick={() => onElegir(z.h3, z.lat, z.lng)}>
              <span className="numero">{i + 1}</span>
              <span className="cuerpo">
                <strong>{z.competidores} competidores</strong>
                <span className="dato"><Users size={13} aria-hidden="true" /> {fmt(z.poblacion)} habitantes</span>
                <span className="explicacion">{z.explicacion}</span>
              </span>
              <ChevronRight size={18} aria-hidden="true" />
            </button>
          </li>
        ))}
      </ol>
    </section>
  );
}
