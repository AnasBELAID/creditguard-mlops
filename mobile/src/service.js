import { config } from "./config.js";

const MESSAGES = {
  401: "Cle de l'application refusee par le serveur.",
  422: "Donnees refusees : une valeur est hors bornes ou manquante.",
  429: "Trop de demandes, attendez une minute.",
};

// Appelle /v1/predict. Renvoie le resultat de l'API ou leve une Error avec un message clair.
export async function predire(valeurs, options = {}) {
  const { url, cle, delaiMs } = { ...config, ...options };
  const arret = new AbortController();
  const minuteur = setTimeout(() => arret.abort(), delaiMs); // pas de reponse -> on abandonne
  let r;
  try {
    r = await fetch(`${url}/v1/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-API-Key": cle },
      body: JSON.stringify(valeurs),
      signal: arret.signal,
    });
  } catch (e) {
    if (e.name === "AbortError") {
      throw new Error(`Le serveur ne repond pas (plus de ${delaiMs / 1000} s).`);
    }
    throw new Error("Serveur injoignable : verifiez que l'API est lancee.");
  } finally {
    clearTimeout(minuteur);
  }
  if (!r.ok) {
    throw new Error(MESSAGES[r.status] ?? `Erreur du serveur (code ${r.status}).`);
  }
  return r.json();
}
