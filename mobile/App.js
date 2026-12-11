import { StatusBar } from "expo-status-bar";
import { useState } from "react";
import {
  ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View,
} from "react-native";
import { predire } from "./src/service.js";

// Client de reference (ligne 1891 du jeu de test) : l'API doit repondre 0.6502
const REFERENCE = {"LIMIT_BAL":30000,"SEX":2,"EDUCATION":2,"MARRIAGE":2,"AGE":22,"PAY_0":2,"PAY_2":2,"PAY_3":2,"PAY_4":2,"PAY_5":2,"PAY_6":0,"BILL_AMT1":29412,"BILL_AMT2":27559,"BILL_AMT3":31090,"BILL_AMT4":31247,"BILL_AMT5":30493,"BILL_AMT6":31148,"PAY_AMT1":0,"PAY_AMT2":4000,"PAY_AMT3":1000,"PAY_AMT4":0,"PAY_AMT5":1100,"PAY_AMT6":1091};

export default function App() {
  const [valeurs, setValeurs] = useState(
    Object.fromEntries(Object.entries(REFERENCE).map(([k, v]) => [k, String(v)]))
  );
  // 4 etats : "saisie", "chargement", "resultat", "erreur"
  const [etat, setEtat] = useState("saisie");
  const [resultat, setResultat] = useState(null);
  const [erreur, setErreur] = useState("");

  async function envoyer() {
    const corps = {};
    for (const [k, v] of Object.entries(valeurs)) {
      if (!/^-?\d+$/.test(v.trim())) {
        setErreur("Le champ " + k + " doit etre un nombre entier.");
        setEtat("erreur");
        return;
      }
      corps[k] = Number(v);
    }
    setEtat("chargement");
    try {
      setResultat(await predire(corps));
      setEtat("resultat");
    } catch (e) {
      setErreur(e.message);
      setEtat("erreur");
    }
  }

  return (
    <View style={s.page}>
      <Text style={s.titre}>CreditGuard mobile</Text>
      <ScrollView style={s.liste}>
        {Object.keys(REFERENCE).map((k) => (
          <View key={k} style={s.ligne}>
            <Text style={s.label}>{k}</Text>
            <TextInput
              style={s.champ}
              value={valeurs[k]}
              keyboardType="numeric"
              onChangeText={(t) => { setValeurs({ ...valeurs, [k]: t }); setEtat("saisie"); }}
            />
          </View>
        ))}
      </ScrollView>
      <Pressable style={s.bouton} onPress={envoyer} disabled={etat === "chargement"}>
        <Text style={s.boutonTexte}>Verifier</Text>
      </Pressable>
      {etat === "chargement" && <ActivityIndicator size="large" color="#00B396" />}
      {etat === "resultat" && (
        <Text testID="resultat" style={resultat.defaut ? s.alerte : s.ok}>
          {resultat.defaut ? "Defaut probable" : "Pas de defaut prevu"} : probabilite{" "}
          {resultat.probabilite.toFixed(4)} ({resultat.version_modele}, ref {resultat.id_requete})
        </Text>
      )}
      {etat === "erreur" && <Text testID="erreur" style={s.alerte}>{erreur}</Text>}
      <StatusBar style="auto" />
    </View>
  );
}

const s = StyleSheet.create({
  page: { flex: 1, backgroundColor: "#F2F5FB", paddingTop: 48, paddingHorizontal: 16 },
  titre: { fontSize: 22, fontWeight: "bold", color: "#1B2A5B", marginBottom: 8 },
  liste: { flex: 1 },
  ligne: { flexDirection: "row", alignItems: "center", marginVertical: 3 },
  label: { width: 110, fontWeight: "bold", color: "#22304F" },
  champ: { flex: 1, backgroundColor: "#fff", borderWidth: 1, borderColor: "#E2E7F2", padding: 6 },
  bouton: { backgroundColor: "#00B396", padding: 12, alignItems: "center", marginVertical: 10 },
  boutonTexte: { color: "#fff", fontSize: 16, fontWeight: "bold" },
  ok: { backgroundColor: "#D6F1EA", color: "#0B4F47", padding: 12, marginBottom: 16 },
  alerte: { backgroundColor: "#FDF1F0", color: "#B03E38", padding: 12, marginBottom: 16 },
});
