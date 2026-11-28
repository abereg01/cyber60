# Byggguider

Steg-för-steg-guider (på svenska) för det som byggs till skrivbordet.

| Guide | Vad | Läge |
|---|---|---|
| [Ljuslisten](lightbar/README.md) | 700 mm ljuslist över skärmen, med närvaroradar i podden | Allt ritat; firmware för radarn saknas (v0.3) |
| [Ratten och dockan](knob/README.md) | Trådlös ratt med pekskärm, och dockan som är hubben | Elektroniken klar; skalen ritas efter dockan |

**Samma regler i alla guider:**

- Trådfärger: **röd = +5 V**, **svart = GND**, orange = 3,3 V, gul = data,
  blå = SDA. Bilderna använder samma färger.
- Experimentkort ritas två gånger: ovansidan (komponenterna) och
  **undersidan, spegelvänd**. Kolumn A sitter till höger när kortet är vänt.
- Mät med multimeterns summer efter varje kort, innan något får ström.

**Bilderna** görs från källorna, så de stämmer med modellerna:

- Kopplingsbilderna: `python3 guides/diagrams.py` (inga beroenden) skriver
  `guides/*/img/*.svg`.
- Renderingarna av podden: `3dprints/lightbar/build.sh` kopierar dem till
  `guides/lightbar/img/`.
