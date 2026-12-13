export const API = import.meta.env.VITE_API_URL || "https://862rjgfbwj.execute-api.us-east-2.amazonaws.com";

async function pedir(ruta, params, signal) {
  let r;
  try {
    r = await fetch(`${API}${ruta}?${new URLSearchParams(params)}`, { signal });
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw new Error("No pude conectar con el servidor. Revisa tu internet e intenta de nuevo.");
  }
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || "No se pudo completar la consulta");
  return j;
}

export const buscarOportunidad = (params) => pedir("/oportunidad", params);
export const buscarZona = (params) => pedir("/zona", params);
export const sugerirGiros = (q, signal) => pedir("/giros", { q }, signal);
