# Bygg ljuslisten (med närvaroradar)

En 700 mm lång ljuslist som hänger över skärmen och lyser ner på skrivbordet.
Längst till vänster sitter **podden**: ett svart rör som rymmer all elektronik
och en **radar** som känner av om du sitter vid skrivbordet. Ljuslisten får
ström från en USB-C-kontakt i poddens lock.

![Podden i genomskärning: radarn (grön) bakom det vita fönstret, C3-kortet (blått), strömblocket (gult) och locket längst till vänster](img/pod-cutaway.png)

*Podden i genomskärning. Grön = radarn, vit = radarfönstret, blå = ESP32-C3 +
nivåkortet, gul = strömblocket. Locket med USB-C sitter längst till vänster.*

**Läget (2026-11-28):** modellen är klar och kontrollerad i datorn (inga delar
krockar), men inget är utskrivet eller byggt. Firmware v0.2 styr ljuset men
**läser inte radarn än**; det kommer i v0.3. Du kan bygga och koppla in radarn
nu, den gör ingen skada så länge den inte används.

Guiden går i den ordning du bygger: skriv ut, löd de två små korten, löd
trådarna, testa på bordet, montera, häng upp, ställ in radarn. Bocka av stegen
med `[x]` om du vill.

---

## Innehåll

1. [Så hänger det ihop](#1-så-hänger-det-ihop)
2. [Delar](#2-delar)
3. [Verktyg](#3-verktyg)
4. [Skriv ut](#4-skriv-ut)
5. [Strömblocket](#5-strömblocket)
6. [Nivåkortet](#6-nivåkortet)
7. [Trådarna](#7-trådarna)
8. [Flasha och testa på bordet](#8-flasha-och-testa-på-bordet)
9. [Montera i podden](#9-montera-i-podden)
10. [Häng upp den](#10-häng-upp-den)
11. [Radarn](#11-radarn)
12. [Felsökning](#12-felsökning)

---

## 1. Så hänger det ihop

![Hela kopplingen](img/koppling-oversikt.svg)

- **USB-C-kortet** i locket tar emot 5 V från en vanlig laddare (minst 3 A).
- **Strömblocket** har en återställbar säkring (polyswitch) och två
  kondensatorer, och delar sedan ut +5 V och GND till de fyra delarna.
- **ESP32-C3-Zero** är hjärnan: Bluetooth, Wi-Fi och all logik.
- **Nivåkortet** höjer C3:ans 3,3 V-datasignal till 5 V, så att LED-listen
  läser den säkert (74AHCT125-chippet).
- **LED-listen** är din SK6812 RGBW (5 V, 60 LED/m): 42 lysdioder på 700 mm,
  en datatråd.
- **Radarn** (Hi-Link LD2410C, 24 GHz) ligger mot insidan av poddens platta
  sida, bakom ett vitt fönster, och tittar dit ljuset lyser: ner och framåt.

**Färgerna på trådarna** är samma i alla bilder: röd = +5 V, svart = GND (jord),
gul = LED-data, grön = radarns TX, grå = radarns RX, lila = radarns OUT.

---

## 2. Delar

**Electrokit** (sök på artikelnumret; priser inkl. moms, kollade 2026-11-28):

| Del | Antal | Art.nr | ca kr | Kommentar |
|---|---|---|---|---|
| Waveshare ESP32-C3-Zero-M | 1 | 41032831 | 92 | Hjärnan |
| Hi-Link LD2410C radar, 24 GHz | 1 | 41032751 | 99 | **Slut, åter ca 2026-12-11**. Versionen med 2,54 mm stift |
| USB-C-kort, 6-pin, 3 A | 1 | 41036209 | 15–20 | Strömmen in, sitter i locket |
| Polyswitch 2,5 A (återställbar säkring) | 1 | 41015906 | 7 | F1 i strömblocket |
| Elektrolytkondensator 470 µF 16 V, Ø8 × 9 mm | 1 | 41017681 | 2–5 | C2 i strömblocket |
| Keramisk kondensator 100 nF | 2 (köp 5) | sök `100nF` | 2–5 | En i strömblocket, en vid chippet |
| Motstånd 330 Ω kolfilm 0,25 W | 1 (köp 10) | 40810233 | 0,15 st | R1 |
| Motstånd 10 kΩ kolfilm 0,25 W | 1 (köp 10) | 40810410 | 0,15 st | R2 |
| Motstånd 5,1 kΩ metallfilm | 2 | 40811351 | 0,15 st | **Bara om USB-C-kortet saknar egna** (se steg 7.1) |
| Experimentkort 30 × 70 mm, 230 hål | 1 | 41010655 | 8 | Båda små korten sågas ur detta |
| Krympslang 1,6 / 2,4 / 3,2 mm | lite av varje | 41032952 m.fl. | 2/m | |

**DigiKey** (beställd 2026-11-21):

| Del | Antal | Kommentar |
|---|---|---|
| SN74AHCT125N (DIP-14) | 1 (+ reserv) | Nivåomvandlaren. Måste vara **AHCT** eller HCT, inte HC eller LVC |

**Har du redan:** LED-listen (SK6812 RGBW, 5 V, 60 LED/m, IP30), 22 AWG
silikontråd röd/svart, tunn tråd (28–30 AWG) i flera färger, M3-skruv och
mutter till gångjärnet, dubbelhäftande skumtejp, svart och vitt filament.

**Laddare:** en USB-C-laddare som klarar **5 V 3 A** (15 W). Firmware begränsar
listen till cirka 1,8 A, men C3:an och radarn ska också få ström.

---

## 3. Verktyg

- Lödpenna med fin spets, 330–350 °C, och tenn med flussmedel (0,5–0,8 mm)
- Avbitare och avisoleringstång
- **Multimeter** med summer (genomgångstest). Används i nästan varje steg.
- Pincett och en "tredje hand" (hållare med klämmor)
- Bågfil, tigersåg eller hobbykniv + linjal för att dela experimentkortet
- Varmluftpistol eller tändare till krympslangen
- Varmlimpistol och CA-lim (superlim)
- Skjutmått
- En USB-C-**data**kabel (inte bara laddning) för att flasha C3:an
- Datorn med repot: Macen (för att flasha) och gärna OMV (för att bygga firmware)

---

## 4. Skriv ut

Filerna ligger i `3dprints/lightbar/` på poolen. De finns **inte på GitHub**:
grundmodellen är Made by Jades och hennes licens tillåter inte att den sprids,
så allt som bygger på hennes former hålls utanför det publika repot. Bygg om dem
med `./build.sh` i den mappen (de läser hennes original från `original/`).

| Fil | Vad | Färg | Hur |
|---|---|---|---|
| `Monitor_Light_Bar-700.3mf` | Hela projektet på tre plattor | se nedan | Öppna i Bambu Studio och titta på alla tre plattor |
| `lightbar-pod.stl` | **Podden** (92 mm, med radarfack) | svart | Står upp, öppna änden nedåt |
| `lightbar-cap.stl` | Locket med USB-C-hålet | svart | Flänsen nedåt |
| `lightbar-radar-window.stl` | **Radarfönstret**, 23,6 × 16,0 × 1,2 mm | **vit/natur, samma som diffusorn** | Platt |
| `lightbar-tube-175.stl` | De två nya rördelarna | svart | Står upp |
| `lightbar-diffuser-233.stl` × 3 (eller `…Diffuser-700.stl`) | Diffusorn | vit/natur PETG | Platt |

Platta 3 i 3MF-filen har podden, locket, fönstret och de tre diffusorbitarna.
**Byt filament på fönstret** till samma vita som diffusorn innan du skivar.

**Varför ett vitt fönster?** Svart filament är ofta färgat med kolsvart, som
dämpar radarvågor (24 GHz). Ett tunt vitt fönster släpper igenom dem.

**Inställningar** (du har ett 0,6 mm munstycke):

- PLA eller PETG, 0,2–0,3 mm lagerhöjd, 2 väggar (= 1,2 mm), 15 % fyllning
- Diffusorn och fönstret: 100 % fyllning eller väggar hela vägen, så ljuset blir jämnt
- **Inget stödmaterial** behövs. Podden har ett golv som överbryggar ~25 mm och
  ett fönsterhål som överbryggar 13 mm; det går bra.

**Kontrollera efter utskrift:**

- [ ] Radarfacket: två skenor längs insidan av den platta sidan, och en låg
      kant (stopp) närmast golvet. Hålet genom väggen är 19 × 13 mm.
- [ ] Fönstret passar i fördjupningen på utsidan, jäms med ytan. Är det trångt:
      slipa kanterna på fönstret, inte podden.
- [ ] Locket går att trycka in i podden och dra ut igen.

![Podden från framsidan, nerifrån: det vita radarfönstret sitter på den platta sidan](img/pod-window.png)

---

## 5. Strömblocket

Ett litet kort, 7 × 4 hål (cirka 18 × 10 mm), som tar emot strömmen från USB-C
och delar ut den.

![Strömblocket, ovansida och undersida](img/stromblock.svg)

**Tänk på undersidan:** den är spegelvänd. Kolumn A sitter till *höger* när
du vänder kortet.

1. [ ] **Såga ut** en bit som är 7 hål bred och 4 hål hög ur experimentkortet.
   Ritsa med kniv längs en hålrad på båda sidor och bryt, eller såga. Fila
   kanterna släta.
2. [ ] **Märk** hål A1 med en tusch på ovansidan (övre vänstra hörnet).
3. [ ] **F1, säkringen** (gul, rund): böj benen så att de passar i A1 och A2
   och låt den stå upp. Löd.
4. [ ] **C2, 470 µF** (blå burk): lägg den ner. **Plusbenet (det långa) i C1,
   minusbenet (vid den ljusa randen) i C4.** Fel håll kan få den att spricka.
   Löd.
5. [ ] **C3, 100 nF** (liten, orange/gul): stående i D2 och D3. Löd.
6. [ ] **Undersidan:** löd en förtennad tråd längs hela rad 1 (A1–G1, +5 V)
   och en längs rad 4 (A4–G4, GND). Avklippta komponentben duger.
7. [ ] **Byglar på undersidan:** A2–A3 (VBUS), D1–D2 (C3:s ena ben till +5 V),
   D3–D4 (C3:s andra ben till GND).
8. [ ] **Mät** (multimetern på summer, inget inkopplat):
   - Rad 1 till rad 4: **ingen** ton (ingen kortslutning).
   - A3 till A1: ton (genom säkringen).
   - A3 till A4: **ingen** ton.
   - C1 till G1: ton. C4 till G4: ton.

Trådarna löds i steg 7.

---

## 6. Nivåkortet

Ett kort på 7 × 12 hål (cirka 18 × 30 mm) med 74AHCT125-chippet. Bara en av
chippets fyra "grindar" används: den tar emot datasignalen från C3:an på 3,3 V
och skickar den vidare på 5 V. De tre andra grindarna kopplas till GND så att de
inte står och svävar.

![Nivåkortet, ovansida och undersida](img/nivakort.svg)

1. [ ] **Såga ut** 7 × 12 hål. Märk A1 på ovansidan.
2. [ ] **Chippet:** skåran (eller pricken) ska vara åt **vänster** när A1 är
   uppe till vänster. Stift 1 hamnar då i **A6** (nere till vänster) och stift
   14 i **A3** (uppe till vänster). Stiften 1–7 går längs rad 6 (A–G) och stift
   8–14 längs rad 3 (G–A). Tryck ner chippet, böj två hörnben lätt så det
   sitter kvar, vänd kortet och löd alla 14 ben. Löd snabbt, 2–3 sekunder per
   ben.
3. [ ] **C1, 100 nF:** stående i A2 och B2.
4. [ ] **R2, 10 kΩ** (brun-svart-orange): stående, ena benet i B8, andra i A8.
5. [ ] **R1, 330 Ω** (orange-orange-brun): liggande längs kolumn C, benen i C7
   och C10.
6. [ ] **Byglar på undersidan**, enligt bilden (kom ihåg: spegelvänt):
   - **+5 V:** A1–A2–A3
   - **GND överst:** en tråd längs rad 2 från B2 till F2, och byglar B2–B3,
     C2–C3, E2–E3, F2–F3 (stift 13, 12, 10, 9 till GND)
   - **GND under chippet:** E3–E4–E5–E6 (förbinder övre och nedre GND)
   - **GND nederst:** D6–E6, kolumn A från A6 till A12, kolumn E från E6 till
     E12, kolumn G från G6 till G12, hela rad 12, och D11–D12
   - **Data in:** B6–B7–B8–B9 (stift 2, R2 och tråden från C3:an)
   - **Data ut:** C6–C7 (stift 3 till R1) och C10–C11 (R1 till tråden mot listen)
7. [ ] **Rör inte** stift 6 (F6), 8 (G3) och 11 (D3): de är utgångar som inte
   används. Inget ska lödas ihop med dem (röda kryss i bilden).
8. [ ] **Mät** (summer):
   - A1 till A3: ton. A1 till B2: **ingen** ton.
   - A3 (stift 14) till G6 (stift 7): **ingen** ton.
   - A6 (stift 1) till A12: ton. G6 till A12: ton. E2 till A12: ton.
   - B9 till B6 (stift 2): ton. B9 till A12: **ingen** ton (R2 ger 10 kΩ, visas
     som motstånd, inte som ton).
   - C11 till C6 (stift 3): **ingen** ton, men cirka 330 Ω på
     motståndsområdet.
   - C11 till C12: **ingen** ton.

---

## 7. Trådarna

Mät längderna mot podden innan du klipper: allt ska få plats med lite slack,
men inte så mycket att trådarna trycker på locket. Riktvärden står nedan.

### 7.1 USB-C-kortet (i locket)

1. [ ] **Kolla CC-motstånden.** Titta på kortet: står det `5.1K` eller `5K1`
   vid CC1 och CC2, eller två små motstånd märkta `512`? Då finns de. **Finns de
   inte**, löd ett 5,1 kΩ från CC1 till GND och ett från CC2 till GND. Utan dem
   ger en USB-C-laddare bara 0,5 A.
2. [ ] Löd en **röd 22 AWG** (6 cm) på VBUS och en **svart 22 AWG** (6 cm) på
   GND. Krympslang.
3. [ ] Andra ändarna: röd till strömblockets **A3** (VBUS IN), svart till **A4**
   (GND IN).

### 7.2 Strömblockets utgångar

Röda trådar från rad 1 och svarta från rad 4, i samma kolumn:

| Kolumn | Till | Tråd | Längd |
|---|---|---|---|
| B | Radarn (VCC / GND) | 28–30 AWG | 8 cm |
| E | LED-listen (+5V / GND) | **22 AWG** | 8 cm (skarvas mot listens trådar) |
| F | C3-Zero, platta 1 (5V) / platta 2 (GND) | 28–30 AWG | 5 cm |
| G | Nivåkortet A1 (+5V IN) / D11 (GND IN) | 28–30 AWG | 4 cm |

### 7.3 C3-Zero

![C3-Zero, plattorna vi använder](img/c3-zero.svg)

Plattorna saknar tryckta nummer: räkna från USB-C-änden, längs vänster kant
när du ser kortet ovanifrån.

| Platta | Namn | Till | Färg |
|---|---|---|---|
| 1 | 5V | strömblock F1 | röd |
| 2 | GND | strömblock F4 | svart |
| 4 | GP0 | nivåkortet **B9** (DATA IN) | gul |
| 7 | GP3 | radarns **TX** | grön |
| 8 | GP4 | radarns **RX** | grå/vit |
| 9 | GP5 | radarns **OUT** | lila |

1. [ ] Förtenna plattorna, löd trådarna, krympslang på de som sitter tätt.
2. [ ] **Stiften GP2, GP8 och GP9** bestämmer hur C3:an startar. Löd inget till
   dem. GP10 är kortets egen lysdiod.

### 7.4 Radarn

1. [ ] **Läs namnen** vid stiften på din radar (`VCC`, `GND`, `TX`, `RX`,
   `OUT`). Källorna är oense om ordningen, så lita på texten på kortet.
2. [ ] Löd trådarna på stiftens ände (eller på korta hylsor), cirka 8 cm:
   VCC röd → strömblock B1, GND svart → B4, TX grön → C3 platta 7, RX grå →
   platta 8, OUT lila → platta 9.
3. [ ] Böj stiften och trådarna så att de pekar **bort från antennsidan**.
   Antennsidan är den släta sidan med de guldfärgade mönstren (inga
   komponenter). Den ska ligga mot fönstret.

### 7.5 LED-listen

1. [ ] Klipp listen till **42 lysdioder** (700 mm), på klippmarkeringen mellan
   två lysdioder.
2. [ ] Hitta änden där **pilen pekar bort**: det är DIN-änden, den ska sitta vid
   podden.
3. [ ] Löd **röd 22 AWG** på +5V, **svart 22 AWG** på GND och en **gul tunn** på
   DIN, cirka 12 cm så att de räcker genom golvhålet in i podden. Krympslang
   eller varmlim över lödpunkterna (listen saknar skyddslack).
4. [ ] Gul DIN → nivåkortet **C11**. Röd/svart → strömblocket **E1/E4** (skarva
   eller löd direkt i hålen).

---

## 8. Flasha och testa på bordet

Gör detta **innan** något monteras i podden.

### 8.1 Mät strömmen, utan LED-list och utan C3

1. [ ] Koppla bort LED-listen och C3:ans 5V-tråd (eller vänta med att löda dem).
2. [ ] Sätt laddaren i USB-C-kortet. Mät:
   - strömblocket rad 1 till rad 4: **4,9–5,2 V**
   - nivåkortet A3 (stift 14) till G6 (stift 7): samma
   - radarns VCC till GND: samma
3. [ ] Dra ut laddaren.

### 8.2 Flasha C3:an

Firmware ligger i `3dprints/lightbar/fw/` (PlatformIO). **Laddaren i locket ska
vara urkopplad** medan C3:ans egen USB-C sitter i: annars möts två 5 V-källor.

På Macen (repot klonat från GitHub):

```sh
pip3 install platformio            # en gång (eller: brew install platformio)
cd 3dprints/lightbar/fw
# Håll in BOOT på C3:an och sätt i USB-C-kabeln, släpp BOOT
pio run -t upload
```

Bara första gången behöver du hålla in BOOT. På OMV bygger `./fw-build.sh`
samma firmware och kör testerna, men flashningen görs från datorn där kortet
sitter.

### 8.3 Testa ljuset

1. [ ] Dra ur C3:ans USB. Löd/koppla in C3:ans 5V och LED-listen.
2. [ ] Sätt i laddaren. Listen ska tändas i **neutralt vitt, halv styrka**
   (första start: 4500 K, 50 %).
3. [ ] Från Macen (kräver `pip3 install bleak`), i mappen `3dprints/lightbar/fw`:
   ```sh
   python3 lightbar-ble.py state              # visa läget
   python3 lightbar-ble.py white 3500 128     # varmvitt, halv styrka (0–255)
   python3 lightbar-ble.py colour 240 255 200 # blått: nyans 0–359, mättnad, styrka
   python3 lightbar-ble.py toggle             # av/på
   ```
4. [ ] Blir rött och grönt omkastade: ändra `LB_ORDER` till `NEO_RGBW` i
   `main.cpp` och flasha igen.
5. [ ] Flimrar listen eller visar fel färger längst bort: kontrollera nivåkortet
   (steg 6.8) och att GND från listen går till strömblocket.

---

## 9. Montera i podden

![Delarna i den ordning de åker in: radarn först, sist locket](img/pod-exploded.png)

*Från höger: podden (med röret), fönstret ovanför den platta sidan, sedan
locket, strömblocket, C3-paketet och längst till vänster radarn. Radarn åker in
först och längst in.*

1. [ ] **Fönstret:** lägg några små droppar CA-lim i fördjupningens kanter
   (inte mitt på) och tryck in fönstret jäms med ytan. Låt torka.
2. [ ] **Rören och listen:** bygg ljuslisten enligt Jades video (rör, skarvar,
   diffusor). Torrpassa allt först. Fäst LED-listen och dra listens tre trådar ut
   genom änden där podden ska sitta.
3. [ ] **Trä trådarna genom golvhålet** i podden (det avlånga hålet i botten).
4. [ ] **Limma podden på röret:** torrpassa pluggen i röret, sedan CA-lim. Den
   platta sidan på podden ska ligga i linje med diffusorns sida.
5. [ ] **Radarn:** för in den genom poddens öppna ände, **antennsidan mot den
   platta sidan/fönstret**, mellan de två skenorna. Skjut tills den tar stopp
   mot kanten 6 mm från golvet. Listens trådar går förbi bakom radarn. Fäst med
   **två små klickar varmlim i hörnen**, aldrig på antennytan.
6. [ ] **C3 + nivåkortet** som ett paket: lägg en bit dubbelhäftande skumtejp
   (eller kaptontejp + skumtejp) mellan nivåkortets undersida och C3:ans
   baksida, så att lödpunkterna inte kan kortsluta mot C3:an. **C3:ans USB-C ska
   peka mot poddens öppning** så att du kan flasha med locket av.
7. [ ] **Strömblocket** närmast öppningen.
8. [ ] **USB-C-kortet:** limma det bakom lockets hål med varmlim, kontakten jäms
   med lockets utsida. Lockets ring håller kortets kropp.
9. [ ] **Tryck i locket.** Det sitter med friktion: inget lim, så du kan öppna
   igen.
10. [ ] Prova igen med laddaren i locket (steg 8.3).

---

## 10. Häng upp den

1. [ ] Klämman, armen och gångjärnet (M3-skruv + mutter) monteras som i Jades
   original. Podden hamnar till vänster.
2. [ ] Vinkla listen så att ljuset faller där du vill ha det på skrivbordet.
   Radarn tittar åt samma håll som ljuset, lite snett inåt från vänsterkanten.
3. [ ] Skärmen är 49" och böjd (1000R): listen är rak, så mitten hamnar en bit
   framför skärmen. Det är normalt.

---

## 11. Radarn

**Vad den gör (när firmware v0.3 finns):** C3:an läser radarn genom GP3/GP4 och
väger ihop den med tangentbordet och ratten (via dockan). Sitter du där: ljus på.
Har det varit tomt i flera minuter: listen dimmar en halv minut som varning, sedan
släcks lamporna (Shelly) och datorn låses med Win+L. Den låser aldrig upp åt dig.
Den första veckan loggar den bara vad den *skulle* ha gjort, så vi kan finjustera.

**Det du kan göra redan nu:** LD2410C har egen Bluetooth. Med appen
**HLKRadarTool** (iPhone/Android) ser du live vad radarn ser, och kan ställa in
den:

1. [ ] Ge listen ström. Öppna appen, välj radarn i listan.
2. [ ] Sätt **avståndsupplösningen till 0,2 m** om appen erbjuder det
   (varje "lucka" blir då 20 cm i stället för 75 cm).
3. [ ] Sätt dig som vanligt och **sitt helt still** i en minut. Titta på
   staplarna för *stilla* energi: din stol ska ligga på 0,6–1,0 m.
4. [ ] Begränsa största avstånd till strax bakom stolen. Det finns inget bakom
   dig, så det här är mest för att slippa reflexer från väggen.
5. [ ] När allt fungerar: **stäng av radarns Bluetooth** i appen, så att ingen
   annan i närheten kan ändra den. (Firmware kan också göra det.)

---

## 12. Felsökning

| Det som händer | Troligen | Gör så här |
|---|---|---|
| Inget lyser, ingen spänning på rad 1 | Säkringen har löst ut, eller USB-C-kortets CC-motstånd saknas | Dra ur, vänta en minut (säkringen återställs). Kolla steg 7.1 |
| Spänning finns men listen är mörk | DIN på fel ände, eller data når inte fram | Pilen på listen ska peka bort från podden. Mät C11 → listens DIN: ton |
| Första lysdioden lyser, resten blinkar konstigt | GND mellan listen och strömblocket saknas | Svart 22 AWG från listen till E4 |
| Fel färger | Färgordningen | `LB_ORDER` i `main.cpp` |
| C3:an startar om när listen tänds | För svag laddare eller kabel | 5 V 3 A-laddare, kort och tjock kabel |
| C3:an startar inte alls efter lödning | Något på GP2, GP8 eller GP9 | De stiften ska vara fria |
| Radarn syns inte i appen | Ingen ström, eller Bluetooth redan avstängd | Mät VCC–GND (5 V). Bluetooth kan slås på igen via firmware |
| Radarn missar dig när du sitter still | Fel vinkel eller för hög tröskel | Vinkla listen lite mer framåt, sänk "stilla"-tröskeln för din lucka |

---

*Bilderna: `guides/diagrams.py` ritar kopplingsbilderna (SVG), och
`3dprints/lightbar/build.sh` renderar podden från modellen. Ändras en pinne
eller ett mått, ändra där och kör om.*
