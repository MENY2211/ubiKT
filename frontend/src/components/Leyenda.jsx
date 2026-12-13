import { GRADIENTE } from "../utils";

export default function Leyenda() {
  return (
    <div className="leyenda">
      <div className="barra" style={{ background: GRADIENTE }} />
      <div className="escala"><span>Saturado</span><span>Más oportunidad</span></div>
      <div className="simbolos">
        <span className="competidor"><i /> Competidor</span>
        <span className="desierto-ley"><i /> Desierto comercial</span>
      </div>
    </div>
  );
}
