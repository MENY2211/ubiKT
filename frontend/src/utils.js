export const fmt = (n) => Number(n).toLocaleString("es-MX");

const BAJO = [226, 232, 240];
const ALTO = [15, 118, 110];

export function colorPuntuacion(p, alfa = 170) {
  const t = Math.max(0, Math.min(1, p));
  const c = BAJO.map((b, i) => Math.round(b + (ALTO[i] - b) * t));
  return [...c, alfa];
}

export const GRADIENTE = `linear-gradient(90deg, rgb(${BAJO.join(",")}), rgb(${ALTO.join(",")}))`;

// Contorno de las zonas "desierto comercial" (ambar)
export const COLOR_DESIERTO = [217, 119, 6, 255];
