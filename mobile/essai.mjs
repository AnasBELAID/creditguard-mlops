// Essai sans ecran du service mobile : 5 cas.
// Usage : node essai.mjs   (API sur 127.0.0.1:8000 lancee avec CLE_APP_MOBILE, muet.py sur 8998)
import { readFileSync } from "node:fs";
import { predire } from "./src/service.js";

const ref = JSON.parse(readFileSync("../configs/client_reference.json", "utf8")).valeurs;
const API = "http://127.0.0.1:8000";
const cas = [
  ["1 client de reference", ref, { url: API }],
  ["2 donnees invalides (422)", { ...ref, LIMIT_BAL: -5 }, { url: API }],
  ["3 mauvaise cle (401)", ref, { url: API, cle: "fausse-cle" }],
  ["4 API arretee", ref, { url: "http://127.0.0.1:8999" }],
  ["5 API muette", ref, { url: "http://127.0.0.1:8998" }],
];
for (const [nom, corps, options] of cas) {
  const debut = Date.now();
  try {
    const r = await predire(corps, options);
    console.log(`${nom} -> OK probabilite=${r.probabilite} defaut=${r.defaut} id=${r.id_requete}`);
  } catch (e) {
    console.log(`${nom} -> ERREUR "${e.message}" (${((Date.now() - debut) / 1000).toFixed(1)} s)`);
  }
}
