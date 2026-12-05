# Byggguider

Steg-för-steg-guider (på svenska) för det som byggs till skrivbordet.

![Hela skrivbordet när allt är klart: ljuslisten på skärmen, Cyber60, styrplattan i sin bricka och ratten i dockan](img/skrivbordet.png)

*Så här ser det ut när allt är klart. Ljuslisten och ratten är ritade från de riktiga
modellerna; skärmen, tangentbordet och styrplattan är enkla platshållare. Ljuslistens
klämma och arm (Jades original) är inte med i bilden.*

| Guide | Vad | Läge |
|---|---|---|
| [Ljuslisten](lightbar/README.md) | 700 mm ljuslist över skärmen, med närvaroradar i podden | Allt ritat; firmware v0.3 (ljus + radar) klar men inte provad på riktiga kort |
| [Hörlurshängaren](headphones/README.md) | En puck under bordet med en arm som svänger ut hörlurarna när du sätter dig (ljuslistens radar); hela undersidan är knappen | Version 2 (pucken) ritad; firmware 0.1.0 klar men inte provad på riktiga delar |
| [Ratten och dockan](knob/README.md) | Trådlös ratt med pekskärm, och dockan som är hubben | Elektroniken klar, dockan omritad som hubb; skalen ännu inte utskriftsfiler |

**Samma regler i alla guider:**

- Trådfärger: **röd = +5 V**, **svart = GND**, orange = 3,3 V, gul = data,
  blå = SDA. Bilderna använder samma färger.
- Experimentkort ritas två gånger: ovansidan (komponenterna) och
  **undersidan, spegelvänd**. Kolumn A sitter till höger när kortet är vänt.
- Mät med multimeterns summer efter varje kort, innan något får ström.

**Bilderna** görs från källorna, så de stämmer med modellerna:

- Hela skrivbordet: `guides/scene/build.sh` (efter ljuslistens och rattens bygge).
- Kopplingsbilderna: `python3 guides/diagrams.py` (inga beroenden) skriver
  `guides/*/img/*.svg`.
- Renderingarna: `3dprints/lightbar/build.sh`, `3dprints/knob/build.sh` och
  `3dprints/headphones/build.sh` kopierar sina till `guides/*/img/`.
