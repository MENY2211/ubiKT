import { Search, Map as MapaIcono, Footprints, Sparkles } from "lucide-react";

const PASOS = [
  { icono: Search, texto: "Escribe qué negocio quieres abrir, como lo dirías normalmente." },
  { icono: MapaIcono, texto: "Ve en el mapa qué zonas tienen más gente y menos competencia." },
  { icono: Sparkles, texto: "Descubre los desiertos comerciales: mucha gente y ningún negocio de tu giro." },
  { icono: Footprints, texto: "Elige una zona y conoce a tus competidores a 5, 10 o 15 minutos caminando." },
];

export default function Bienvenida({ onEjemplo }) {
  return (
    <section className="bienvenida">
      <p className="promesa">
        Escribe qué negocio quieres abrir y UbiKT te dice <strong>en qué zona de Villahermosa conviene</strong>,
        quién es tu competencia y por qué.
      </p>
      <ol>
        {PASOS.map(({ icono: Icono, texto }) => (
          <li key={texto}><Icono size={16} aria-hidden="true" /> <span>{texto}</span></li>
        ))}
      </ol>
      <button className="primario ancho" onClick={onEjemplo}>Ver un ejemplo: cafetería</button>
      <p className="nota">
        Analiza 24,935 negocios del DENUE y la población de 119 zonas de la ciudad.
      </p>
    </section>
  );
}
