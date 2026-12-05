# Bygg ljuslisten (med närvaroradar)

*Bygger på **DIY Monitor Light Bar** av **Made by Jade** (MakerWorld, "MakerWorld Exclusive License"; [hennes video](https://www.youtube.com/watch?v=Z6de5To7LlU)). Hennes utskriftsfiler hämtas från hennes MakerWorld-sida; här finns våra ändringar, bilderna och elektroniken.*

En 700 mm lång ljuslist som hänger över skärmen och lyser ner på skrivbordet.
Längst till vänster sitter **podden**: ett svart rör som rymmer all elektronik
och en **radar** som känner av om du sitter vid skrivbordet. Ljuslisten får
ström från en USB-C-kontakt **mitt på listen, på baksidan under kameran**, så att
kabeln går ner bakom skärmen tillsammans med kamerans.

![Podden i genomskärning: radarn (grön) bakom det vita fönstret, C3-kortet (blått), strömblocket (gult) och locket längst till vänster](img/pod-cutaway.png)

*Podden i genomskärning. Grön = radarn, vit = radarfönstret, blå = ESP32-C3 +
nivåkortet, gul = strömblocket. Locket sitter längst till vänster.*

**Läget (2026-12-04):** modellen är klar och kontrollerad i datorn (inga delar
krockar), och nu också **trådarna**: alla 17 är dragna i podden med sin riktiga
tjocklek, mellan riktiga lödpunkter, och ingen krockar med någon del eller annan tråd
(längderna i kapitel 7 kommer därifrån). Ordningen i kapitel 9 är prövad i en film
(`video/lampa/`): listens trådar löds på korten först och på listen sist, annars går
de inte genom golvhålet. **Kameran** (Logitech Brio 100) sitter mitt
på listen, på klämman (kapitel 10). **USB-C:n sitter också i mitten** (ändrat
2026-12-04, var i locket): kortet ligger i Jades kabelkanal bakom LED-listen och
fyra trådar går genom röret till podden (kapitel 1 och 9). Inget är utskrivet eller byggt ännu. **Firmware v0.3** styr ljuset och
läser radarn. Den är byggd och testad i datorn, men har **aldrig körts på ett
riktigt kort med en riktig radar**. Den startar i läget "bara logga": den slår
inte av något förrän du säger till (kapitel 11).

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

**När den är klar** sitter listen ovanpå skärmens överkant och lyser ner mot
skrivbordet. Podden med elektroniken är den mörka biten längst till vänster.

![Ljuslisten på skärmen, sedd från stolen: podden till vänster, den tända diffusorn längs hela listen](img/bar-monitor.png)

*Från stolen. Skärmen är en platshållare för din 49" (antagen 1000R). Mitt på listen
sitter klämman med kameran.*

![Hela listen, 798 mm, sedd snett underifrån](img/bar-whole.png)

![Poddens ände på nära håll: locket, det vita radarfönstret och diffusorn](img/bar-pod-end.png)

*Poddens ände. Längst ut sitter locket. Det vita fönstret är radarns, och sedan
börjar diffusorn. Radarn tittar åt samma håll som ljuset.*

**USB-C:n mitt på listen**, på baksidan under kameran. Kortet ligger i Jades
kabelkanal (ett slutet rum bakom LED-listens vägg, hela listen lång) och
kontakten pekar rakt bakåt genom ett fönster i klämmans ring. Kabeln går över
skärmens överkant och ner på baksidan, med kamerans:

![USB-C-kontakten i klämmans fönster, sedd bakifrån; kabelns kontakt utdragen](img/usb-middle.png)

Därifrån går fyra trådar genom kanalen till podden, 0,4 m (röret genomskinligt):

![USB-C-kortet i kanalen och dess fyra trådar](img/usb-wiring.png)

**Inuti podden**, från golvet och utåt: radarn mot fönstret, C3-kortet ihop med
nivåkortet, strömblocket och sist locket:

![Podden i genomskärning](img/pod-cutaway.png)

**Trådarna i podden**, så som de ligger (podden genomskinlig). De flesta går längs
poddens baksida och i glipan vid C3-kortets kanter; listens tre går bakom radarn och
genom golvhålet, och USB-C:ns fyra kommer in genom golvets andra hål, från kanalen:

![Trådarna i podden, sedda bakifrån och uppifrån](img/pod-wiring.png)

![Samma trådar sedda underifrån, från radarns sida](img/pod-wiring-under.png)

**Så kopplas allt ihop:**

![Hela kopplingen](img/koppling-oversikt.svg)

- **USB-C-kortet** mitt på listen tar emot 5 V från en vanlig laddare (minst 3 A),
  och för **USB-data** (D+/D−) genom röret vidare till C3:an: du flashar och läser
  loggen genom det, med podden stängd.
- **Strömblocket** har en återställbar säkring (polyswitch) och två
  kondensatorer, och delar sedan ut +5 V och GND till de fyra delarna.
- **ESP32-C3-Zero** är hjärnan: Bluetooth, Wi-Fi och all logik.
- **Nivåkortet** höjer C3:ans 3,3 V-datasignal till 5 V, så att LED-listen
  läser den säkert (74AHCT125-chippet).
- **LED-listen** är din SK6812 RGBW (5 V, 60 LED/m): 42 lysdioder på 700 mm,
  en datatråd.
- **Radarn** (Hi-Link LD2410C, 24 GHz) sitter i podden bakom ett vitt fönster i
  poddens främre hörn och **tittar framåt mot dig**, 35° högre än ljuset.

**Färgerna på trådarna** är samma i alla bilder: röd = +5 V, svart = GND (jord),
gul = LED-data, grön = radarns TX, grå = radarns RX, lila = radarns OUT,
blå = USB D+, vit = USB D−.

---

## 2. Delar

**Electrokit** (sök på artikelnumret; priser inkl. moms, kollade 2026-11-28):

| Del | Antal | Art.nr | ca kr | Kommentar |
|---|---|---|---|---|
| Waveshare ESP32-C3-Zero-M | 1 | 41032831 | 92 | Hjärnan |
| Hi-Link LD2410C radar, 24 GHz | 1 | 41032751 | 99 | **Slut, åter ca 2026-12-11**. Versionen med 2,54 mm stift |
| USB-C-kort, 6-pin, 3 A (EKA-USB-C) | 1 | 41036209 | 15–20 | Strömmen in och USB-data till C3:an, sitter mitt på listen. 20 × 12 mm, stiften VBUS GND CC1 D− D+ CC2 |
| Polyswitch 2,5 A (återställbar säkring) | 1 | 41015906 | 7 | F1 i strömblocket |
| Elektrolytkondensator 470 µF 16 V, Ø8 × 9 mm | 1 | 41017681 | 2–5 | C2 i strömblocket |
| Keramisk kondensator 100 nF | 2 (köp 5) | sök `100nF` | 2–5 | En i strömblocket, en vid chippet |
| Motstånd 330 Ω kolfilm 0,25 W | 1 (köp 10) | 40810233 | 0,15 st | R1 |
| Motstånd 10 kΩ kolfilm 0,25 W | 1 (köp 10) | 40810410 | 0,15 st | R2 |
| Motstånd 5,1 kΩ metallfilm | 2 | 40811351 | 0,15 st | **Behövs inte med EKA-USB-C** (den har egna). Bara för ett annat kort, se 7.1 |
| Experimentkort 30 × 70 mm, 230 hål | 1 | 41010655 | 8 | Båda små korten sågas ur detta |
| Krympslang 1,6 / 2,4 / 3,2 mm | lite av varje | 41032952 m.fl. | 2/m | |

**DigiKey** (beställd 2026-11-21):

| Del | Antal | Kommentar |
|---|---|---|
| SN74AHCT125N (DIP-14) | 1 (+ reserv) | Nivåomvandlaren. Måste vara **AHCT** eller HCT, inte HC eller LVC |

**Har du redan:** LED-listen (SK6812 RGBW, 5 V, 60 LED/m, IP30), 22 AWG
silikontråd röd/svart (cirka 0,5 m av varje bara till USB-C:n), tunn tråd
(28–30 AWG) i flera färger (även blå och vit till USB-datan, 0,5 m var), M3-skruv och mutter till gångjärnet, dubbelhäftande skumtejp,
svart och vitt filament, och kameran (Logitech Brio 100).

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

Filerna ligger i [`3dprints/lightbar/`](../../3dprints/lightbar/) (på GitHub och på poolen).
De bygger på Made by Jades former; bygg om dem med `./build.sh` i den mappen
(de läser hennes original från `original/`, som inte ligger i git).

| Fil | Vad | Färg | Hur |
|---|---|---|---|
| `Monitor_Light_Bar-700.3mf` | Hela projektet på tre plattor | se nedan | Öppna i Bambu Studio och titta på alla tre plattor |
| `lightbar-pod.stl` | **Podden** (92 mm, med radarfack) | svart | Står upp, öppna änden nedåt |
| `lightbar-cap.stl` | Locket (helt, utan hål) | svart | Flänsen nedåt |
| `lightbar-tube-middle.stl` | **Jades mittdel** med öppningen för USB-C-kortet (samma som i 3MF-filen) | svart | Står upp, som hennes |
| `lightbar-radar-window.stl` | **Radarfönstret**: biten av poddens främre hörn, 19,6 mm lång | **vit eller klar** | Stående, som podden (filen ligger redan så) |
| `lightbar-tube-175.stl` | De två nya rördelarna | svart | Står upp |
| `lightbar-diffuser-233.stl` × 3 (eller `…Diffuser-700.stl`) | Diffusorn | vit/natur PETG | Platt |
| `lightbar-clamp-cam.stl` | **Klämman med kamerakoppen**, i stället för Jades klämma | svart | Liggande på sidan, som filen ligger. Koppens gavel blir en brygga på 22 mm: inget stöd |
| Ur `3DView+Stand+Brio+100.3mf` | Friktionsringen, vridskivan och klon (inte hans ställ: koppen sitter redan på klämman) | som han skriver | Hans fil, inte vår (ligger inte i git) |

Platta 2 i 3MF-filen har klämman med kamerakoppen, armen, plattan och de fyra
skarvarna. Platta 3 har podden, locket, fönstret och de tre diffusorbitarna.
**Byt filament på fönstret** till samma vita som diffusorn innan du skivar.

**Radarn tittar framåt mot dig** (35° mer framåt än ljuset, se bilden). Fönstret är en bit av poddens främre hörn som skrivs ut separat i vitt eller klart och limmas tillbaka.

![Snitt genom podden: ljuset (gult) och radarn (grönt)](img/pod-section.png)

**Varför ett vitt fönster?** Svart filament är ofta färgat med kolsvart, som
dämpar radarvågor (24 GHz). Ett tunt vitt fönster släpper igenom dem.
**Genomskinligt** (klar PETG/PLA) fungerar lika bra för radarn: färgen spelar
ingen roll så länge den inte är kolsvart. Blir fönstret inte bra går det att
köra helt utan: radarn ser igenom hålet.

**Inställningar** (du har ett 0,6 mm munstycke):

- PLA eller PETG, 0,2–0,3 mm lagerhöjd, 2 väggar (= 1,2 mm), 15 % fyllning
- Diffusorn: 100 % fyllning eller väggar hela vägen, så ljuset blir jämnt
- **Inget stödmaterial** behövs. Podden har ett golv som överbryggar ~25 mm,
  radarns ram överbryggar ~20 mm mellan fenorna, och fenorna växer ut ur väggen i 45°.

**Kontrollera efter utskrift:**

- [ ] Radarfacket: en ram med ett hål på 19 × 13 mm som radarns framsida vilar
      mot, två fenor på sidorna som håller kortets långsidor, och en låg kant
      (stopp) närmast golvet. Hålet i poddens främre hörn framför ramen.
- [ ] Fönstret kilar in i hålet utifrån (hålet är lite smalare inåt, så det inte
      kan ramla in) och ligger jäms med poddens yta. Är det trångt: slipa
      fönstrets kanter, inte podden.
- [ ] Locket går att trycka in i podden och dra ut igen.
- [ ] Poddens golv har två hål: det större (10 × 4,5 mm) för listens trådar och
      ett mindre (7 × 3,6 mm) bakom listens vägg, för USB-C:ns fyra.
- [ ] Mittdelen har mitt på ryggen en springa på 20,4 mm (2 mm hög, i mitten
      5,3 mm för kontakten). USB-C-kortet ska glida in, trådarna först, tills det tar
      stopp mot väggen inuti. Då sticker kontakten ut cirka 3 mm ur röret.
- [ ] Klämmans ring har ett fönster (13,4 × 7,5 mm) mitt bak, för kabelns
      kontakt, och två grunda fickor på insidan för USB-C-kortets ändar.

![Poddens ände: det vita radarfönstret sitter i det främre hörnet](img/bar-pod-end.png)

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

Längderna kommer från trådmodellen (`3dprints/lightbar/wiring.py`): varje tråd är
dragen i podden (USB-C:ns fyra genom hela röret) med sin riktiga tjocklek, mellan
riktiga lödpunkter, och kontrollerad mot varje del och varje annan tråd (0 krockar).
Klipplängd = vägen + 6 mm till lödningarna + 15 mm slack (25 mm för listens trådar,
som träs genom golvhålet, och 60 mm för USB-C:ns, som löds medan korten hänger
utanför podden), avrundat uppåt. Mät gärna mot podden ändå: korten är modellerade
efter tillverkarnas mått, inte uppmätta.

| Tråd | Från → till | Tråd | Färg | Klipp |
|---|---|---|---|---|
| VBUS | USB-C-kortet VBUS → strömblock A3 | 22 AWG | röd | **490 mm** |
| GND | USB-C-kortet GND → strömblock A4 | 22 AWG | svart | **495 mm** |
| D+ | USB-C-kortet D+ → C3 platta 19 | 28–30 AWG | blå | **490 mm** |
| D− | USB-C-kortet D− → C3 platta 18 | 28–30 AWG | vit | **480 mm** |
| C3 5V | strömblock F1 → C3 5V | 28–30 AWG | röd | 35 mm |
| C3 GND | strömblock F4 → C3 GND | 28–30 AWG | svart | 45 mm |
| Nivåkortet +5V | strömblock G1 → nivåkortet A1 | 28–30 AWG | röd | 40 mm |
| Nivåkortet GND | strömblock G4 → nivåkortet D11 | 28–30 AWG | svart | **75 mm** |
| Data in | C3 platta 0 → nivåkortet B9 | 28–30 AWG | gul | 45 mm |
| Radar TX, RX, OUT | radarn → C3 platta 3, 4, 5 | 28–30 AWG | grön, grå, lila | 45 mm var |
| Radar GND | radarn → strömblock B4 | 28–30 AWG | svart | 80 mm |
| Radar VCC | radarn → strömblock B1 | 28–30 AWG | röd | 70 mm |
| Listen +5V | listen → strömblock E1 | 22 AWG | röd | 115 mm |
| Listen GND | listen → strömblock E4 | 22 AWG | svart | 125 mm |
| Listen DIN | listen → nivåkortet C11 | 28–30 AWG | gul | 90 mm |

**Var de går** (bilderna i kapitel 1 och filmen visar det): USB-C-, radar- och
listtrådarna löds på strömblockets **undersida**, på skenorna, och C3- och
nivåkortstrådarna från **ovansidan**. C3:ans och nivåkortets trådar och radarns tre
signaltrådar går i glipan vid C3-kortets kant med plattorna 5V–5, D+/D− i glipan vid
den andra kanten. Radarns ström och listens tre trådar går längs poddens baksida.
USB-C:ns fyra kommer genom golvets mindre hål: D+/D− upp i glipan vid C3:ans andra
kant, VBUS/GND bakom korten till strömblockets undersida. Med 0,5 m 22 AWG tappar
strömmen cirka 0,1 V vid full styrka: listen klarar det.

### 7.1 USB-C-kortet (mitt på listen)

1. [ ] **Kolla CC-motstånden.** EKA-USB-C har dem (två 5,1 kΩ, därför klarar den
   3 A). Med ett annat kort: står det `5.1K` eller `5K1` vid CC1 och CC2, eller två
   små motstånd märkta `512`? Då finns de. **Finns de inte**, löd ett 5,1 kΩ från
   CC1 till GND och ett från CC2 till GND. Utan dem ger en USB-C-laddare bara 0,5 A.
2. [ ] Löd alla fyra trådarna från **ovansidan** (sidan med kontakten), i
   stiftraden bakom kontakten: **röd 22 AWG 490 mm** på VBUS, **svart 22 AWG
   495 mm** på GND, **blå tunn 490 mm** på D+ och **vit tunn 480 mm** på D−. Klipp
   lödpunkterna korta på undersidan: där ligger kortet mot listens vägg. CC1 och
   CC2 lämnas tomma. Krympslang.
3. [ ] Tvinna blå och vit om varandra hela vägen (USB-data), och röd och svart.
4. [ ] De andra ändarna lämnas **fria**: de ska genom röret och poddens golv, och
   löds på korten först i kapitel 9 steg 3 (röd → strömblock **A3**, svart → **A4**,
   blå → C3 platta **19**, vit → **18**). Märk ändarna med en tejpbit, så att de
   inte blandas ihop med listens röda och svarta.

### 7.2 Strömblockets utgångar

Röda trådar från rad 1 och svarta från rad 4, i samma kolumn:

| Kolumn | Till | Tråd | Längd |
|---|---|---|---|
| B | Radarn (VCC / GND) | 28–30 AWG | radarns egna trådar, 70 / 80 mm (7.4), på undersidan |
| E | LED-listen (+5V / GND) | **22 AWG** | listens egna trådar räcker hela vägen (7.5): ingen skarv, på undersidan; listen löds sist (9.4) |
| F | C3-Zero, platta 1 (5V) / platta 2 (GND) | 28–30 AWG | 35 / 45 mm, från ovansidan |
| G | Nivåkortet A1 (+5V IN) / D11 (GND IN) | 28–30 AWG | 40 / **75 mm**, från ovansidan (D11 sitter i nivåkortets bortre ände: 4 cm räcker inte) |

### 7.3 C3-Zero

![C3-Zero, plattorna vi använder](img/c3-zero.svg)

Siffrorna är tryckta på **baksidan**. Med USB-C uppåt och baksidan mot dig står
det i högra raden, uppifrån: `5V GND 3V3 0 1 2 3 4 5`, och i vänstra: `21 20 19
18 10 9 8 7 6`. Du löder alltså på den högra raden när du ser baksidan (den
vänstra när du ser framsidan).

| Märkt på baksidan | Till | Färg |
|---|---|---|
| 5V | strömblock **F1** | röd |
| GND | strömblock **F4** | svart |
| 0 | nivåkortet **B9** (DATA IN) | gul |
| 3 | radarns **TX** | grön |
| 4 | radarns **RX** | grå/vit |
| 5 | radarns **OUT** | lila |
| 19 (vänstra raden) | USB-C-kortets **D+** (löds i 9.3) | blå |
| 18 (vänstra raden) | USB-C-kortets **D−** (löds i 9.3) | vit |

1. [ ] Förtenna plattorna, löd trådarna, krympslang på de som sitter tätt.
2. [ ] **Stiften GP2, GP8 och GP9** bestämmer hur C3:an startar. Löd inget till
   dem. GP10 är kortets egen lysdiod.

### 7.4 Radarn

Din radar har de fem stiften märkta på framsidan, i ordningen **TX, RX, OUT,
GND, VCC**. På baksidan finns fyra små plattor märkta ungefär `VIN`, `DM`(?),
`UP`/`DP`(?) och `GND`. De ser ut som en uppdateringsport (5 V, D−, D+, jord):
**använd dem inte**.

1. [ ] **Antennsidan:** den sida där det sitter två–tre guldfärgade rektanglar
   (antennerna) och nästan inga komponenter. Den ska ligga mot fönstret. Är du
   osäker, ta en bild på båda sidorna och fråga.
2. [ ] **Stiften måste peka bort från antennsidan.** Sticker de ut på
   antennsidan går kortet inte att lägga mot fönstret: klipp dem korta och löd
   trådarna från andra sidan.
3. [ ] Löd trådarna, krympslang på varje. TX, RX och OUT 45 mm, GND 80 mm och
   VCC 70 mm:

   | Stift | Till | Färg |
   |---|---|---|
   | TX | C3 platta **3** (GP3) | grön |
   | RX | C3 platta **4** (GP4) | grå/vit |
   | OUT | C3 platta **5** (GP5) | lila |
   | GND | strömblock **B4** | svart |
   | VCC | strömblock **B1** (+5 V) | röd |

### 7.5 LED-listen

1. [ ] Klipp listen till **42 lysdioder** (700 mm), på klippmarkeringen mellan
   två lysdioder.
2. [ ] Hitta änden där **pilen pekar bort**: det är DIN-änden, den ska sitta vid
   podden.
3. [ ] Klipp **röd 22 AWG 115 mm**, **svart 22 AWG 125 mm** och **gul tunn 90 mm**:
   så långa att de räcker genom golvhålet och hela vägen till korten.
4. [ ] Löd dem **på korten, inte på listen än**: gul → nivåkortet **C11**,
   röd/svart → strömblocket **E1/E4**, direkt i hålen (undersidan). Den andra änden
   lämnas fri.
5. [ ] **Listen löds sist**, i kapitel 9 steg 4. Trådarna ska genom poddens
   golvhål, och korten går inte genom hålet: med listen lödd först kommer de inte in.

---

## 8. Flasha och testa på bordet

Gör detta **innan** något monteras i podden.

### 8.1 Mät strömmen, utan LED-list och utan C3

1. [ ] Koppla bort LED-listen och C3:ans 5V-tråd (eller vänta med att löda dem).
2. [ ] USB-C-trådarna löds på strömblocket först i 9.3: håll nu deras fria röda och
   svarta ände mot **A3** och **A4** (krokodilklämmor, eller löd lätt och löd loss
   igen) och sätt laddaren i USB-C-kortet. Mät:
   - strömblocket rad 1 till rad 4: **4,9–5,2 V**
   - nivåkortet A3 (stift 14) till G6 (stift 7): samma
   - radarns VCC till GND: samma
3. [ ] Dra ut laddaren.

### 8.2 Flasha C3:an

Firmware ligger i `3dprints/lightbar/fw/` (PlatformIO). **USB-C:n mitt på listen
ska inte ha ström** medan C3:ans egen USB-C sitter i: annars möts två 5 V-källor.

På Macen (repot klonat från GitHub):

```sh
pip3 install platformio            # en gång (eller: brew install platformio)
cd 3dprints/lightbar/fw
# Håll in BOOT på C3:an och sätt i USB-C-kabeln, släpp BOOT
pio run -t upload
```

Bara första gången behöver du hålla in BOOT. **När podden är stängd** flashar du
genom **USB-C:n mitt på listen** (D+/D− går genom röret till C3:an): datakabeln
från datorn i den, laddaren ur, och samma `pio run -t upload`. Firmware håller USB-porten igång, så
den hittar kortet utan BOOT, och `pio device monitor` visar loggen. Släck listen
först: datorns port ger kanske bara 1,5 A. Hänger C3:an sig så att ingen port
svarar, öppna podden och flasha med BOOT på bordet igen.

På OMV bygger `./fw-build.sh`
samma firmware och kör testerna, men flashningen görs från datorn där kortet
sitter. Firmware är **v0.3.1** (ljus + radar). Kolla med
`python3 lightbar-ble.py info`.

### 8.3 Testa ljuset

Listen löds först i kapitel 9 steg 4, så det här testet görs där (korten sitter
då i podden och laddaren i USB-C:n mitt på listen). Stegen är desamma.

1. [ ] Dra ur C3:ans USB. C3:ans 5V ska vara lödd och listen lödd (9.4).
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

*Från höger: podden (med röret), fönstret utanför sitt hål i hörnet, sedan
locket, strömblocket, C3-paketet och längst till vänster radarn. Radarn åker in
först och längst in.*

**Ordningen spelar roll:** listens tre trådar och USB-C:ns fyra ska genom poddens
golv, och korten går inte genom hålen. Därför sitter varje tråd bara i ena änden
när du börjar här: listens på korten (7.5), USB-C:ns på USB-C-kortet (7.1). Den
andra änden löds när trådarna är på plats, i steg 3 och 4.

1. [ ] **Fönstret:** tryck in det i hålet i poddens främre hörn utifrån, jäms
   med ytan, och lägg några små droppar CA-lim i fogen (inte på insidan). Låt torka.
2. [ ] **USB-C-kortet och rören:** skjut in USB-C-kortet i springan mitt på
   mittdelens rygg, trådarna först och kontakten utåt, tills kortets bakkant tar
   stopp mot väggen inuti. Lite CA-lim på kortets kanter i springan. Bygg sedan
   ljuslisten enligt Jades video (rör, skarvar, diffusor) och **mata de fyra
   trådarna genom kanalen bakom listens vägg** i varje rördel innan du sätter ihop
   den med nästa, mot podden. De kommer ut ur ändröret, cirka 11 cm. Torrpassa
   allt först. Fäst LED-listen med DIN-änden där podden ska sitta, men **klistra
   inte fast de första 3 cm**: den änden dras ut i steg 4.
3. [ ] **Trådarna och korten:** trä listens tre fria trådändar **in genom poddens
   öppna ände och ut genom golvhålet** (det större hålet). Trä USB-C:ns fyra **in
   genom golvets mindre hål** (bakom listens vägg) och ut genom öppningen, och löd
   dem på korten som hänger där: röd på strömblockets **A3**, svart på **A4**
   (undersidan), blå på C3:ans platta **19**, vit på **18**. **Mät** (som 8.1):
   laddaren i USB-C:n mitt på listen, strömblocket rad 1 till rad 4 ska ge
   4,9–5,2 V. Laddaren ur. Skjut sedan in korten; listens trådar glider ut genom
   golvhålet medan korten åker in, och USB-C-trådarnas slack (6 cm) skjuter du
   tillbaka genom det mindre hålet in i röret:
   - **Radarn** först, **antennsidan mot ramen (och fönstret)**, mellan de två
     fenorna. Den står snett, så att den tittar framåt; se snittbilden i kapitel 4.
     Skjut tills den tar stopp mot kanten 6 mm från golvet. Listens trådar går
     förbi bakom radarn. Fäst med **två små klickar varmlim i hörnen**, aldrig på
     antennytan.
   - **C3 + nivåkortet** som ett paket: lägg en bit dubbelhäftande skumtejp
     (eller kaptontejp + skumtejp) mellan nivåkortets undersida och C3:ans
     baksida, så att lödpunkterna inte kan kortsluta mot C3:an. **C3:ans USB-C pekar
     mot poddens öppning** (då hamnar 5V- och GND-plattorna närmast strömblocket).
     I podden står strömblocket framför den, så den används bara på bordet: stängd
     flashar du genom locket (8.2).
   - **Strömblocket** närmast öppningen.
4. [ ] **Löd listen:** dra ut listens ände cirka 2 cm ur röret (podden hålls
   intill röret), löd **röd på +5V, svart på GND och gul på DIN**, krympslang eller
   varmlim över lödpunkterna (listen saknar skyddslack). **Testa nu** (8.3):
   laddaren i USB-C:n mitt på listen, listen ska lysa.
5. [ ] **Limma podden på röret:** skjut tillbaka listen, torrpassa pluggen i röret,
   sedan CA-lim. Den platta sidan på podden ska ligga i linje med diffusorns sida.
   Trådarnas slack (25 mm) viker sig i utrymmet vid golvet.
6. [ ] **Tryck i locket.** Det sitter med friktion: inget lim, så du kan öppna
   igen.
7. [ ] Prova igen med laddaren i USB-C:n mitt på listen (steg 8.3).

---

## 10. Häng upp den

1. [ ] Klämman, armen och gångjärnet (M3-skruv + mutter) monteras som i Jades
   original. Podden hamnar till vänster.
2. [ ] Vinkla listen så att ljuset faller där du vill ha det på skrivbordet.
   Radarn tittar åt samma håll som ljuset, lite snett inåt från vänsterkanten.
3. [ ] Skärmen är 49" och böjd (1000R): listen är rak, så mitten hamnar en bit
   framför skärmen. Det är normalt. Vid ändarna står skärmens framkant i stället
   cirka 4 cm **framför** listen (räknat med 1000R och 1200 mm bredd, mät din): de
   yttersta 6 cm i varje ände, och podden, lyser på skärmens överkant, inte på
   bordet.

### Kameran mitt på listen

Klämman i mitten bär en kopp för kameran, skuren ur 3DViews Brio 100-ställ.
Hans friktionsring, vridskiva och klo sitter i den precis som i hans ställ, så
kameran går att vrida och vinkla som där.

![Kameran på klämman, sedd från din sida](img/cam-mount.png)

![Snitt genom klämman: röret, ringen, halsen, koppen med ringen, vridskivan och klon](img/cam-section.png)

![Delarna i den ordning de sätts på: koppen, friktionsringen, vridskivan, klon, kameran](img/cam-exploded.png)

1. [ ] Skriv ut `lightbar-clamp-cam.stl` i stället för Jades klämma, och
   friktionsringen, vridskivan och klon ur 3DViews fil (kapitel 4).
2. [ ] Klämman på röret mitt på listen: **tryck ner den bakifrån-uppifrån**, som
   Jades, så att röret går in genom ringens öppning (framtill och nedtill). Fönstret
   i ringen hamnar över USB-C-kontakten. USB-C-kortets ändar hamnar i
   ringens två fickor; då kan kortet inte komma ut. (Att skjuta på den längs röret
   går inte längre: kortet sticker ut ur röret.)
3. [ ] Friktionsringen i koppen, vridskivan i ringen (den sitter trångt med flit:
   det är bromsen), klon på vridskivan och kameran i klon.
4. [ ] Linsen hamnar cirka 75 mm över listen, 96 mm över skärmens överkant.
5. [ ] Kameran (cirka 100 g) sitter framför gångjärnet: **dra åt M3-skruven** så
   att listen inte tippar framåt.
6. [ ] Kamerans kabel och USB-C-kabeln längs armen och ner bakom plattan. Ett
   buntband runt armen. En vinklad USB-C-kontakt (nedåt) blir snyggast.

---

## 11. Radarn

### 11.1 Så bestämmer den om du är där

Firmware v0.3 läser radarn tio gånger i sekunden. Den räknar dig som **närvarande**
om något av detta gäller:

- radarn ser ett mål (rörligt **eller stilla**) närmare än zonen, 150 cm från början
- du har rört ljuset (eller, när dockan finns: tangentbordet eller ratten)
- du har tryckt "stanna kvar" (ett antal minuter)
- **radarn har slutat svara**: en trasig eller urkopplad radar får aldrig släcka
  skrivbordet

Har inget av det hänt på **5 minuter** blir det **varning** i 30 sekunder (listen
dimmar, om du har slagit på det). Minsta tecken på dig avbryter. Sedan **borta**:
listen släcks, Shelly-pluggen slås av, och (när dockan finns) datorn låses med
Win+L. Kommer du tillbaka tänds det som släcktes. Datorn låses aldrig upp åt dig.

### 11.2 Första veckan: bara logga

Från början är **alla åtgärder avslagna**. Radarn och logiken går, men det enda som
händer är att den skriver i sin logg vad den *skulle* ha gjort. Använd verktyget
från Macen (i `3dprints/lightbar/fw`):

```sh
python3 lightbar-ble.py presence    # läget just nu: present/WARNING/AWAY, vad radarn ser
python3 lightbar-ble.py watch       # samma, varje sekund (Ctrl-C för att sluta)
python3 lightbar-ble.py gates       # radarns energi per avståndslucka: rörligt och stilla
python3 lightbar-ble.py log         # de senaste händelserna (tid = sedan start)
```

1. [ ] Sitt som vanligt och kör `watch`. Den ska säga `present` och `sees still`
   eller `sees moving` på 50–100 cm.
2. [ ] **Sitt helt still** en stund, läs eller titta på en film. Säger den fortfarande
   `present`? Det är det viktigaste testet.
3. [ ] Gå iväg. Efter 5 minuter ska loggen säga `warning … (log only)` och 30 sekunder
   senare `away (log only)`. Kom tillbaka: `arrived`.
4. [ ] Står det någon gång `warning` medan du satt där: skriv upp när, och titta på
   `gates`. Då justerar vi.

**Finare avståndsluckor:** radarn delar avståndet i 9 luckor. Normalt är de 75 cm,
men den kan ställas på **20 cm** (då täcker luckorna 0–1,8 m, precis skrivbordet):

```sh
python3 lightbar-ble.py radar res-0.2   # radarn startar om, några sekunder
```

### 11.3 Slå på åtgärderna

När loggen har stämt en vecka:

```sh
python3 lightbar-ble.py pconfig                 # visa: away 300 s, warn 30 s, zone 150 cm, flags 2
python3 lightbar-ble.py pconfig 300 30 150 7    # slå på: 1 listen + 2 Shelly + 4 dimma = 7
```

Talen är: sekunder tyst innan varning, sekunder varning, zonen i cm, och flaggor
som summeras: **1** = släck/tänd listen, **2** = skicka till Shelly-pluggen,
**4** = dimma som varning, **8** = lås datorn (kräver dockan, gör inget än).

Flagga **2** är på från början (sedan 0.3.1): [hörlurshängaren](../headphones/README.md)
lyssnar på samma annons och svänger ut hörlurarna när du sätter dig. Ta inte bort 2
när du ställer in flaggorna, då står hängaren still.

Knappar för vardagen (kommer på ratten senare, finns redan i verktyget):

```sh
python3 lightbar-ble.py stay 90     # stanna kvar 90 minuter oavsett vad radarn ser
python3 lightbar-ble.py stay 0      # sluta stanna
python3 lightbar-ble.py leave       # jag går nu: borta direkt (radarn ignoreras i 20 s)
```

### 11.4 Shelly-pluggen

Listen skickar "här" eller "borta" som en Bluetooth-sändning (BTHome). Ett litet
skript **i pluggen** lyssnar och slår av och på reläet. Inget Wi-Fi, ingen Home
Assistant, inget jobbnät.

Det kräver en Shelly med Bluetooth-skript: **Plus, Pro, Gen3 eller Gen4**. En
"Shelly Plus Plug S" duger; Gen3/Gen4 ger inget extra här. Den gamla "Shelly Plug S"
(Gen1) saknar Bluetooth: ta då Plus-pluggen hemifrån.

1. [ ] Hämta listens Bluetooth-adress: `python3 lightbar-ble.py info` → `mac=…`.
2. [ ] Öppna pluggens webbsida (dess IP-adress, eller dess eget Wi-Fi
   `ShellyPlusPlugS-…` → `192.168.33.1`).
3. [ ] På firmware äldre än 2.0: **Settings → Bluetooth → Enable**.
4. [ ] **Scripts → Create script**, klistra in `3dprints/lightbar/fw/shelly/lightbar-presence.js`.
   Skriv in adressen från steg 1 i `bar_mac` (små bokstäver, med kolon).
5. [ ] **Save**, **Start**, och slå på **Run on startup**.
6. [ ] I skriptets konsol ska det stå `[lightbar] listening for …`. Står det att
   `Start` eller `Subscribe` inte finns: skriv `start` och `subscribe` med små
   bokstäver (Shellys dokumentation och deras egna exempel är oense).
7. [ ] Slå på flagga 2 i listen (steg 11.3). Testa med `python3 lightbar-ble.py leave`:
   pluggen ska slå av. Rör ljuset (eller vänta på radarn): den slår på igen.

Pluggen slår bara på igen om **skriptet** slog av den: en lampa du själv släckte
förblir släckt. Slutar listen sända (urkopplad) händer ingenting.

### 11.5 Radarns egen Bluetooth

LD2410C har egen Bluetooth för appen **HLKRadarTool**, där du kan se samma sak
som `gates` visar. Den är på från fabrik. När allt fungerar, stäng av den så att
ingen annan i närheten kan ändra radarn:

```sh
python3 lightbar-ble.py radar bt-off
```

(`radar bt-on` slår på den igen.)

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
| Datorn hittar inte C3:an genom USB-C:n mitt på listen | Laddkabel utan data, D+/D− omkastade, eller firmware som inte svarar | Datakabel. Mät blå → platta 19, vit → 18. Annars: öppna och flasha på bordet med BOOT (8.2) |
| Radarn syns inte i appen | Ingen ström, eller Bluetooth redan avstängd | Mät VCC–GND (5 V). Bluetooth kan slås på igen via firmware |
| Radarn missar dig när du sitter still | Fel vinkel eller för hög tröskel | Vinkla listen lite mer framåt, sänk "stilla"-tröskeln för din lucka |

---

*Bilderna: `guides/diagrams.py` ritar kopplingsbilderna (SVG), och
`3dprints/lightbar/build.sh` renderar podden från modellen. Ändras en pinne
eller ett mått, ändra där och kör om.*
